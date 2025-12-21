# RESTful API 接口

<cite>
**本文档引用的文件**  
- [mysite/urls.py](file://backend/mysite/urls.py)
- [user/urls.py](file://backend/user/urls.py)
- [user/views.py](file://backend/user/views.py)
- [user/models.py](file://backend/user/models.py)
- [role/urls.py](file://backend/role/urls.py)
- [role/views.py](file://backend/role/views.py)
- [role/models.py](file://backend/role/models.py)
- [menu/urls.py](file://backend/menu/urls.py)
- [menu/views.py](file://backend/menu/views.py)
- [menu/models.py](file://backend/menu/models.py)
- [intelligence/urls.py](file://backend/intelligence/urls.py)
- [intelligence/views.py](file://backend/intelligence/views.py)
- [intelligence/models.py](file://backend/intelligence/models.py)
- [llm/urls.py](file://backend/llm/urls.py)
- [llm/views.py](file://backend/llm/views.py)
- [llm/models.py](file://backend/llm/models.py)
</cite>

## 目录
1. [简介](#简介)
2. [通用设计规范](#通用设计规范)
3. [用户模块 (/api/user/)](#用户模块-apiuser)
4. [角色模块 (/api/role/)](#角色模块-apirole)
5. [菜单模块 (/api/menu/)](#菜单模块-apimenu)
6. [情报管理模块 (/api/intelligence/)](#情报管理模块-apiintelligence)
7. [LLM 聊天机器人模块 (/api/llm/)](#llm-聊天机器人模块-apillm)
8. [典型调用场景示例](#典型调用场景示例)

## 简介
本API文档详细描述了基于Django框架构建的后端系统所提供的RESTful接口。系统通过模块化设计，提供了用户管理、角色权限、菜单配置、情报数据和LLM聊天机器人等核心功能。所有接口均遵循统一的响应格式和认证机制，确保前后端交互的一致性和安全性。

**文档来源**
- [mysite/urls.py](file://backend/mysite/urls.py#L1-L25)

## 通用设计规范

### 认证要求
所有需要身份验证的接口均使用JWT（JSON Web Token）进行认证。用户需在HTTP请求头中包含`Authorization`字段，格式为`Bearer <token>`。用户登录成功后，服务器会返回JWT令牌。

### 分页策略
对于返回列表数据的接口，采用基于`limit/offset`的分页机制。请求参数通常包含：
- `pageNum`: 当前页码（从1开始）
- `pageSize`: 每页记录数

响应数据中包含：
- `total`: 总记录数
- `data`: 当前页的数据列表

### 错误响应格式
所有错误响应遵循统一的JSON格式：
```json
{
  "code": 状态码,
  "info": "错误描述信息"
}
```

### 速率限制
系统对部分敏感接口（如登录、验证码）实施了速率限制，防止暴力破解和滥用。

### CORS跨域配置
系统已配置CORS（跨域资源共享），允许前端应用在不同域名下安全调用API。

**文档来源**
- [user/views.py](file://backend/user/views.py#L106-L236)
- [role/views.py](file://backend/role/views.py#L25-L203)

## 用户模块 (/api/user/)

### 用户登录
- **HTTP方法**: POST
- **URL路径**: `/api/user/login`
- **认证要求**: 无
- **请求参数**:
  - 查询参数:
    - `username`: 用户名
    - `password`: 密码
    - `captcha`: 验证码
    - `captcha_id`: 验证码ID
- **请求体**: 无
- **响应数据结构**:
```json
{
  "code": 200,
  "token": "JWT令牌",
  "user": {
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "phonenumber": "13800138000",
    "avatar": "media/userAvatar/20231201120000.png",
    "status": "0",
    "create_time": "2023-01-01T00:00:00Z",
    "update_time": "2023-12-01T12:00:00Z",
    "remark": "系统管理员"
  },
  "info": "登录成功",
  "menuList": [...]
}
```
- **状态码**:
  - 200: 登录成功
  - 400: 参数错误或验证码错误
  - 500: 用户名或密码错误

**文档来源**
- [user/urls.py](file://backend/user/urls.py#L5)
- [user/views.py](file://backend/user/views.py#L106-L236)

### 获取验证码
- **HTTP方法**: GET
- **URL路径**: `/api/user/captcha`
- **认证要求**: 无
- **请求参数**:
  - 查询参数:
    - `get_id=1`: 获取验证码ID和图片URL
    - `id=<captcha_id>`: 根据ID获取验证码图片
- **请求体**: 无
- **响应数据结构**:
  - 当`get_id=1`时:
```json
{
  "captcha_id": "a1b2c3d4",
  "image_url": "/api/user/captcha?id=a1b2c3d4",
  "timestamp": "1701384000"
}
```
  - 当`id=<captcha_id>`时: 返回PNG图片数据
- **状态码**:
  - 200: 成功
  - 404: 验证码不存在
  - 410: 验证码已过期

**文档来源**
- [user/urls.py](file://backend/user/urls.py#L16)
- [user/views.py](file://backend/user/views.py#L22-L104)

### 测试访问
- **HTTP方法**: GET
- **URL路径**: `/api/user/test`
- **认证要求**: 需要有效的JWT令牌
- **请求参数**: 无
- **请求体**: 无
- **响应数据结构**:
```json
{
  "code": 200,
  "info": "测试！",
  "data": [
    {
      "id": 1,
      "username": "admin",
      "password": "123456",
      "email": "admin@example.com",
      "phonenumber": "13800138000",
      "avatar": "media/userAvatar/20231201120000.png",
      "status": "0",
      "create_time": "2023-01-01T00:00:00Z",
      "update_time": "2023-12-01T12:00:00Z",
      "remark": "系统管理员"
    }
  ]
}
```
- **状态码**:
  - 200: 访问成功
  - 401: 未授权

**文档来源**
- [user/urls.py](file://backend/user/urls.py#L6)
- [user/views.py](file://backend/user/views.py#L240-L277)

### 保存用户信息
- **HTTP方法**: POST
- **URL路径**: `/api/user/save`
- **认证要求**: 需要有效的JWT令牌
- **请求参数**: 无
- **请求体**:
```json
{
  "id": -1, // -1表示新建，其他值表示修改
  "username": "newuser",
  "password": "123456",
  "email": "newuser@example.com",
  "phonenumber": "13800138001",
  "avatar": "media/userAvatar/20231201120001.png",
  "status": "0",
  "remark": "新用户"
}
```
- **响应数据结构**:
```json
{
  "code": 200,
  "info": "用户添加成功！"
}
```
- **状态码**:
  - 200: 操作成功
  - 400: 请求数据格式错误
  - 500: 服务器内部错误

**文档来源**
- [user/urls.py](file://backend/user/urls.py#L8)
- [user/views.py](file://backend/user/views.py#L310-L396)

### 重置密码
- **HTTP方法**: GET
- **URL路径**: `/api/user/resetPassword`
- **认证要求**: 需要有效的JWT令牌
- **请求参数**:
  - 查询参数:
    - `id`: 用户ID
- **请求体**: 无
- **响应数据结构**:
```json
{
  "code": 200
}
```
- **状态码**:
  - 200: 重置成功
  - 404: 用户不存在

**文档来源**
- [user/urls.py](file://backend/user/urls.py#L9)
- [user/views.py](file://backend/user/views.py#L398-L437)

### 修改用户状态
- **HTTP方法**: POST
- **URL路径**: `/api/user/changeStatus`
- **认证要求**: 需要有效的JWT令牌
- **请求参数**: 无
- **请求体**:
```json
{
  "id": 1,
  "status": "1"
}
```
- **响应数据结构**:
```json
{
  "code": 200
}
```
- **状态码**:
  - 200: 修改成功
  - 404: 用户不存在

**文档来源**
- [user/urls.py](file://backend/user/urls.py#L10)
- [user/views.py](file://backend/user/views.py#L440-L485)

### 上传头像
- **HTTP方法**: POST
- **URL路径**: `/api/user/uploadAvatar`
- **认证要求**: 需要有效的JWT令牌
- **请求参数**: 无
- **请求体**: 表单数据，包含`avatar`文件字段
- **响应数据结构**:
```json
{
  "code": 200,
  "title": "20231201120001.png",
  "url": "media/userAvatar/20231201120001.png",
  "info": "头像上传成功"
}
```
- **状态码**:
  - 200: 上传成功
  - 400: 未接收到文件
  - 500: 上传失败

**文档来源**
- [user/urls.py](file://backend/user/urls.py#L11)
- [user/views.py](file://backend/user/views.py#L486-L551)

### 更新头像URL
- **HTTP方法**: POST
- **URL路径**: `/api/user/updateAvatar`
- **认证要求**: 需要有效的JWT令牌
- **请求参数**: 无
- **请求体**:
```json
{
  "id": 1,
  "avatar": "media/userAvatar/20231201120001.png"
}
```
- **响应数据结构**:
```json
{
  "code": 200
}
```
- **状态码**:
  - 200: 更新成功

**文档来源**
- [user/urls.py](file://backend/user/urls.py#L12)
- [user/views.py](file://backend/user/views.py#L553-L571)

### 搜索用户
- **HTTP方法**: POST
- **URL路径**: `/api/user/search`
- **认证要求**: 需要有效的JWT令牌
- **请求参数**: 无
- **请求体**:
```json
{
  "pageNum": 1,
  "pageSize": 10,
  "query": "admin"
}
```
- **响应数据结构**:
```json
{
  "code": 200,
  "userList": [
    {
      "id": 1,
      "username": "admin",
      "email": "admin@example.com",
      "phonenumber": "13800138000",
      "avatar": "media/userAvatar/20231201120000.png",
      "status": 0,
      "create_time": "2023-01-01T00:00:00Z",
      "update_time": "2023-12-01T12:00:00Z",
      "remark": "系统管理员",
      "roleList": [
        {
          "id": 1,
          "name": "管理员"
        }
      ]
    }
  ],
  "total": 1
}
```
- **状态码**:
  - 200: 查询成功

**文档来源**
- [user/urls.py](file://backend/user/urls.py#L13)
- [user/views.py](file://backend/user/views.py#L572-L629)

### 检查用户名
- **HTTP方法**: POST
- **URL路径**: `/api/user/check`
- **认证要求**: 无
- **请求参数**: 无
- **请求体**:
```json
{
  "username": "newuser"
}
```
- **响应数据结构**:
```json
{
  "code": 200,
  "info": "用户名可以使用！"
}
```
或
```json
{
  "code": 500,
  "info": "用户名已存在！"
}
```
- **状态码**:
  - 200: 用户名可用
  - 500: 用户名已存在

**文档来源**
- [user/urls.py](file://backend/user/urls.py#L15)
- [user/views.py](file://backend/user/views.py#L715-L769)

### 获取用户详情
- **HTTP方法**: GET
- **URL路径**: `/api/user/action`
- **认证要求**: 需要有效的JWT令牌
- **请求参数**:
  - 查询参数:
    - `id`: 用户ID
- **请求体**: 无
- **响应数据结构**:
```json
{
  "code": 200,
  "user": {
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "phonenumber": "13800138000",
    "avatar": "media/userAvatar/20231201120000.png",
    "status": "0",
    "create_time": "2023-01-01T00:00:00Z",
    "update_time": "2023-12-01T12:00:00Z",
    "remark": "系统管理员"
  },
  "info": "操作成功"
}
```
- **状态码**:
  - 200: 获取成功
  - 404: 用户不存在

**文档来源**
- [user/urls.py](file://backend/user/urls.py#L14)
- [user/views.py](file://backend/user/views.py#L771-L799)

## 角色模块 (/api/role/)

### 角色搜索
- **HTTP方法**: POST
- **URL路径**: `/api/role/search`
- **认证要求**: 需要有效的JWT令牌
- **请求参数**: 无
- **请求体**:
```json
{
  "pageNum": 1,
  "pageSize": 10,
  "query": "管理员"
}
```
- **响应数据结构**:
```json
{
  "code": 200,
  "roleList": [
    {
      "id": 1,
      "name": "管理员",
      "code": "admin",
      "create_time": "2023-01-01",
      "update_time": "2023-12-01",
      "remark": "系统管理员角色"
    }
  ],
  "total": 1,
  "message": "查询成功"
}
```
- **状态码**:
  - 200: 查询成功
  - 500: 查询失败

**文档来源**
- [role/urls.py](file://backend/role/urls.py#L8)
- [role/views.py](file://backend/role/views.py#L25-L73)

### 角色操作
- **HTTP方法**: POST/PUT/DELETE
- **URL路径**: `/api/role/action`
- **认证要求**: 需要有效的JWT令牌
- **POST - 添加角色**
  - **请求体**:
  ```json
  {
    "name": "普通用户",
    "code": "user",
    "remark": "普通用户角色"
  }
  ```
  - **响应**:
  ```json
  {
    "code": 200,
    "message": "角色添加成功",
    "id": 2
  }
  ```
- **PUT - 更新角色**
  - **请求体**:
  ```json
  {
    "id": 2,
    "name": "标准用户",
    "code": "standard_user",
    "remark": "标准用户角色"
  }
  ```
  - **响应**:
  ```json
  {
    "code": 200,
    "message": "角色更新成功"
  }
  ```
- **DELETE - 删除角色**
  - **请求体**: 角色ID数组
  ```json
  [2, 3]
  ```
  - **响应**:
  ```json
  {
    "code": 200,
    "message": "成功删除 2 个角色"
  }
  ```
- **状态码**:
  - 200: 操作成功
  - 400: 请求参数格式错误
  - 404: 角色不存在
  - 500: 操作失败

**文档来源**
- [role/urls.py](file://backend/role/urls.py#L10)
- [role/views.py](file://backend/role/views.py#L75-L203)

### 角色详情
- **HTTP方法**: GET
- **URL路径**: `/api/role/detail/<int:role_id>`
- **认证要求**: 需要有效的JWT令牌
- **请求参数**: 无
- **请求体**: 无
- **响应数据结构**:
```json
{
  "code": 200,
  "role": {
    "id": 1,
    "name": "管理员",
    "code": "admin",
    "create_time": "2023-01-01",
    "update_time": "2023-12-01",
    "remark": "系统管理员角色"
  },
  "message": "获取成功"
}
```
- **状态码**:
  - 200: 获取成功
  - 404: 角色不存在
  - 500: 获取失败

**文档来源**
- [role/urls.py](file://backend/role/urls.py#L12)
- [role/views.py](file://backend/role/views.py#L205-L235)

### 角色菜单权限查询
- **HTTP方法**: GET
- **URL路径**: `/api/role/menus`
- **认证要求**: 需要有效的JWT令牌
- **请求参数**:
  - 查询参数:
    - `id`: 角色ID
- **请求体**: 无
- **响应数据结构**:
```json
{
  "code": 200,
  "menuIdList": [1, 2, 3, 4],
  "message": "获取成功"
}
```
- **状态码**:
  - 200: 获取成功
  - 400: 缺少角色ID参数
  - 404: 角色不存在
  - 500: 获取失败

**文档来源**
- [role/urls.py](file://backend/role/urls.py#L14)
- [role/views.py](file://backend/role/views.py#L237-L278)

### 角色权限分配
- **HTTP方法**: POST
- **URL路径**: `/api/role/grant`
- **认证要求**: 需要有效的JWT令牌
- **请求参数**: 无
- **请求体**:
```json
{
  "id": 1,
  "menuIds": [1, 2, 3, 4, 5]
}
```
- **响应数据结构**:
```json
{
  "code": 200,
  "message": "权限分配成功"
}
```
- **状态码**:
  - 200: 分配成功
  - 400: 缺少角色ID参数
  - 404: 角色不存在
  - 500: 分配失败

**文档来源**
- [role/urls.py](file://backend/role/urls.py#L16)
- [role/views.py](file://backend/role/views.py#L280-L327)

## 菜单模块 (/api/menu/)

### 获取菜单树
- **HTTP方法**: GET
- **URL路径**: `/api/menu/treeList`
- **认证要求**: 需要有效的JWT令牌
- **请求参数**: 无
- **请求体**: 无
- **响应数据结构**:
```json
{
  "code": 200,
  "treeList": [
    {
      "id": 1,
      "name": "系统管理",
      "icon": "el-icon-setting",
      "parent_id": 0,
      "order_num": 1,
      "path": "/system",
      "component": "Layout",
      "menu_type": "M",
      "perms": null,
      "create_time": "2023-01-01",
      "update_time": "2023-12-01",
      "remark": "系统管理目录",
      "children": [
        {
          "id": 2,
          "name": "用户管理",
          "icon": "el-icon-user",
          "parent_id": 1,
          "order_num": 1,
          "path": "user",
          "component": "system/user/index",
          "menu_type": "C",
          "perms": "system:user:list",
          "create_time": "2023-01-01",
          "update_time": "2023-12-01",
          "remark": "用户管理菜单"
        }
      ]
    }
  ]
}
```
- **状态码**:
  - 200: 获取成功

**文档来源**
- [menu/urls.py](file://backend/menu/urls.py#L8)
- [menu/views.py](file://backend/menu/views.py#L22-L48)

## 情报管理模块 (/api/intelligence/)

### 获取应用排行榜
- **HTTP方法**: GET
- **URL路径**: `/api/intelligence/leaderboard/`
- **认证要求**: 需要有效的JWT令牌
- **请求参数**: 无
- **请求体**: 无
- **响应数据结构**:
```json
[
  {
    "id": 1,
    "rank": 1,
    "name": "Notion",
    "description": "All-in-one workspace",
    "revenue": "$10M MRR",
    "growth": "20% MoM",
    "founder": "Ivan Zhao",
    "status": "Active",
    "website_url": "https://www.notion.so",
    "created_at": "2023-12-01T00:00:00Z",
    "updated_at": "2023-12-01T00:00:00Z"
  }
]
```
- **状态码**:
  - 200: 获取成功

**文档来源**
- [intelligence/urls.py](file://backend/intelligence/urls.py#L9)
- [intelligence/views.py](file://backend/intelligence/views.py#L8-L19)

### 同步信任MRR数据
- **HTTP方法**: POST
- **URL路径**: `/api/intelligence/leaderboard/sync/`
- **认证要求**: 需要有效的JWT令牌
- **请求参数**: 无
- **请求体**: 无
- **响应数据结构**:
```json
{
  "status": "success",
  "message": "Sync completed successfully"
}
```
或
```json
{
  "status": "error",
  "message": "同步失败原因",
  "code": 500
}
```
- **状态码**:
  - 200: 同步成功
  - 500: 同步失败

**文档来源**
- [intelligence/urls.py](file://backend/intelligence/urls.py#L9)
- [intelligence/views.py](file://backend/intelligence/views.py#L12-L19)

## LLM 聊天机器人模块 (/api/llm/)

### 同步聊天
- **HTTP方法**: POST
- **URL路径**: `/api/llm/chat/`
- **认证要求**: 无
- **请求参数**: 无
- **请求体**:
```json
{
  "message": "你好，世界！",
  "conversation_id": 1,
  "system_prompt": "你是一个有帮助的助手。"
}
```
- **响应数据结构**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "content": "你好！有什么我可以帮助你的吗？",
    "conversation_id": 1
  }
}
```
- **状态码**:
  - 200: 成功
  - 400: 消息不能为空或无效的JSON数据
  - 503: LangChain未安装
  - 500: 服务器错误

**文档来源**
- [llm/urls.py](file://backend/llm/urls.py#L11)
- [llm/views.py](file://backend/llm/views.py#L19-L87)

### 流式聊天
- **HTTP方法**: POST
- **URL路径**: `/api/llm/chat/stream/`
- **认证要求**: 无
- **请求参数**: 无
- **请求体**: 同同步聊天接口
- **响应数据结构**: Server-Sent Events (SSE) 流式响应
```
data: {"content": "你"}
data: {"content": "好"}
data: {"content": "！"}
data: {"done": true, "full_content": "你好！"}
```
- **状态码**:
  - 200: 成功
  - 400: 消息不能为空或无效的JSON数据
  - 503: LangChain未安装
  - 500: 服务器错误

**文档来源**
- [llm/urls.py](file://backend/llm/urls.py#L12)
- [llm/views.py](file://backend/llm/views.py#L89-L165)

### 创建对话
- **HTTP方法**: POST
- **URL路径**: `/api/llm/conversations/create/`
- **认证要求**: 无
- **请求参数**: 无
- **请求体**:
```json
{
  "title": "新对话"
}
```
- **响应数据结构**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "title": "新对话",
    "created_at": "2023-12-01T12:00:00Z"
  }
}
```
- **状态码**:
  - 200: 创建成功
  - 500: 服务器错误

**文档来源**
- [llm/urls.py](file://backend/llm/urls.py#L16)
- [llm/views.py](file://backend/llm/views.py#L174-L202)

### 获取对话列表
- **HTTP方法**: GET
- **URL路径**: `/api/llm/conversations/`
- **认证要求**: 无
- **请求参数**: 无
- **请求体**: 无
- **响应数据结构**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "id": 1,
      "title": "新对话",
      "created_at": "2023-12-01T12:00:00Z",
      "updated_at": "2023-12-01T12:05:00Z"
    }
  ]
}
```
- **状态码**:
  - 200: 获取成功
  - 500: 服务器错误

**文档来源**
- [llm/urls.py](file://backend/llm/urls.py#L15)
- [llm/views.py](file://backend/llm/views.py#L204-L226)

### 获取单个对话
- **HTTP方法**: GET
- **URL路径**: `/api/llm/conversations/<int:conversation_id>/`
- **认证要求**: 无
- **请求参数**: 无
- **请求体**: 无
- **响应数据结构**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "title": "新对话",
    "messages": [
      {
        "id": 1,
        "role": "user",
        "content": "你好",
        "created_at": "2023-12-01T12:00:00Z"
      },
      {
        "id": 2,
        "role": "assistant",
        "content": "你好！有什么我可以帮助你的吗？",
        "created_at": "2023-12-01T12:00:05Z"
      }
    ]
  }
}
```
- **状态码**:
  - 200: 获取成功
  - 404: 对话不存在
  - 500: 服务器错误

**文档来源**
- [llm/urls.py](file://backend/llm/urls.py#L17)
- [llm/views.py](file://backend/llm/views.py#L228-L255)

### 删除对话
- **HTTP方法**: DELETE
- **URL路径**: `/api/llm/conversations/<int:conversation_id>/delete/`
- **认证要求**: 无
- **请求参数**: 无
- **请求体**: 无
- **响应数据结构**:
```json
{
  "code": 200,
  "message": "删除成功"
}
```
- **状态码**:
  - 200: 删除成功
  - 404: 对话不存在
  - 500: 服务器错误

**文档来源**
- [llm/urls.py](file://backend/llm/urls.py#L18)
- [llm/views.py](file://backend/llm/views.py#L257-L275)

## 典型调用场景示例

### 用户登录获取Token
```bash
curl -X POST "http://localhost:8000/api/user/login?username=admin&password=123456&captcha=ABCD&captcha_id=a1b2c3d4" \
  -H "Content-Type: application/json"
```

### 分页查询角色列表
```bash
curl -X POST "http://localhost:8000/api/role/search" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your_jwt_token>" \
  -d '{
    "pageNum": 1,
    "pageSize": 10,
    "query": "管理员"
  }'
```

### 分配角色菜单权限
```bash
curl -X POST "http://localhost:8000/api/role/grant" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your_jwt_token>" \
  -d '{
    "id": 1,
    "menuIds": [1, 2, 3, 4, 5]
  }'
```

### 发起流式聊天
```bash
curl -X POST "http://localhost:8000/api/llm/chat/stream/" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "请用中文介绍你自己",
    "conversation_id": 1
  }'
```

**文档来源**
- [user/views.py](file://backend/user/views.py#L106-L236)
- [role/views.py](file://backend/role/views.py#L280-L327)
- [llm/views.py](file://backend/llm/views.py#L89-L165)