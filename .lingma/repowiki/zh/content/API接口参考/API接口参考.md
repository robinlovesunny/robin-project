# API接口参考

<cite>
**本文引用的文件**
- [backend/mysite/urls.py](file://backend/mysite/urls.py)
- [backend/user/urls.py](file://backend/user/urls.py)
- [backend/user/views.py](file://backend/user/views.py)
- [backend/user/models.py](file://backend/user/models.py)
- [backend/bsns/urls.py](file://backend/bsns/urls.py)
- [backend/bsns/views.py](file://backend/bsns/views.py)
- [backend/bsns/models.py](file://backend/bsns/models.py)
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py)
- [backend/intelligence/views.py](file://backend/intelligence/views.py)
- [backend/intelligence/models.py](file://backend/intelligence/models.py)
- [backend/llm/urls.py](file://backend/llm/urls.py)
- [backend/llm/views.py](file://backend/llm/views.py)
- [backend/llm/models.py](file://backend/llm/models.py)
- [backend/menu/urls.py](file://backend/menu/urls.py)
- [backend/menu/views.py](file://backend/menu/views.py)
- [backend/menu/models.py](file://backend/menu/models.py)
- [backend/role/urls.py](file://backend/role/urls.py)
- [backend/role/views.py](file://backend/role/views.py)
- [backend/role/models.py](file://backend/role/models.py)
- [backend/mysite/schema.py](file://backend/mysite/schema.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件为 DjangoTest 项目的 API 接口参考文档，覆盖认证与用户管理、组织架构（部门/岗位）、智能情报（榜单与爬取）、LLM 聊天（同步/流式/对话管理）、权限菜单与角色管理，以及 GraphQL 查询入口。文档提供各端点的 HTTP 方法、URL 模式、请求参数、响应格式与典型流程说明，并给出最佳实践与错误处理建议。

## 项目结构
后端采用 Django + Django REST Framework，按功能域拆分为多个 app：user、role、menu、bsns（组织）、intelligence（情报）、llm（聊天），并在根路由集中挂载。

```mermaid
graph TB
Root["mysite/urls.py<br/>根路由"] --> U["user/urls.py<br/>用户认证与用户管理"]
Root --> R["role/urls.py<br/>角色管理"]
Root --> M["menu/urls.py<br/>菜单权限"]
Root --> B["bsns/urls.py<br/>组织架构(部门/岗位)"]
Root --> I["intelligence/urls.py<br/>智能情报(榜单)"]
Root --> L["llm/urls.py<br/>LLM聊天"]
Root --> G["GraphQLView<br/>/graphql /graphql/"]
```

图表来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L25)
- [backend/user/urls.py](file://backend/user/urls.py#L1-L20)
- [backend/role/urls.py](file://backend/role/urls.py#L1-L20)
- [backend/menu/urls.py](file://backend/menu/urls.py#L1-L10)
- [backend/bsns/urls.py](file://backend/bsns/urls.py#L1-L20)
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L13)
- [backend/llm/urls.py](file://backend/llm/urls.py#L1-L20)

章节来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L25)

## 核心组件
- 认证与用户管理：登录、验证码、行为验证码、头像上传、用户搜索与保存、状态修改、重置密码、修改密码、行为验证码。
- 组织架构：部门树/下拉/搜索/详情/增删改/状态；岗位搜索/下拉/详情/增删改/状态。
- 权限与角色：角色搜索/详情/增删改/菜单权限查询/分配/用户角色分配。
- 菜单权限：菜单树/列表/增删改/删除校验。
- 智能情报：AppLeaderboard 视图集（含同步动作）；SweBench 排行榜列表（抓取与落库）。
- LLM 聊天：同步聊天、流式聊天（SSE）、对话列表、创建对话、获取对话、删除对话。
- GraphQL：GraphiQL 入口。

章节来源
- [backend/user/views.py](file://backend/user/views.py#L200-L323)
- [backend/user/views.py](file://backend/user/views.py#L594-L679)
- [backend/user/views.py](file://backend/user/views.py#L680-L752)
- [backend/bsns/views.py](file://backend/bsns/views.py#L12-L163)
- [backend/bsns/views.py](file://backend/bsns/views.py#L167-L302)
- [backend/role/views.py](file://backend/role/views.py#L25-L203)
- [backend/role/views.py](file://backend/role/views.py#L237-L386)
- [backend/menu/views.py](file://backend/menu/views.py#L41-L149)
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L30)
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L31-L157)
- [backend/llm/views.py](file://backend/llm/views.py#L17-L87)
- [backend/llm/views.py](file://backend/llm/views.py#L89-L170)
- [backend/llm/views.py](file://backend/llm/views.py#L172-L275)
- [backend/mysite/schema.py](file://backend/mysite/schema.py#L1-L6)

## 架构总览
下图展示请求在根路由与各模块之间的转发关系，以及 GraphQL 的入口。

```mermaid
sequenceDiagram
participant C as "客户端"
participant Root as "mysite/urls.py"
participant U as "user/urls.py"
participant VU as "user/views.py"
participant B as "bsns/urls.py"
participant VB as "bsns/views.py"
participant R as "role/urls.py"
participant VR as "role/views.py"
participant M as "menu/urls.py"
participant VM as "menu/views.py"
participant I as "intelligence/urls.py"
participant VI as "intelligence/views.py"
participant L as "llm/urls.py"
participant VL as "llm/views.py"
participant G as "GraphQLView"
C->>Root : 请求 /user/login
Root->>U : 路由转发
U->>VU : LoginView.post
VU-->>C : 返回 token 与菜单树
C->>Root : 请求 /bsns/dept/list
Root->>B : 路由转发
B->>VB : dept_list
VB-->>C : 返回部门树
C->>Root : 请求 /role/search
Root->>R : 路由转发
R->>VR : RoleSearchView.post
VR-->>C : 返回角色分页结果
C->>Root : 请求 /menu/treeList
Root->>M : 路由转发
M->>VM : TreeListView.get
VM-->>C : 返回菜单树或平铺列表
C->>Root : 请求 /intelligence/...
Root->>I : 路由转发
I->>VI : AppLeaderboardViewSet 或 SweBenchListView
VI-->>C : 返回榜单数据
C->>Root : 请求 /llm/chat
Root->>L : 路由转发
L->>VL : chat 或 chat_stream
VL-->>C : 返回同步响应或SSE流
C->>G : 请求 /graphql 或 /graphql/
G-->>C : GraphiQL界面
```

图表来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L25)
- [backend/user/urls.py](file://backend/user/urls.py#L1-L20)
- [backend/bsns/urls.py](file://backend/bsns/urls.py#L1-L20)
- [backend/role/urls.py](file://backend/role/urls.py#L1-L20)
- [backend/menu/urls.py](file://backend/menu/urls.py#L1-L10)
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L13)
- [backend/llm/urls.py](file://backend/llm/urls.py#L1-L20)

## 详细组件分析

### 认证与用户管理 API
- 登录
  - 方法与路径：POST /user/login
  - 参数：通过查询参数携带 username、password、captcha（可选）、captcha_id（可选）、behavior_token（必填）
  - 响应：包含 code、token、user、info、menuList（菜单树）
  - 流程要点：需先完成行为验证码并通过校验后方可登录；登录成功后返回用户信息与权限菜单树。
  
  图表来源
  - [backend/user/views.py](file://backend/user/views.py#L200-L323)

- 行为验证码
  - 方法与路径：POST /user/behavior-captcha
  - 参数：JSON，包含 mouse_moves、key_presses、time_spent、mouse_path
  - 响应：成功返回 token，失败返回错误信息
  - 流程要点：基于用户行为特征判定真人，生成一次性 token，有效期约 60 秒。

  图表来源
  - [backend/user/views.py](file://backend/user/views.py#L25-L114)

- 图形验证码
  - 获取验证码 ID：GET /user/captcha?get_id=1
    - 响应：captcha_id、image_url、timestamp
  - 获取验证码图片：GET /user/captcha?id={captcha_id}
    - 响应：PNG 图片或错误信息（过期/不存在）
  - 流程要点：验证码 5 分钟后过期，支持 base64 图片返回。

  图表来源
  - [backend/user/views.py](file://backend/user/views.py#L116-L198)

- 头像上传与更新
  - 上传头像：POST /user/uploadAvatar
    - 参数：multipart/form-data，字段 avatar
    - 响应：code、title、url、info
  - 更新头像 URL：POST /user/updateAvatar
    - 参数：JSON，包含 id、avatar
    - 响应：code
  - 流程要点：文件保存至 media/userAvatar，返回可访问 URL。

  图表来源
  - [backend/user/views.py](file://backend/user/views.py#L594-L679)

- 用户搜索与分页
  - 方法与路径：POST /user/search
  - 请求体：pageNum、pageSize、query
  - 响应：code、userList（含 dept_name、postList、roleList）、total
  - 流程要点：按用户名模糊查询，返回用户详情、部门名称、岗位列表与角色列表。

  图表来源
  - [backend/user/views.py](file://backend/user/views.py#L680-L752)

- 用户保存（新增/编辑）
  - 方法与路径：POST /user/save
  - 请求体：JSON，包含 id（-1 表示新增）、username、password、email、phonenumber、avatar、status、remark、dept_id、post_ids[]
  - 响应：code、info
  - 流程要点：新增时默认分配普通角色；编辑时更新用户字段并重建用户-岗位关联。

  图表来源
  - [backend/user/views.py](file://backend/user/views.py#L396-L504)

- 用户状态修改
  - 方法与路径：POST /user/status
  - 请求体：JSON，包含 id、status
  - 响应：code
  - 流程要点：根据用户 ID 更新状态。

  图表来源
  - [backend/user/views.py](file://backend/user/views.py#L547-L593)

- 重置密码
  - 方法与路径：GET /user/resetPassword?id={id}
  - 响应：code
  - 流程要点：将指定用户密码重置为默认值。

  图表来源
  - [backend/user/views.py](file://backend/user/views.py#L506-L546)

- 修改个人密码
  - 方法与路径：POST /user/updateUserPwd
  - 请求体：JSON，包含用户凭据与新旧密码（具体字段以实现为准）
  - 响应：code、info
  - 流程要点：用于用户自行修改密码。

  图表来源
  - [backend/user/views.py](file://backend/user/views.py#L754-L804)

- 认证测试与 JWT 生成测试
  - GET /user/test：需要有效 Authorization 头，返回用户列表
  - GET /user/jwtTest：返回预设用户的 JWT 令牌（仅用于测试）

  图表来源
  - [backend/user/views.py](file://backend/user/views.py#L325-L395)

- 数据模型与序列化（用户）
  - SysUser 字段：username、password、avatar、email、phonenumber、login_date、status、create_time、update_time、remark、dept（外键）
  - SysUserSerializer 扩展：dept_name、post_list
  - 关联表：SysUserPost（用户-岗位多对多）

  图表来源
  - [backend/user/models.py](file://backend/user/models.py#L1-L62)

章节来源
- [backend/user/urls.py](file://backend/user/urls.py#L1-L20)
- [backend/user/views.py](file://backend/user/views.py#L25-L114)
- [backend/user/views.py](file://backend/user/views.py#L116-L198)
- [backend/user/views.py](file://backend/user/views.py#L200-L323)
- [backend/user/views.py](file://backend/user/views.py#L325-L395)
- [backend/user/views.py](file://backend/user/views.py#L396-L504)
- [backend/user/views.py](file://backend/user/views.py#L506-L593)
- [backend/user/views.py](file://backend/user/views.py#L594-L679)
- [backend/user/views.py](file://backend/user/views.py#L680-L752)
- [backend/user/models.py](file://backend/user/models.py#L1-L62)

### 组织架构 API（部门/岗位）
- 部门管理
  - 获取部门树：GET /bsns/dept/list
    - 响应：code、msg、deptList（树形结构）
  - 获取所有部门（下拉）：GET /bsns/dept/all
    - 响应：code、msg、deptList（扁平）
  - 搜索部门：POST /bsns/dept/search
    - 请求体：query、pageNum、pageSize
    - 响应：code、msg、deptList、total
  - 部门详情：GET /bsns/dept/detail?id={id}
    - 响应：code、msg、dept
  - 部门增删改：POST/PUT/DELETE /bsns/dept/action
    - DELETE：请求体为要删除的 id 列表；若存在子部门则拒绝删除
    - POST：新增部门
    - PUT：修改部门
  - 修改部门状态：POST /bsns/dept/status
    - 请求体：id、status

  图表来源
  - [backend/bsns/views.py](file://backend/bsns/views.py#L12-L163)

- 岗位管理
  - 搜索岗位：POST /bsns/post/search
    - 请求体：query、pageNum、pageSize
    - 响应：code、msg、postList、total
  - 获取所有岗位（下拉）：GET /bsns/post/all
    - 响应：code、msg、postList
  - 岗位详情：GET /bsns/post/detail?id={id}
    - 响应：code、msg、post
  - 岗位增删改：POST/PUT/DELETE /bsns/post/action
    - DELETE：请求体为要删除的 id 列表
    - POST：新增岗位（校验编码唯一）
    - PUT：修改岗位（校验编码唯一性）
  - 修改岗位状态：POST /bsns/post/status
    - 请求体：id、status

  图表来源
  - [backend/bsns/views.py](file://backend/bsns/views.py#L167-L302)

- 数据模型与序列化（组织）
  - SysDept：自关联 parent，支持 children 递归序列化
  - SysPost：唯一编码 code
  - SysDeptSerializer：children、parent_name
  - SysPostSerializer

  图表来源
  - [backend/bsns/models.py](file://backend/bsns/models.py#L1-L82)

章节来源
- [backend/bsns/urls.py](file://backend/bsns/urls.py#L1-L20)
- [backend/bsns/views.py](file://backend/bsns/views.py#L12-L163)
- [backend/bsns/views.py](file://backend/bsns/views.py#L167-L302)
- [backend/bsns/models.py](file://backend/bsns/models.py#L1-L82)

### 权限与角色 API
- 角色搜索（分页+关键词）：POST /role/search
  - 请求体：query、pageNum、pageSize
  - 响应：code、roleList、total、message
- 角色操作（增删改）：POST/PUT/DELETE /role/action
  - DELETE：请求体为 id 列表；禁止删除受保护角色（如 admin）
  - POST：新增角色
  - PUT：修改角色
- 角色详情：GET /role/detail/{role_id}
  - 响应：code、role、message
- 角色菜单权限查询：GET /role/menus?id={role_id}
  - 响应：code、menuIdList、message
- 角色权限分配：POST /role/grant
  - 请求体：id、menuIds[]
  - 响应：code、message
- 用户角色分配：POST /role/userGrant
  - 请求体：userId、roleId
  - 响应：code、msg

- 数据模型与序列化（角色）
  - SysRole、SysUserRole、SysRoleSerializer

章节来源
- [backend/role/urls.py](file://backend/role/urls.py#L1-L20)
- [backend/role/views.py](file://backend/role/views.py#L25-L203)
- [backend/role/views.py](file://backend/role/views.py#L237-L386)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)

### 菜单权限 API
- 菜单树/列表：GET /menu/treeList?query={keyword}
  - 无 query：返回树形结构
  - 有 query：返回平铺列表
- 菜单列表（父菜单下拉）：GET /menu/list
  - 响应：code、menuList（过滤目录与菜单）
- 菜单增删改查：GET/POST/PUT/DELETE /menu/action
  - GET：获取单个菜单详情
  - POST：新增菜单
  - PUT：修改菜单
  - DELETE：请求体为 id 列表；若存在子菜单则拒绝删除

章节来源
- [backend/menu/urls.py](file://backend/menu/urls.py#L1-L10)
- [backend/menu/views.py](file://backend/menu/views.py#L41-L149)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)

### 智能情报 API
- AppLeaderboard 视图集（DRF）
  - 列表/创建/更新/删除：遵循 DRF 默认 REST 约定
  - 自定义动作：POST /intelligence/leaderboard/sync
    - 响应：status、message
- SweBench 排行榜列表：GET /intelligence/coding-ranking/
  - 功能：抓取外部站点脚本中的 JSON 数据，解析并排序，写入本地表，返回结果
  - 响应：results、sync_success、error_message

章节来源
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L13)
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L30)
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L31-L157)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L47)

### LLM 聊天 API
- 同步聊天：POST /llm/chat
  - 请求体：message、conversation_id（可选）、system_prompt（可选）
  - 响应：code、message、data.content、data.conversation_id
- 流式聊天（SSE）：POST /llm/chat/stream
  - 请求体：message、conversation_id（可选）、system_prompt（可选）
  - 响应：text/event-stream，事件 data 中包含 content 片段，最后一条包含 done/full_content
- 对话管理
  - 列表：GET /llm/conversations/
  - 创建：POST /llm/conversations/create/
  - 获取单个：GET /llm/conversations/{conversation_id}/
  - 删除：DELETE /llm/conversations/{conversation_id}/delete/

- 数据模型
  - Conversation：title、user（可空）、is_active
  - Message：role（user/assistant/system）、content、metadata（JSON）

章节来源
- [backend/llm/urls.py](file://backend/llm/urls.py#L1-L20)
- [backend/llm/views.py](file://backend/llm/views.py#L17-L87)
- [backend/llm/views.py](file://backend/llm/views.py#L89-L170)
- [backend/llm/views.py](file://backend/llm/views.py#L172-L275)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)

### GraphQL 接口
- GraphiQL 入口：GET /graphql 或 GET /graphql/
- Schema 示例：Query.hello（默认返回）

章节来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L19-L22)
- [backend/mysite/schema.py](file://backend/mysite/schema.py#L1-L6)

## 依赖分析
- 路由依赖
  - 根路由集中 include 各模块 URL
  - 模块内 URL 与视图一一对应
- 视图依赖
  - user/views：依赖 menu、role、user 模型与序列化
  - bsns/views：依赖 bsns 模型与分页
  - intelligence/views：依赖 models 与外部抓取
  - llm/views：依赖 llm 模型与服务层（延迟导入）
  - menu/role/views：依赖各自模型与序列化
- 数据模型依赖
  - user.SysUser 外键关联 bsns.SysDept
  - user.SysUser 与 bsns.SysPost 通过中间表关联
  - menu.SysRoleMenu、role.SysUserRole 作为权限关联表

```mermaid
graph LR
UViews["user/views.py"] --> UModels["user/models.py"]
UViews --> BModels["bsns/models.py"]
UViews --> RModels["role/models.py"]
UViews --> MModels["menu/models.py"]
BViews["bsns/views.py"] --> BModels
IViews["intelligence/views.py"] --> IModels["intelligence/models.py"]
LViews["llm/views.py"] --> LModels["llm/models.py"]
RViews["role/views.py"] --> RModels
MViews["menu/views.py"] --> MModels
```

图表来源
- [backend/user/views.py](file://backend/user/views.py#L1-L120)
- [backend/bsns/views.py](file://backend/bsns/views.py#L1-L40)
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L20)
- [backend/llm/views.py](file://backend/llm/views.py#L1-L20)
- [backend/menu/views.py](file://backend/menu/views.py#L1-L20)
- [backend/role/views.py](file://backend/role/views.py#L1-L20)
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/bsns/models.py](file://backend/bsns/models.py#L1-L82)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L47)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)

章节来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L25)
- [backend/user/urls.py](file://backend/user/urls.py#L1-L20)
- [backend/bsns/urls.py](file://backend/bsns/urls.py#L1-L20)
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L13)
- [backend/llm/urls.py](file://backend/llm/urls.py#L1-L20)
- [backend/menu/urls.py](file://backend/menu/urls.py#L1-L10)
- [backend/role/urls.py](file://backend/role/urls.py#L1-L20)

## 性能考虑
- 分页与排序
  - 用户搜索、部门/岗位搜索均使用分页器，建议前端传入合理的 pageNum/pageSize。
- 数据查询
  - 登录构建菜单树时对菜单集合进行去重与排序，注意数据量较大时的 SQL 性能。
- 文件上传
  - 头像上传采用分块写入，建议限制文件大小与类型，避免磁盘压力过大。
- 外部抓取
  - 智能情报榜单抓取依赖网络与解析，建议设置超时与降级策略，失败时返回缓存数据。
- SSE 流式响应
  - 流式聊天使用 SSE，注意浏览器与代理对长连接的支持，必要时配置反向代理缓冲区。

## 故障排查指南
- 认证相关
  - 缺少行为验证码 token 或已过期：检查 /user/behavior-captcha 返回的 token 是否正确传递。
  - 登录失败：确认用户名/密码正确，且行为验证码通过。
- 用户管理
  - 上传头像失败：检查 MEDIA_ROOT 权限、文件类型与大小限制。
  - 批量删除用户：确认传入 idList 非空，且不包含受保护角色。
- 组织架构
  - 删除部门/岗位失败：检查是否存在子部门/子菜单或关联数据。
- 权限与角色
  - 删除角色失败：确认角色是否存在、是否为受保护角色。
- LLM 聊天
  - LangChain 未安装：根据返回提示安装依赖后重试。
  - SSE 连接中断：检查网络与代理配置，确认返回 Content-Type 为 text/event-stream。
- GraphQL
  - GraphiQL 无法访问：确认 /graphql 与 /graphql/ 均已挂载。

章节来源
- [backend/user/views.py](file://backend/user/views.py#L25-L114)
- [backend/user/views.py](file://backend/user/views.py#L200-L323)
- [backend/user/views.py](file://backend/user/views.py#L594-L679)
- [backend/bsns/views.py](file://backend/bsns/views.py#L94-L144)
- [backend/bsns/views.py](file://backend/bsns/views.py#L233-L242)
- [backend/role/views.py](file://backend/role/views.py#L143-L203)
- [backend/llm/views.py](file://backend/llm/views.py#L89-L170)

## 结论
本项目提供了较为完整的认证、用户管理、组织架构、权限体系、情报榜单与 LLM 聊天能力，并通过统一的根路由进行模块化组织。建议在生产环境中完善鉴权中间件、参数校验、日志监控与缓存策略，以提升安全性与稳定性。

## 附录

### API 使用最佳实践
- 统一使用 JSON 请求体（除文件上传外），并设置 Content-Type。
- 认证接口必须携带行为验证码 token，避免被风控拦截。
- 分页查询建议固定合理的 pageSize，避免过大导致性能问题。
- 头像上传前先获取验证码 ID 并完成图形验证码，再提交文件。
- LLM 聊天建议使用流式接口以获得更好的交互体验。

### 错误码约定（常见）
- 200：成功
- 400：参数错误/请求格式错误
- 401：未授权（缺少或无效的 Authorization）
- 404：资源不存在
- 410：验证码过期
- 500：服务器内部错误
- 503：服务不可用（如 LangChain 未安装）