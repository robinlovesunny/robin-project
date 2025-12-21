# API参考

<cite>
**本文档中引用的文件**  
- [mysite/urls.py](file://backend/mysite/urls.py)
- [user/urls.py](file://backend/user/urls.py)
- [role/urls.py](file://backend/role/urls.py)
- [menu/urls.py](file://backend/menu/urls.py)
- [intelligence/urls.py](file://backend/intelligence/urls.py)
- [llm/urls.py](file://backend/llm/urls.py)
- [schema.py](file://backend/mysite/schema.py)
- [user/views.py](file://backend/user/views.py)
- [role/views.py](file://backend/role/views.py)
- [menu/views.py](file://backend/menu/views.py)
- [intelligence/views.py](file://backend/intelligence/views.py)
- [llm/views.py](file://backend/llm/views.py)
- [user/models.py](file://backend/user/models.py)
- [role/models.py](file://backend/role/models.py)
- [menu/models.py](file://backend/menu/models.py)
- [intelligence/models.py](file://backend/intelligence/models.py)
- [llm/models.py](file://backend/llm/models.py)
</cite>

## 目录
1. [简介](#简介)
2. [RESTful API 接口](#restful-api-接口)
   1. [/api/users/ 用户管理接口](#apiusers-用户管理接口)
   2. [/api/roles/ 角色管理接口](#apiroles-角色管理接口)
   3. [/api/menus/ 菜单管理接口](#apimenus-菜单管理接口)
   4. [/api/intelligence/ 情报管理接口](#apiintelligence-情报管理接口)
   5. [/api/llm/ LLM 聊天机器人接口](#apillm-llm-聊天机器人接口)
3. [GraphQL 接口](#graphql-接口)
4. [错误处理规范](#错误处理规范)
5. [分页策略](#分页策略)
6. [速率限制](#速率限制)
7. [认证机制](#认证机制)
8. [实际调用示例](#实际调用示例)

## 简介
本API参考文档详细描述了Django项目中的所有公开接口，包括RESTful API和GraphQL接口。文档基于项目的urls.py文件梳理了/api/users/、/api/roles/、/api/menus/等资源的完整接口列表，提供了详细的HTTP方法、URL路径、请求参数、请求体结构、响应格式、状态码及认证要求。同时，文档还说明了GraphQL接口的查询方式，包括可用的Query和Mutation类型，并涵盖了错误处理规范、分页策略、速率限制等生产级API特性。

**文档来源**
- [mysite/urls.py](file://backend/mysite/urls.py)

## RESTful API 接口

### /api/users/ 用户管理接口
用户管理模块提供了一系列用于用户身份验证、信息管理、状态控制和文件上传的API接口。

#### 登录接口
- **HTTP方法**: POST
- **URL路径**: `/user/login`
- **认证要求**: 无需认证
- **请求参数**:
  - `username` (string): 用户名
  - `password` (string): 密码
  - `captcha` (string): 验证码
  - `captcha_id` (string): 验证码ID
- **请求体**: 无
- **响应格式**:
```json
{
  "code": 200,
  "token": "jwt_token_string",
  "user": {
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "phonenumber": "13800138000",
    "avatar": "/media/userAvatar/20231201120000.png",
    "status": "0",
    "create_time": "2023-01-01T00:00:00Z",
    "update_time": "2023-12-01T12:00:00Z",
    "remark": "系统管理员"
  },
  "info": "登录成功",
  "menuList": [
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
      "update_time": "2023-01-01",
      "remark": null,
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
          "update_time": "2023-01-01",
          "remark": null
        }
      ]
    }
  ]
}
```
- **状态码**:
  - 200: 登录成功
  - 400: 请求参数错误或验证码错误
  - 500: 用户名或密码错误

**来源**
- [user/urls.py](file://backend/user/urls.py#L5)
- [user/views.py](file://backend/user/views.py#L106-L236)

#### 验证码接口
- **HTTP方法**: GET
- **URL路径**: `/user/captcha`
- **认证要求**: 无需认证
- **请求参数**:
  - `get_id=1`: 获取验证码ID和图片URL
  - `id={captcha_id}`: 根据ID获取验证码图片
- **请求体**: 无
- **响应格式**:
  - 获取验证码ID时返回JSON:
```json
{
  "captcha_id": "a1b2c3d4",
  "image_url": "/user/captcha?id=a1b2c3d4",
  "timestamp": "1701417600"
}
```
  - 获取验证码图片时返回PNG图像
- **状态码**:
  - 200: 成功获取
  - 404: 验证码不存在
  - 410: 验证码已过期

**来源**
- [user/urls.py](file://backend/user/urls.py#L16)
- [user/views.py](file://backend/user/views.py#L22-L97)

#### 用户信息保存接口
- **HTTP方法**: POST
- **URL路径**: `/user/save`
- **认证要求**: JWT认证
- **请求参数**: 无
- **请求体**:
```json
{
  "id": -1,
  "username": "newuser",
  "password": "123456",
  "email": "newuser@example.com",
  "phonenumber": "13800138001",
  "avatar": "/media/userAvatar/20231201120001.png",
  "status": "0",
  "remark": "新用户"
}
```
- **响应格式**:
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

**来源**
- [user/urls.py](file://backend/user/urls.py#L8)
- [user/views.py](file://backend/user/views.py#L310-L395)

#### 用户搜索接口
- **HTTP方法**: POST
- **URL路径**: `/user/search`
- **认证要求**: JWT认证
- **请求参数**: 无
- **请求体**:
```json
{
  "pageNum": 1,
  "pageSize": 10,
  "query": "admin"
}
```
- **响应格式**:
```json
{
  "code": 200,
  "userList": [
    {
      "id": 1,
      "username": "admin",
      "email": "admin@example.com",
      "phonenumber": "13800138000",
      "avatar": "/media/userAvatar/20231201120000.png",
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
  - 401: 无访问权限

**来源**
- [user/urls.py](file://backend/user/urls.py#L13)
- [user/views.py](file://backend/user/views.py#L572-L628)

#### 批量删除用户接口
- **HTTP方法**: DELETE
- **URL路径**: `/user/action` (通过请求体中的操作类型区分)
- **认证要求**: JWT认证
- **请求参数**: 无
- **请求体**:
```json
{
  "idList": [2, 3, 4]
}
```
或
```json
{
  "id": 2
}
```
- **响应格式**:
```json
{
  "code": 200,
  "info": "成功删除用户: user2, user3, user4"
}
```
- **状态码**:
  - 200: 删除成功
  - 400: 缺少用户ID参数
  - 404: 用户不存在
  - 500: 服务器内部错误

**来源**
- [user/views.py](file://backend/user/views.py#L630-L712)

### /api/roles/ 角色管理接口
角色管理模块提供了角色的增删改查、权限分配和菜单查询等API接口。

#### 角色搜索接口
- **HTTP方法**: POST
- **URL路径**: `/role/search`
- **认证要求**: JWT认证
- **请求参数**: 无
- **请求体**:
```json
{
  "query": "管理员",
  "pageNum": 1,
  "pageSize": 10
}
```
- **响应格式**:
```json
{
  "code": 200,
  "roleList": [
    {
      "id": 1,
      "name": "管理员",
      "code": "admin",
      "create_time": "2023-01-01",
      "update_time": "2023-01-01",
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

**来源**
- [role/urls.py](file://backend/role/urls.py#L8)
- [role/views.py](file://backend/role/views.py#L25-L67)

#### 角色操作接口
- **HTTP方法**: 
  - POST: 添加角色
  - PUT: 更新角色
  - DELETE: 删除角色
- **URL路径**: `/role/action`
- **认证要求**: JWT认证
- **请求参数**: 无
- **请求体**:
  - 添加角色:
```json
{
  "name": "普通用户",
  "code": "user",
  "remark": "普通用户角色"
}
```
  - 更新角色:
```json
{
  "id": 2,
  "name": "普通用户",
  "code": "user",
  "remark": "已修改的普通用户角色"
}
```
  - 删除角色:
```json
[1, 2]
```
- **响应格式**:
```json
{
  "code": 200,
  "message": "角色添加成功",
  "id": 2
}
```
- **状态码**:
  - 200: 操作成功
  - 400: 请求参数格式错误
  - 404: 角色不存在
  - 500: 操作失败

**来源**
- [role/urls.py](file://backend/role/urls.py#L10)
- [role/views.py](file://backend/role/views.py#L75-L202)

#### 角色详情接口
- **HTTP方法**: GET
- **URL路径**: `/role/detail/{role_id}`
- **认证要求**: JWT认证
- **请求参数**: 无
- **请求体**: 无
- **响应格式**:
```json
{
  "code": 200,
  "role": {
    "id": 1,
    "name": "管理员",
    "code": "admin",
    "create_time": "2023-01-01",
    "update_time": "2023-01-01",
    "remark": "系统管理员角色"
  },
  "message": "获取成功"
}
```
- **状态码**:
  - 200: 获取成功
  - 404: 角色不存在
  - 500: 获取失败

**来源**
- [role/urls.py](file://backend/role/urls.py#L12)
- [role/views.py](file://backend/role/views.py#L205-L234)

#### 角色菜单权限查询接口
- **HTTP方法**: GET
- **URL路径**: `/role/menus`
- **认证要求**: JWT认证
- **请求参数**:
  - `id` (integer): 角色ID
- **请求体**: 无
- **响应格式**:
```json
{
  "code": 200,
  "menuIdList": [1, 2, 3],
  "message": "获取成功"
}
```
- **状态码**:
  - 200: 获取成功
  - 400: 缺少角色ID参数
  - 404: 角色不存在
  - 500: 获取失败

**来源**
- [role/urls.py](file://backend/role/urls.py#L14)
- [role/views.py](file://backend/role/views.py#L237-L277)

#### 角色权限分配接口
- **HTTP方法**: POST
- **URL路径**: `/role/grant`
- **认证要求**: JWT认证
- **请求参数**: 无
- **请求体**:
```json
{
  "id": 1,
  "menuIds": [1, 2, 3, 4]
}
```
- **响应格式**:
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

**来源**
- [role/urls.py](file://backend/role/urls.py#L16)
- [role/views.py](file://backend/role/views.py#L280-L326)

### /api/menus/ 菜单管理接口
菜单管理模块提供了菜单树的获取接口。

#### 菜单树列表接口
- **HTTP方法**: GET
- **URL路径**: `/menu/treeList`
- **认证要求**: JWT认证
- **请求参数**: 无
- **请求体**: 无
- **响应格式**:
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
      "update_time": "2023-01-01",
      "remark": null,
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
          "update_time": "2023-01-01",
          "remark": null
        }
      ]
    }
  ]
}
```
- **状态码**:
  - 200: 获取成功

**来源**
- [menu/urls.py](file://backend/menu/urls.py#L8)
- [menu/views.py](file://backend/menu/views.py#L22-L48)

### /api/intelligence/ 情报管理接口
情报管理模块提供了基于DRF的RESTful API接口。

#### 情报榜单接口
- **HTTP方法**: 
  - GET: 获取榜单列表
  - POST: 同步数据
- **URL路径**: `/intelligence/leaderboard/`
- **认证要求**: JWT认证
- **请求参数**: 无
- **请求体**: 无 (GET) 或 空对象 (POST)
- **响应格式**:
  - GET:
```json
[
  {
    "id": 1,
    "rank": 1,
    "name": "应用A",
    "description": "应用A的描述",
    "revenue": "100万",
    "growth": "10%",
    "founder": "创始人A",
    "status": "活跃",
    "website_url": "https://app-a.com",
    "created_at": "2023-01-01T00:00:00Z",
    "updated_at": "2023-12-01T12:00:00Z"
  }
]
```
  - POST:
```json
{
  "status": "success",
  "message": "Sync completed successfully"
}
```
- **状态码**:
  - 200: 操作成功
  - 500: 操作失败

**来源**
- [intelligence/urls.py](file://backend/intelligence/urls.py#L9)
- [intelligence/views.py](file://backend/intelligence/views.py#L8-L19)

### /api/llm/ LLM 聊天机器人接口
LLM模块提供了聊天、对话管理等API接口。

#### 同步聊天接口
- **HTTP方法**: POST
- **URL路径**: `/llm/chat/`
- **认证要求**: 无
- **请求参数**: 无
- **请求体**:
```json
{
  "message": "你好",
  "conversation_id": 1,
  "system_prompt": "你是一个有用的助手"
}
```
- **响应格式**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "content": "你好！有什么可以帮助你的吗？",
    "conversation_id": 1
  }
}
```
- **状态码**:
  - 200: 成功
  - 400: 消息不能为空或无效的JSON数据
  - 503: LangChain未安装
  - 500: 服务器错误

**来源**
- [llm/urls.py](file://backend/llm/urls.py#L11)
- [llm/views.py](file://backend/llm/views.py#L19-L86)

#### 流式聊天接口
- **HTTP方法**: POST
- **URL路径**: `/llm/chat/stream/`
- **认证要求**: 无
- **请求参数**: 无
- **请求体**:
```json
{
  "message": "请写一首诗",
  "conversation_id": 1,
  "system_prompt": "你是一个诗人"
}
```
- **响应格式**: Server-Sent Events (SSE) 流式响应
```text
data: {"content": "春"}
data: {"content": "天"}
data: {"content": "来"}
data: {"content": "了"}
data: {"done": true, "full_content": "春天来了"}
```
- **状态码**:
  - 200: 成功
  - 400: 消息不能为空或无效的JSON数据
  - 503: LangChain未安装
  - 500: 服务器错误

**来源**
- [llm/urls.py](file://backend/llm/urls.py#L12)
- [llm/views.py](file://backend/llm/views.py#L89-L164)

#### 创建对话接口
- **HTTP方法**: POST
- **URL路径**: `/llm/conversations/create/`
- **认证要求**: 无
- **请求参数**: 无
- **请求体**:
```json
{
  "title": "新对话"
}
```
- **响应格式**:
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
  - 200: 成功
  - 500: 服务器错误

**来源**
- [llm/urls.py](file://backend/llm/urls.py#L16)
- [llm/views.py](file://backend/llm/views.py#L174-L199)

#### 获取对话列表接口
- **HTTP方法**: GET
- **URL路径**: `/llm/conversations/`
- **认证要求**: 无
- **请求参数**: 无
- **请求体**: 无
- **响应格式**:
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
  - 200: 成功
  - 500: 服务器错误

**来源**
- [llm/urls.py](file://backend/llm/urls.py#L15)
- [llm/views.py](file://backend/llm/views.py#L206-L223)

#### 获取单个对话接口
- **HTTP方法**: GET
- **URL路径**: `/llm/conversations/{conversation_id}/`
- **认证要求**: 无
- **请求参数**: 无
- **请求体**: 无
- **响应格式**:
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
        "content": "你好！有什么可以帮助你的吗？",
        "created_at": "2023-12-01T12:00:05Z"
      }
    ]
  }
}
```
- **状态码**:
  - 200: 成功
  - 404: 对话不存在
  - 500: 服务器错误

**来源**
- [llm/urls.py](file://backend/llm/urls.py#L17)
- [llm/views.py](file://backend/llm/views.py#L228-L249)

#### 删除对话接口
- **HTTP方法**: DELETE
- **URL路径**: `/llm/conversations/{conversation_id}/delete/`
- **认证要求**: 无
- **请求参数**: 无
- **请求体**: 无
- **响应格式**:
```json
{
  "code": 200,
  "message": "删除成功"
}
```
- **状态码**:
  - 200: 成功
  - 404: 对话不存在
  - 500: 服务器错误

**来源**
- [llm/urls.py](file://backend/llm/urls.py#L18)
- [llm/views.py](file://backend/llm/views.py#L258-L269)

## GraphQL 接口
系统提供了GraphQL接口，可通过`/graphql/`端点访问。

### 查询类型 (Query)
当前系统只定义了一个简单的查询：
- `hello`: 返回字符串"Hello, GraphQL!"

**示例查询**:
```graphql
query {
  hello
}
```

**响应**:
```json
{
  "data": {
    "hello": "Hello, GraphQL!"
  }
}
```

**来源**
- [mysite/schema.py](file://backend/mysite/schema.py#L3-L5)

## 错误处理规范
系统采用统一的错误响应格式，所有错误响应都遵循以下结构：

```json
{
  "code": 400,
  "info": "错误描述信息"
}
```

或

```json
{
  "code": 500,
  "message": "错误描述信息"
}
```

### 常见错误码
- **400 Bad Request**: 请求参数错误、数据格式错误
- **401 Unauthorized**: 未授权访问、JWT令牌无效
- **404 Not Found**: 资源不存在
- **410 Gone**: 资源已过期（如验证码）
- **500 Internal Server Error**: 服务器内部错误
- **503 Service Unavailable**: 服务不可用（如LangChain未安装）

**来源**
- [user/views.py](file://backend/user/views.py)
- [role/views.py](file://backend/role/views.py)
- [llm/views.py](file://backend/llm/views.py)

## 分页策略
系统在多个接口中实现了分页功能，采用标准的分页参数：

### 分页参数
- `pageNum` (integer): 当前页码，从1开始
- `pageSize` (integer): 每页大小，默认10

### 分页响应
分页接口的响应包含以下字段：
- `code`: 响应码
- `data` 或具体资源列表: 当前页的数据
- `total`: 总记录数
- `message` 或 `info`: 操作结果描述

**来源**
- [user/views.py](file://backend/user/views.py#L572-L628)
- [role/views.py](file://backend/role/views.py#L25-L67)

## 速率限制
当前系统未实现显式的速率限制机制。建议在生产环境中通过以下方式实现：
1. 使用Django REST framework的`throttling`机制
2. 在Nginx等反向代理服务器上配置速率限制
3. 使用Redis等缓存系统实现自定义的速率限制逻辑

## 认证机制
系统采用JWT（JSON Web Token）进行身份认证。

### JWT认证流程
1. 用户通过`/user/login`接口登录，提供用户名、密码和验证码
2. 服务器验证凭证，生成JWT令牌并返回
3. 客户端在后续请求的`Authorization`头中携带JWT令牌
4. 服务器验证JWT令牌的有效性，授权访问受保护的资源

### 认证头格式
```
Authorization: Bearer <jwt_token>
```

**来源**
- [user/views.py](file://backend/user/views.py#L106-L236)
- [user/views.py](file://backend/user/views.py#L240-L276)

## 实际调用示例

### 登录示例
使用curl命令进行登录：

```bash
# 首先获取验证码ID
curl -X GET "http://localhost:8000/user/captcha?get_id=1"

# 假设返回的验证码ID为"a1b2c3d4"，验证码为"ABCD"
# 使用获取到的验证码ID和验证码进行登录
curl -X POST "http://localhost:8000/user/login?username=admin&password=123456&captcha=ABCD&captcha_id=a1b2c3d4"
```

### 获取用户列表示例
使用curl命令获取用户列表（需要有效的JWT令牌）：

```bash
curl -X POST "http://localhost:8000/user/search" \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..." \
  -H "Content-Type: application/json" \
  -d '{
    "pageNum": 1,
    "pageSize": 10,
    "query": "admin"
  }'
```

### 流式聊天示例
使用curl命令测试流式聊天：

```bash
curl -X POST "http://localhost:8000/llm/chat/stream/" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "请写一首关于春天的诗",
    "system_prompt": "你是一个诗人"
  }'
```

**来源**
- [user/views.py](file://backend/user/views.py#L106-L236)
- [user/views.py](file://backend/user/views.py#L572-L628)
- [llm/views.py](file://backend/llm/views.py#L89-L164)