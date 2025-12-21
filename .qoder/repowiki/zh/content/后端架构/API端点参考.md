# API端点参考

<cite>
**本文档中引用的文件**  
- [mysite/urls.py](file://backend/mysite/urls.py)
- [user/urls.py](file://backend/user/urls.py)
- [role/urls.py](file://backend/role/urls.py)
- [menu/urls.py](file://backend/menu/urls.py)
- [intelligence/urls.py](file://backend/intelligence/urls.py)
- [llm/urls.py](file://backend/llm/urls.py)
- [user/views.py](file://backend/user/views.py)
- [role/views.py](file://backend/role/views.py)
- [menu/views.py](file://backend/menu/views.py)
- [intelligence/views.py](file://backend/intelligence/views.py)
- [llm/views.py](file://backend/llm/views.py)
- [user/models.py](file://backend/user/models.py)
- [role/models.py](file://backend/role/models.py)
- [menu/models.py](file://backend/menu/models.py)
- [request.js](file://frontend/src/util/request.js)
</cite>

## 目录
1. [项目概述](#项目概述)
2. [API路由结构](#api路由结构)
3. [用户管理API](#用户管理api)
4. [角色管理API](#角色管理api)
5. [菜单管理API](#菜单管理api)
6. [情报管理API](#情报管理api)
7. [LLM聊天机器人API](#llm聊天机器人api)
8. [认证与安全](#认证与安全)
9. [前端调用指南](#前端调用指南)
10. [错误处理策略](#错误处理策略)

## 项目概述
本项目是一个基于Django框架的Web应用，提供了用户管理、角色管理、菜单管理、情报管理和LLM聊天机器人等核心功能模块。系统采用RESTful API设计风格，通过JWT进行身份认证，实现了前后端分离的架构。本文档详细描述了各模块的API端点，为前端开发者提供清晰的调用指南。

**Section sources**
- [mysite/urls.py](file://backend/mysite/urls.py)

## API路由结构
系统采用模块化路由设计，所有API端点通过主路由文件`mysite/urls.py`进行统一管理，各功能模块通过URL前缀进行区分。

```mermaid
graph TB
subgraph "API路由结构"
A["/"] --> B["/user/"]
A["/"] --> C["/role/"]
A["/"] --> D["/menu/"]
A["/"] --> E["/intelligence/"]
A["/"]"] --> F["/llm/"]
A["/"] --> G["/bsns/"]
A["/"] --> H["/graphql"]
A["/"] --> I["/media/"]
end
```

**Diagram sources**
- [mysite/urls.py](file://backend/mysite/urls.py#L15-L24)

**Section sources**
- [mysite/urls.py](file://backend/mysite/urls.py#L1-L26)

## 用户管理API
用户管理模块提供用户登录、信息保存、搜索、状态修改等核心功能，通过`user/urls.py`定义相关API端点。

### 登录认证API
`LoginView`是系统的核心认证接口，处理用户登录请求并返回JWT令牌。

| 端点 | HTTP方法 | 描述 |
|------|---------|------|
| `/user/login` | POST | 用户登录认证 |

**请求参数（URL查询参数）：**
- `username`: 用户名
- `password`: 密码
- `behavior_token`: 无感验证码token

**请求示例：**
```
POST /user/login?username=admin&password=123456&behavior_token=abc123
```

**成功响应结构：**
```json
{
  "code": 200,
  "token": "jwt_token_string",
  "user": {
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "phonenumber": "13800138000",
    "avatar": "default.jpg",
    "status": "0",
    "create_time": "2023-01-01T00:00:00Z",
    "update_time": "2023-01-01T00:00:00Z",
    "remark": "管理员",
    "dept_id": 1,
    "dept_name": "技术部"
  },
  "info": "登录成功",
  "menuList": [
    {
      "id": 1,
      "name": "系统管理",
      "icon": "el-icon-setting",
      "parent_id": 0,
      "order_num": 1,
      "path": "/sys",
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
          "component": "sys/user/index",
          "menu_type": "C",
          "perms": "sys:user:list",
          "create_time": "2023-01-01",
          "update_time": "2023-01-01",
          "remark": null
        }
      ]
    }
  ]
}
```

**错误响应：**
- `400`: 缺少行为验证token或token已过期
- `500`: 用户名或密码错误

```mermaid
sequenceDiagram
participant 前端 as 前端应用
participant LoginView as LoginView
participant SysUser as SysUser
participant JWT as JWT
participant Menu as 菜单构建
前端->>LoginView : POST /user/login
LoginView->>LoginView : 验证行为token
alt token无效
LoginView-->>前端 : 400 错误
else token有效
LoginView->>SysUser : 查询用户凭证
alt 用户不存在
SysUser-->>LoginView : 异常
LoginView-->>前端 : 500 错误
else 用户存在
SysUser-->>LoginView : 用户对象
LoginView->>JWT : 生成JWT令牌
JWT-->>LoginView : token字符串
LoginView->>Menu : 构建菜单树
Menu-->>LoginView : 菜单列表
LoginView-->>前端 : 200 成功响应
end
end
```

**Diagram sources**
- [user/views.py](file://backend/user/views.py#L200-L322)

**Section sources**
- [user/urls.py](file://backend/user/urls.py#L5)
- [user/views.py](file://backend/user/views.py#L200-L322)

### 用户信息保存API
`SaveView`处理用户基本信息的添加和修改操作。

| 端点 | HTTP方法 | 描述 |
|------|---------|------|
| `/user/save` | POST | 保存用户信息 |

**请求体格式：**
```json
{
  "id": -1,  // -1表示新建，其他值表示修改
  "username": "newuser",
  "password": "123456",
  "email": "newuser@example.com",
  "phonenumber": "13800138001",
  "avatar": "default.jpg",
  "status": "0",
  "remark": "新用户",
  "dept_id": 1,
  "post_ids": [1, 2]
}
```

**响应结构：**
```json
{
  "code": 200,
  "info": "用户添加成功！"
}
```

**处理逻辑：**
- 新建用户时，自动分配普通角色（id=2）
- 修改用户时，更新用户-岗位关联关系
- 支持部门和岗位的多对多关联

```mermaid
flowchart TD
Start([开始]) --> ParseData["解析请求数据"]
ParseData --> CheckId{"ID是否为-1?"}
CheckId --> |是| CreateUser["创建新用户"]
CheckId --> |否| UpdateUser["更新现有用户"]
CreateUser --> SaveUser["保存用户到数据库"]
SaveUser --> AssignRole["分配默认角色"]
AssignRole --> SavePost["保存用户-岗位关联"]
SavePost --> ReturnSuccess["返回成功响应"]
UpdateUser --> FindUser["查找用户对象"]
FindUser --> UpdateFields["更新字段"]
UpdateFields --> DeletePost["删除原有岗位关联"]
DeletePost --> SaveNewPost["保存新岗位关联"]
SaveNewPost --> ReturnSuccess
ReturnSuccess --> End([结束])
```

**Diagram sources**
- [user/views.py](file://backend/user/views.py#L396-L503)

**Section sources**
- [user/urls.py](file://backend/user/urls.py#L8)
- [user/views.py](file://backend/user/views.py#L396-L503)

### 用户搜索API
`SearchView`提供分页搜索功能，返回用户数据及关联的角色、部门和岗位信息。

| 端点 | HTTP方法 | 描述 |
|------|---------|------|
| `/user/search` | POST | 分页搜索用户 |

**请求体格式：**
```json
{
  "pageNum": 1,
  "pageSize": 10,
  "query": "关键字"
}
```

**响应结构：**
```json
{
  "code": 200,
  "userList": [
    {
      "id": 1,
      "username": "admin",
      "email": "admin@example.com",
      "phonenumber": "13800138000",
      "avatar": "default.jpg",
      "status": 0,
      "create_time": "2023-01-01T00:00:00Z",
      "update_time": "2023-01-01T00:00:00Z",
      "remark": "管理员",
      "dept_id": 1,
      "dept_name": "技术部",
      "postList": [
        {
          "id": 1,
          "name": "开发工程师"
        }
      ],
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

**Section sources**
- [user/urls.py](file://backend/user/urls.py#L13)
- [user/views.py](file://backend/user/views.py#L680-L752)

### 其他用户管理API
| 端点 | HTTP方法 | 描述 | 请求方式 |
|------|---------|------|---------|
| `/user/resetPassword` | GET | 重置密码为123456 | URL参数: id |
| `/user/status` | POST | 修改用户状态 | JSON请求体 |
| `/user/uploadAvatar` | POST | 上传头像文件 | multipart/form-data |
| `/user/updateAvatar` | POST | 更新头像URL | JSON请求体 |
| `/user/check` | GET | 检查用户名是否已存在 | URL参数: username |
| `/user/updateUserPwd` | GET | 用户修改自己的密码 | URL参数: id, oldPwd, newPwd |

**上传头像响应：**
```json
{
  "code": 200,
  "title": "20231207123456.png",
  "url": "media/userAvatar/20231207123456.png",
  "info": "头像上传成功"
}
```

**Section sources**
- [user/urls.py](file://backend/user/urls.py#L9-L18)
- [user/views.py](file://backend/user/views.py#L506-L678)

## 角色管理API
角色管理模块提供角色的增删改查、权限分配等功能，通过`role/urls.py`定义相关API端点。

### 角色搜索API
`RoleSearchView`提供分页搜索功能。

| 端点 | HTTP方法 | 描述 |
|------|---------|------|
| `/role/search` | POST | 分页搜索角色 |

**请求体格式：**
```json
{
  "pageNum": 1,
  "pageSize": 10,
  "query": "关键字"
}
```

**响应结构：**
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
      "remark": "系统管理员"
    }
  ],
  "total": 1,
  "message": "查询成功"
}
```

**Section sources**
- [role/urls.py](file://backend/role/urls.py#L8)
- [role/views.py](file://backend/role/views.py#L25-L67)

### 角色操作API
`RoleActionView`处理角色的增删改操作。

| 端点 | HTTP方法 | 描述 | 请求体 |
|------|---------|------|-------|
| `/role/action` | POST | 添加角色 | {"name": "...", "code": "...", "remark": "..."} |
| `/role/action` | PUT | 修改角色 | {"id": 1, "name": "...", "code": "...", "remark": "..."} |
| `/role/action` | DELETE | 删除角色 | [1, 2, 3] (ID数组) |

**响应结构（添加）：**
```json
{
  "code": 200,
  "message": "角色添加成功",
  "id": 1
}
```

**响应结构（删除）：**
```json
{
  "code": 200,
  "message": "成功删除 2 个角色"
}
```

**删除限制：**
- 不能删除管理员角色（code='admin'）
- 删除角色时会级联删除相关的菜单权限和用户角色关联

```mermaid
flowchart TD
Start([开始]) --> ParseData["解析请求数据"]
ParseData --> CheckMethod{"请求方法?"}
CheckMethod --> |POST| CreateRole["创建角色"]
CheckMethod --> |PUT| UpdateRole["更新角色"]
CheckMethod --> |DELETE| DeleteRole["删除角色"]
CreateRole --> SaveRole["保存到数据库"]
SaveRole --> ReturnSuccess["返回成功"]
UpdateRole --> FindRole["查找角色"]
UpdateRole --> UpdateFields["更新字段"]
UpdateRole --> SaveRole
DeleteRole --> CheckProtected["检查是否为管理员角色"]
CheckProtected --> |是| ReturnError["返回400错误"]
CheckProtected --> |否| LoopStart["开始循环"]
LoopStart --> GetRole["获取角色"]
GetRole --> DeleteMenu["删除菜单权限关联"]
DeleteMenu --> DeleteUser["删除用户角色关联"]
DeleteUser --> DeleteSelf["删除角色"]
DeleteSelf --> LoopEnd{"还有更多?"}
LoopEnd --> |是| LoopStart
LoopEnd --> |否| ReturnSuccess
ReturnSuccess --> End([结束])
```

**Diagram sources**
- [role/views.py](file://backend/role/views.py#L75-L202)

**Section sources**
- [role/urls.py](file://backend/role/urls.py#L10)
- [role/views.py](file://backend/role/views.py#L75-L202)

### 角色详情API
`RoleDetailView`获取单个角色的详细信息。

| 端点 | HTTP方法 | 描述 |
|------|---------|------|
| `/role/detail/{role_id}` | GET | 获取角色详情 |

**响应结构：**
```json
{
  "code": 200,
  "role": {
    "id": 1,
    "name": "管理员",
    "code": "admin",
    "create_time": "2023-01-01",
    "update_time": "2023-01-01",
    "remark": "系统管理员"
  },
  "message": "获取成功"
}
```

**Section sources**
- [role/urls.py](file://backend/role/urls.py#L12)
- [role/views.py](file://backend/role/views.py#L205-L234)

### 角色权限管理API
提供角色菜单权限的查询和分配功能。

| 端点 | HTTP方法 | 描述 | 参数 |
|------|---------|------|------|
| `/role/menus` | GET | 获取角色已分配的菜单权限 | URL参数: id |
| `/role/grant` | POST | 分配角色菜单权限 | {"id": 1, "menuIds": [1,2,3]} |
| `/role/userGrant` | POST | 给用户分配角色 | {"userId": 1, "roleId": 2} |

**权限分配流程：**
1. 删除角色原有的所有菜单权限
2. 为角色添加新的菜单权限
3. 确保权限分配的原子性

```mermaid
sequenceDiagram
participant 前端 as 前端应用
participant RoleGrantView as RoleGrantView
participant SysRoleMenu as SysRoleMenu
前端->>RoleGrantView : POST /role/grant
RoleGrantView->>SysRoleMenu : 删除原有权限
SysRoleMenu-->>RoleGrantView : 删除完成
RoleGrantView->>SysRoleMenu : 添加新权限
loop 每个menuId
SysRoleMenu-->>RoleGrantView : 创建记录
end
RoleGrantView-->>前端 : 200 成功响应
```

**Diagram sources**
- [role/views.py](file://backend/role/views.py#L280-L326)

**Section sources**
- [role/urls.py](file://backend/role/urls.py#L14-L18)
- [role/views.py](file://backend/role/views.py#L237-L386)

## 菜单管理API
菜单管理模块提供菜单的增删改查和树形结构构建功能。

### 菜单树列表API
`TreeListView`根据是否有搜索条件返回不同的数据结构。

| 端点 | HTTP方法 | 描述 |
|------|---------|------|
| `/menu/treeList` | GET | 获取菜单树或搜索结果 |

**无搜索条件响应（树形结构）：**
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
      "path": "/sys",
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
          "component": "sys/user/index",
          "menu_type": "C",
          "perms": "sys:user:list",
          "create_time": "2023-01-01",
          "update_time": "2023-01-01",
          "remark": null
        }
      ]
    }
  ]
}
```

**有搜索条件响应（平铺列表）：**
```json
{
  "code": 200,
  "treeList": [
    {
      "id": 2,
      "name": "用户管理",
      "icon": "el-icon-user",
      "parent_id": 1,
      "order_num": 1,
      "path": "user",
      "component": "sys/user/index",
      "menu_type": "C",
      "perms": "sys:user:list",
      "create_time": "2023-01-01",
      "update_time": "2023-01-01",
      "remark": null
    }
  ]
}
```

**Section sources**
- [menu/urls.py](file://backend/menu/urls.py#L7)
- [menu/views.py](file://backend/menu/views.py#L42-L60)

### 菜单操作API
`MenuActionView`处理菜单的增删改查操作。

| 端点 | HTTP方法 | 描述 | 请求体 |
|------|---------|------|-------|
| `/menu/action` | POST | 添加菜单 | 菜单对象 |
| `/menu/action` | PUT | 修改菜单 | 菜单对象（含id） |
| `/menu/action` | DELETE | 删除菜单 | [1,2,3] (ID数组) |
| `/menu/action` | GET | 获取菜单详情 | URL参数: id |

**菜单对象结构：**
```json
{
  "id": 1,
  "name": "用户管理",
  "icon": "el-icon-user",
  "parent_id": 1,
  "order_num": 1,
  "path": "user",
  "component": "sys/user/index",
  "menu_type": "C",
  "perms": "sys:user:list",
  "remark": null,
  "create_time": "2023-01-01",
  "update_time": "2023-01-01"
}
```

**删除限制：**
- 不能删除有子菜单的菜单项
- 删除操作会级联删除相关的角色菜单权限

```mermaid
flowchart TD
Start([开始]) --> ParseMethod{"请求方法?"}
ParseMethod --> |POST| CreateMenu["创建菜单"]
ParseMethod --> |PUT| UpdateMenu["更新菜单"]
ParseMethod --> |DELETE| DeleteMenu["删除菜单"]
ParseMethod --> |GET| GetMenu["获取菜单详情"]
CreateMenu --> ValidateData["验证数据"]
CreateMenu --> SaveMenu["保存到数据库"]
CreateMenu --> ReturnSuccess["返回成功"]
UpdateMenu --> FindMenu["查找菜单"]
UpdateMenu --> UpdateFields["更新字段"]
UpdateMenu --> SaveMenu
DeleteMenu --> CheckChildren["检查是否有子菜单"]
CheckChildren --> |有| ReturnError["返回400错误"]
CheckChildren --> |无| DeleteRecord["删除记录"]
DeleteRecord --> ReturnSuccess
GetMenu --> FindMenu
GetMenu --> ReturnData["返回菜单数据"]
ReturnSuccess --> End([结束])
```

**Diagram sources**
- [menu/views.py](file://backend/menu/views.py#L74-L148)

**Section sources**
- [menu/urls.py](file://backend/menu/urls.py#L9)
- [menu/views.py](file://backend/menu/views.py#L74-L148)

### 菜单列表API
`MenuListView`获取所有菜单项，用于父菜单下拉选择。

| 端点 | HTTP方法 | 描述 |
|------|---------|------|
| `/menu/list` | GET | 获取所有菜单 |

**响应结构：**
```json
{
  "code": 200,
  "menuList": [
    {
      "id": 1,
      "name": "系统管理",
      "icon": "el-icon-setting",
      "parent_id": 0,
      "order_num": 1,
      "path": "/sys",
      "component": "Layout",
      "menu_type": "M",
      "perms": null,
      "create_time": "2023-01-01",
      "update_time": "2023-01-01",
      "remark": null
    }
  ]
}
```

**Section sources**
- [menu/urls.py](file://backend/menu/urls.py#L8)
- [menu/views.py](file://backend/menu/views.py#L64-L70)

## 情报管理API
情报管理模块使用DRF的ModelViewSet实现RESTful API。

| 端点 | HTTP方法 | 描述 |
|------|---------|------|
| `/intelligence/leaderboard/` | GET | 获取排行榜列表 |
| `/intelligence/leaderboard/` | POST | 创建排行榜记录 |
| `/intelligence/leaderboard/{id}/` | GET | 获取单个记录 |
| `/intelligence/leaderboard/{id}/` | PUT | 更新记录 |
| `/intelligence/leaderboard/{id}/` | DELETE | 删除记录 |
| `/intelligence/leaderboard/sync/` | POST | 同步数据 |

**同步数据API：**
```mermaid
sequenceDiagram
participant 前端 as 前端应用
participant AppLeaderboardViewSet as AppLeaderboardViewSet
participant Command as sync_trustmrr命令
前端->>AppLeaderboardViewSet : POST /intelligence/leaderboard/sync
AppLeaderboardViewSet->>Command : 调用sync_trustmrr命令
Command-->>AppLeaderboardViewSet : 执行结果
alt 执行成功
AppLeaderboardViewSet-->>前端 : 200 成功响应
else 执行失败
AppLeaderboardViewSet-->>前端 : 500 错误响应
end
```

**Diagram sources**
- [intelligence/views.py](file://backend/intelligence/views.py#L8-L18)

**Section sources**
- [intelligence/urls.py](file://backend/intelligence/urls.py#L8-L10)
- [intelligence/views.py](file://backend/intelligence/views.py#L8-L18)

## LLM聊天机器人API
LLM模块提供聊天、对话管理等功能。

### 聊天API
| 端点 | HTTP方法 | 描述 |
|------|---------|------|
| `/llm/chat/` | POST | 同步聊天 |
| `/llm/chat/stream/` | POST | 流式聊天 |

**请求体：**
```json
{
  "message": "你好",
  "conversation_id": 1,
  "system_prompt": "你是一个助手"
}
```

**同步响应：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "content": "你好！有什么可以帮助你的？",
    "conversation_id": 1
  }
}
```

**流式响应：**
使用Server-Sent Events (SSE)协议，逐字返回响应内容。

```mermaid
sequenceDiagram
participant 前端 as 前端应用
participant chat_stream as chat_stream
participant ChatService as ChatService
前端->>chat_stream : POST /llm/chat/stream
chat_stream->>ChatService : 初始化流式聊天
loop 逐字生成
ChatService-->>chat_stream : 发送chunk
chat_stream-->>前端 : 发送SSE事件
end
chat_stream-->>前端 : 发送完成信号
```

**Diagram sources**
- [llm/views.py](file://backend/llm/views.py#L89-L164)

**Section sources**
- [llm/urls.py](file://backend/llm/urls.py#L11-L12)
- [llm/views.py](file://backend/llm/views.py#L17-L164)

### 对话管理API
| 端点 | HTTP方法 | 描述 |
|------|---------|------|
| `/llm/conversations/` | GET | 获取对话列表 |
| `/llm/conversations/create/` | POST | 创建新对话 |
| `/llm/conversations/{id}/` | GET | 获取对话详情 |
| `/llm/conversations/{id}/delete/` | DELETE | 删除对话 |

**创建对话请求：**
```json
{
  "title": "新对话"
}
```

**获取对话详情响应：**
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
        "created_at": "2023-01-01T00:00:00Z"
      },
      {
        "id": 2,
        "role": "assistant",
        "content": "你好！有什么可以帮助你的？",
        "created_at": "2023-01-01T00:00:01Z"
      }
    ]
  }
}
```

**Section sources**
- [llm/urls.py](file://backend/llm/urls.py#L15-L19)
- [llm/views.py](file://backend/llm/views.py#L172-L274)

## 认证与安全
系统采用JWT进行身份认证，并实现了无感验证码安全机制。

### JWT认证
- 登录成功后返回JWT令牌
- 后续请求需在`Authorization`头中携带令牌
- 令牌包含用户身份信息和过期时间

### 无感验证码
```mermaid
sequenceDiagram
participant 前端 as 前端应用
participant BehaviorCaptchaView as BehaviorCaptchaView
participant LoginView as LoginView
前端->>BehaviorCaptchaView : POST /user/behavior-captcha
BehaviorCaptchaView->>BehaviorCaptchaView : 分析行为数据
alt 行为像真人
BehaviorCaptchaView-->>前端 : 返回token
前端->>LoginView : POST /user/login + token
LoginView->>LoginView : 验证token
LoginView-->>前端 : 登录成功
else 行为不像真人
BehaviorCaptchaView-->>前端 : 400 错误
end
```

**行为分析指标：**
- 鼠标移动次数 ≥ 2
- 键盘按键次数 ≥ 1
- 页面停留时间 ≥ 500ms

**Section sources**
- [user/views.py](file://backend/user/views.py#L25-L113)
- [user/views.py](file://backend/user/views.py#L261-L281)

## 前端调用指南
前端通过`request.js`封装的axios实例进行API调用。

### 请求封装
```javascript
// GET请求
get('/user/search', {
  pageNum: 1,
  pageSize: 10,
  query: 'admin'
})

// POST请求
post('/user/save', {
  id: -1,
  username: 'newuser',
  password: '123456'
})

// 文件上传
fileUpload('/user/uploadAvatar', formData)
```

### 认证头自动添加
请求拦截器自动从sessionStorage中获取token并添加到请求头：
```javascript
config.headers.AUTHORIZATION = window.sessionStorage.getItem('token');
```

### 基础URL配置
```javascript
let baseUrl = "http://localhost:8000/";
```

**Section sources**
- [request.js](file://frontend/src/util/request.js#L1-L134)

## 错误处理策略
系统采用统一的JSON响应格式进行错误处理。

### 常见HTTP状态码
| 状态码 | 含义 | 处理建议 |
|-------|------|---------|
| 200 | 成功 | 正常处理响应数据 |
| 400 | 请求错误 | 检查请求参数和格式 |
| 401 | 未授权 | 重新登录获取token |
| 404 | 资源不存在 | 检查URL路径 |
| 500 | 服务器错误 | 联系管理员 |

### 错误响应结构
```json
{
  "code": 400,
  "info": "请完成安全验证！",
  "errorInfo": "详细错误信息"
}
```

### 前端错误处理
```javascript
post('/user/save', userData)
  .then(response => {
    // 处理成功响应
  })
  .catch(error => {
    // 处理错误
    if (error.response.status === 401) {
      // 重定向到登录页
      window.location.href = '/login';
    }
  });
```

**Section sources**
- [user/views.py](file://backend/user/views.py#L282-L284)
- [role/views.py](file://backend/role/views.py#L68-L72)
- [menu/views.py](file://backend/menu/views.py#L106-L107)