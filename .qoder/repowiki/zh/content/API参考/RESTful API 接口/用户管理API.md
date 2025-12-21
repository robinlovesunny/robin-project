# 用户管理API

<cite>
**本文引用的文件**
- [backend/user/views.py](file://backend/user/views.py)
- [backend/user/urls.py](file://backend/user/urls.py)
- [backend/user/models.py](file://backend/user/models.py)
- [backend/user/middleware.py](file://backend/user/middleware.py)
- [backend/user/captcha.py](file://backend/user/captcha.py)
- [backend/menu/models.py](file://backend/menu/models.py)
- [backend/role/models.py](file://backend/role/models.py)
- [backend/mysite/urls.py](file://backend/mysite/urls.py)
- [backend/mysite/settings.py](file://backend/mysite/settings.py)
- [backend/user/test_login.py](file://backend/user/test_login.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细接口文档](#详细接口文档)
6. [依赖关系分析](#依赖关系分析)
7. [性能与安全考虑](#性能与安全考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)

## 简介
本文件面向“用户管理”模块，围绕 /api/user/ 路径下的RESTful接口进行全面说明，覆盖用户登录、注册、信息查询、增删改查、状态更新、头像上传与更新、验证码与行为验证码、JWT认证中间件与通用响应格式等。文档同时给出典型curl调用示例与最佳实践，帮助前后端协作与集成测试。

## 项目结构
用户管理API位于 backend/user 子模块，通过 Django 的 URL 路由挂载至 /user/，再由根路由 /user/ include 到 /api/user/。认证中间件统一拦截非白名单路径并校验JWT。

```mermaid
graph TB
A["浏览器/客户端"] --> B["Django 路由 /user/*"]
B --> C["用户视图 views.py"]
C --> D["JWT 中间件 middleware.py"]
C --> E["用户模型 user.models.SysUser"]
C --> F["角色模型 role.models.SysRole"]
C --> G["菜单模型 menu.models.SysMenu"]
C --> H["验证码 captcha.py"]
D --> I["settings.py 中间件配置"]
B --> J["mysite/urls.py include('user.urls')"]
```

图表来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L24)
- [backend/user/urls.py](file://backend/user/urls.py#L1-L19)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L56-L67)

章节来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L24)
- [backend/user/urls.py](file://backend/user/urls.py#L1-L19)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L56-L67)

## 核心组件
- 视图层：LoginView、SaveView、StatusView、SearchView、DeleteView、ImageView、AvatarView、ActionView、CheckUsernameView、BehaviorCaptchaView、CaptchaView、TestView、JwtTestView
- 模型层：SysUser、SysRole、SysUserRole、SysMenu、SysRoleMenu
- 中间件：JwtAuthenticationMiddleware（JWT认证白名单与解码）
- 验证码：Captcha（图片验证码生成与存储）

章节来源
- [backend/user/views.py](file://backend/user/views.py#L1-L926)
- [backend/user/models.py](file://backend/user/models.py#L1-L27)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/user/captcha.py](file://backend/user/captcha.py#L1-L120)

## 架构总览
用户登录流程（含行为验证码与JWT令牌发放）：

```mermaid
sequenceDiagram
participant Client as "客户端"
participant Behavior as "行为验证码接口"
participant Captcha as "图片验证码接口"
participant Login as "登录接口"
participant JWT as "JWT中间件"
participant DB as "数据库"
Client->>Behavior : POST /user/behavior-captcha<br/>提交鼠标/键盘/停留时间
Behavior-->>Client : {code, token}
Client->>Captcha : GET /user/captcha?get_id=1
Captcha-->>Client : {captcha_id, image_url}
Client->>Login : POST /user/login<br/>携带 username/password/captcha_id/captcha/behavior_token
Login->>DB : 查询用户并校验凭据
DB-->>Login : 用户对象
Login-->>Client : {code, token, user, menuList}
Client->>JWT : 后续请求携带 Authorization : Bearer token
JWT-->>Client : 通过/拒绝
```

图表来源
- [backend/user/views.py](file://backend/user/views.py#L200-L323)
- [backend/user/views.py](file://backend/user/views.py#L116-L198)
- [backend/user/views.py](file://backend/user/views.py#L25-L114)
- [backend/user/middleware.py](file://backend/user/middleware.py#L12-L40)

## 详细接口文档

### 通用约定
- 基础路径：/api/user/
- 认证方式：JWT Bearer Token（Authorization 头），白名单路径除外
- 通用响应格式（所有接口均遵循）：
  - code：业务状态码（200 成功；4xx 客户端错误；5xx 服务器错误）
  - info：人类可读的描述信息
  - data/xxx：具体业务数据（按接口说明）
- 分页策略：pageNum/pageSize（POST请求体字段），后端使用Django Paginator实现
- 错误响应：统一返回 {code, info} 或 {code, info, data}（如适用）

章节来源
- [backend/user/views.py](file://backend/user/views.py#L1-L926)
- [backend/user/middleware.py](file://backend/user/middleware.py#L12-L40)

### 登录接口
- 方法与路径
  - POST /api/user/login
- 请求参数（查询参数）
  - username：用户名
  - password：密码
  - captcha_id：图片验证码ID
  - captcha：图片验证码输入
  - behavior_token：行为验证码token
- 请求体：无（使用查询参数）
- 响应字段
  - code：200 成功
  - token：JWT访问令牌
  - user：用户基本信息（序列化）
  - menuList：用户可访问菜单树（序列化后的树形结构）
  - info：描述信息
- 状态码
  - 200：登录成功
  - 400：缺少行为验证码token、行为验证码过期、请求参数缺失或格式错误
  - 401：认证失败（JWT中间件）
  - 500：服务器内部错误
- 认证要求
  - 无需认证（登录即获取token）
- 典型curl示例
  - 获取行为验证码token：curl -X POST http://localhost:8000/user/behavior-captcha -d '{"mouse_moves":3,"key_presses":1,"time_spent":800,"mouse_path":[]}'
  - 获取图片验证码ID与图片：curl "http://localhost:8000/user/captcha?get_id=1"
  - 登录：curl "http://localhost:8000/user/login?username=admin&password=123456&captcha_id=abcd&captcha=ABCD&behavior_token=xxxx"

章节来源
- [backend/user/views.py](file://backend/user/views.py#L200-L323)
- [backend/user/views.py](file://backend/user/views.py#L25-L114)
- [backend/user/views.py](file://backend/user/views.py#L116-L198)

### 注册接口
- 方法与路径
  - POST /api/user/save
- 请求体JSON
  - id：-1表示新增；>0表示更新
  - username：用户名
  - password：密码
  - email：邮箱
  - phonenumber：手机号
  - avatar：头像URL
  - status：状态（0正常/1停用）
  - remark：备注
- 响应字段
  - code：200 成功；400/500 错误
  - info：描述信息
- 状态码
  - 200：保存成功
  - 400：请求数据格式错误
  - 500：服务器内部错误
- 认证要求
  - 需要有效JWT（受中间件保护）
- 典型curl示例
  - 新增用户：curl -H "Authorization: Bearer $TOKEN" -X POST http://localhost:8000/user/save -H "Content-Type: application/json" -d '{"id":-1,"username":"test","password":"pwd","email":"t@example.com","phonenumber":"13800000000","status":"0"}'

章节来源
- [backend/user/views.py](file://backend/user/views.py#L396-L482)

### 用户信息查询（详情）
- 方法与路径
  - GET /api/user/action
- 查询参数
  - id：用户ID
- 响应字段
  - code：200 成功；400/404/500 错误
  - user：用户序列化数据
  - info：描述信息
- 状态码
  - 200：成功
  - 400：缺少参数
  - 404：用户不存在
  - 500：服务器内部错误
- 认证要求
  - 需要有效JWT
- 典型curl示例
  - curl -H "Authorization: Bearer $TOKEN" "http://localhost:8000/user/action?id=1"

章节来源
- [backend/user/views.py](file://backend/user/views.py#L857-L912)

### 用户列表查询（分页）
- 方法与路径
  - POST /api/user/search
- 请求体JSON
  - pageNum：当前页（从1开始）
  - pageSize：每页条数
  - query：关键词（用户名模糊匹配）
- 响应字段
  - code：200 成功
  - userList：当前页用户列表（含roleList）
  - total：总记录数
- 状态码
  - 200：成功
  - 400：请求数据格式错误
  - 500：服务器内部错误
- 认证要求
  - 需要有效JWT
- 典型curl示例
  - curl -H "Authorization: Bearer $TOKEN" -X POST http://localhost:8000/user/search -H "Content-Type: application/json" -d '{"pageNum":1,"pageSize":10,"query":"admin"}'

章节来源
- [backend/user/views.py](file://backend/user/views.py#L658-L715)

### 用户状态更新
- 方法与路径
  - POST /api/user/changeStatus
- 请求体JSON
  - id：用户ID
  - status：新状态（0正常/1停用）
- 响应字段
  - code：200 成功；400/500 错误
  - info：描述信息
- 状态码
  - 200：成功
  - 400：请求数据格式错误
  - 500：服务器内部错误
- 认证要求
  - 需要有效JWT
- 典型curl示例
  - curl -H "Authorization: Bearer $TOKEN" -X POST http://localhost:8000/user/changeStatus -H "Content-Type: application/json" -d '{"id":2,"status":"1"}'

章节来源
- [backend/user/views.py](file://backend/user/views.py#L525-L571)

### 删除用户（支持单个/批量）
- 方法与路径
  - DELETE /api/user/delete
- 请求体JSON
  - id：单个删除（当提供id时）
  - idList：批量删除（当提供idList时）
- 响应字段
  - code：200 成功；400/403/404/500 错误
  - info：描述信息
- 状态码
  - 200：删除成功
  - 400：缺少参数或格式错误
  - 403：不允许删除超级管理员
  - 404：用户不存在
  - 500：服务器内部错误
- 认证要求
  - 需要有效JWT
- 典型curl示例
  - 单个删除：curl -H "Authorization: Bearer $TOKEN" -X DELETE http://localhost:8000/user/delete -H "Content-Type: application/json" -d '{"id":3}'
  - 批量删除：curl -H "Authorization: Bearer $TOKEN" -X DELETE http://localhost:8000/user/delete -H "Content-Type: application/json" -d '{"idList":[4,5]}'

章节来源
- [backend/user/views.py](file://backend/user/views.py#L716-L799)

### 头像上传
- 方法与路径
  - POST /api/user/uploadAvatar
- 请求体：multipart/form-data
  - avatar：文件字段（图片）
- 响应字段
  - code：200 成功；400/500 错误
  - title：保存文件名
  - url：访问URL（media/userAvatar/...）
  - info：描述信息
- 状态码
  - 200：上传成功
  - 400：未接收到文件
  - 500：上传失败
- 认证要求
  - 需要有效JWT
- 典型curl示例
  - curl -H "Authorization: Bearer $TOKEN" -F "avatar=@/path/to/avatar.png" http://localhost:8000/user/uploadAvatar

章节来源
- [backend/user/views.py](file://backend/user/views.py#L572-L637)

### 头像URL更新
- 方法与路径
  - POST /api/user/updateAvatar
- 请求体JSON
  - id：用户ID
  - avatar：头像URL
- 响应字段
  - code：200 成功；500 错误
- 状态码
  - 200：成功
  - 500：服务器内部错误
- 认证要求
  - 需要有效JWT
- 典型curl示例
  - curl -H "Authorization: Bearer $TOKEN" -X POST http://localhost:8000/user/updateAvatar -H "Content-Type: application/json" -d '{"id":1,"avatar":"media/userAvatar/20250101123456.png"}'

章节来源
- [backend/user/views.py](file://backend/user/views.py#L639-L657)

### 密码重置
- 方法与路径
  - GET /api/user/resetPassword
- 查询参数
  - id：用户ID
- 响应字段
  - code：200 成功；404/500 错误
- 状态码
  - 200：成功
  - 404：用户不存在
  - 500：服务器内部错误
- 认证要求
  - 需要有效JWT
- 典型curl示例
  - curl -H "Authorization: Bearer $TOKEN" "http://localhost:8000/user/resetPassword?id=2"

章节来源
- [backend/user/views.py](file://backend/user/views.py#L483-L524)

### 用户名检查（注册前置）
- 方法与路径
  - POST /api/user/check
- 请求体JSON
  - username：待检查用户名
- 响应字段
  - code：200 可用；500 已存在；400 参数缺失
  - info：描述信息
- 状态码
  - 200：可用
  - 500：已存在
  - 400：参数缺失
- 认证要求
  - 需要有效JWT
- 典型curl示例
  - curl -H "Authorization: Bearer $TOKEN" -X POST http://localhost:8000/user/check -H "Content-Type: application/json" -d '{"username":"test"}'

章节来源
- [backend/user/views.py](file://backend/user/views.py#L801-L855)

### 图片验证码（获取与展示）
- 方法与路径
  - GET /api/user/captcha
- 查询参数
  - get_id=1：获取验证码ID与图片URL
  - id：根据验证码ID返回图片（PNG）
- 响应
  - get_id=1：JSON {captcha_id, image_url}
  - id：图片流（PNG）
- 状态码
  - 200：成功
  - 404：验证码不存在
  - 410：验证码已过期
- 认证要求
  - 无需认证
- 典型curl示例
  - 获取ID与URL：curl "http://localhost:8000/user/captcha?get_id=1"
  - 获取图片：curl -OJ "http://localhost:8000/user/captcha?id=abcd"

章节来源
- [backend/user/views.py](file://backend/user/views.py#L116-L198)
- [backend/user/captcha.py](file://backend/user/captcha.py#L1-L120)

### 行为验证码（无感验证）
- 方法与路径
  - POST /api/user/behavior-captcha
- 请求体JSON
  - mouse_moves：鼠标移动次数
  - key_presses：键盘按键次数
  - time_spent：页面停留时间（毫秒）
  - mouse_path：鼠标轨迹点
- 响应字段
  - code：200 成功；400/500 错误
  - token：行为验证码token（有效期约60秒）
  - info：描述信息
- 状态码
  - 200：验证通过
  - 400：验证失败或参数不足
  - 500：服务异常
- 认证要求
  - 无需认证
- 典型curl示例
  - curl -X POST http://localhost:8000/user/behavior-captcha -H "Content-Type: application/json" -d '{"mouse_moves":3,"key_presses":1,"time_spent":800,"mouse_path":[]}'

章节来源
- [backend/user/views.py](file://backend/user/views.py#L25-L114)

### 测试接口（JWT与白名单）
- 方法与路径
  - GET /api/user/test：需要有效JWT
  - GET /api/user/jwtTest：生成测试JWT（仅用于调试）
- 响应字段
  - test：{code, info, data}
  - jwtTest：{code, token}
- 状态码
  - 200：成功
  - 401：无访问权限（未提供或无效JWT）
- 认证要求
  - test：需要JWT
  - jwtTest：无需JWT
- 典型curl示例
  - curl -H "Authorization: Bearer $TOKEN" "http://localhost:8000/user/test"
  - curl "http://localhost:8000/user/jwtTest"

章节来源
- [backend/user/views.py](file://backend/user/views.py#L325-L395)

## 依赖关系分析

```mermaid
classDiagram
class SysUser {
+int id
+string username
+string password
+string avatar
+string email
+string phonenumber
+string status
+datetime create_time
+datetime update_time
+string remark
}
class SysRole {
+int id
+string name
+string code
+date create_time
+date update_time
+string remark
}
class SysUserRole {
+int id
+SysRole role
+SysUser user
}
class SysMenu {
+int id
+string name
+string icon
+int parent_id
+int order_num
+string path
+string component
+string menu_type
+string perms
+date create_time
+date update_time
+string remark
}
class SysRoleMenu {
+int id
+SysRole role
+SysMenu menu
}
SysUserRole --> SysUser : "多对一"
SysUserRole --> SysRole : "多对一"
SysRoleMenu --> SysRole : "多对一"
SysRoleMenu --> SysMenu : "多对一"
```

图表来源
- [backend/user/models.py](file://backend/user/models.py#L1-L27)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)

章节来源
- [backend/user/models.py](file://backend/user/models.py#L1-L27)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)

## 性能与安全考虑
- 分页与查询
  - 使用Django Paginator进行分页，建议pageNum/pageSize合理取值，避免超大pageSize导致内存压力。
  - 搜索采用模糊匹配，建议在数据库层面建立索引或限制查询范围。
- JWT中间件
  - 白名单路径：/user/login、/user/captcha、/media/ 开头的静态资源无需认证。
  - 未在白名单内的请求必须携带有效JWT，过期或无效将直接返回错误。
- 验证码与行为验证码
  - 图片验证码存储于内存字典，带过期清理；行为验证码基于用户行为特征，一次性使用，过期自动清理。
- 头像上传
  - 上传目录位于 MEDIA_ROOT 下的 userAvatar 子目录，注意磁盘空间与访问权限。
- 错误处理
  - 统一返回 {code, info}，避免泄露敏感信息；对401/403/404等语义化错误码进行区分。

章节来源
- [backend/user/middleware.py](file://backend/user/middleware.py#L12-L40)
- [backend/user/views.py](file://backend/user/views.py#L116-L198)
- [backend/user/views.py](file://backend/user/views.py#L25-L114)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L180-L184)

## 故障排查指南
- 登录失败
  - 检查是否提供了行为验证码token且未过期；确认captcha_id与captcha是否匹配；核对用户名/密码。
  - 参考登录视图的错误分支与返回码。
- JWT认证失败
  - 确认Authorization头格式为 Bearer <token>；检查token是否过期或无效；确认请求路径不在白名单。
- 头像上传失败
  - 确认请求为 multipart/form-data 且包含 avatar 字段；检查MEDIA_ROOT权限与磁盘空间。
- 用户名检查返回500
  - 说明用户名已存在；请更换用户名后重试。
- 删除失败
  - 若返回403，说明尝试删除超级管理员账户；若返回404，说明用户不存在。

章节来源
- [backend/user/views.py](file://backend/user/views.py#L200-L323)
- [backend/user/views.py](file://backend/user/views.py#L325-L395)
- [backend/user/views.py](file://backend/user/views.py#L572-L637)
- [backend/user/views.py](file://backend/user/views.py#L801-L855)
- [backend/user/views.py](file://backend/user/views.py#L716-L799)
- [backend/user/middleware.py](file://backend/user/middleware.py#L12-L40)

## 结论
本用户管理API以清晰的REST风格提供登录、注册、查询、更新、删除、头像管理、验证码与行为验证码、JWT认证等能力。通过统一的响应格式与中间件认证策略，保证了接口的一致性与安全性。建议在生产环境中配合数据库索引、缓存与限流策略进一步优化性能与安全。