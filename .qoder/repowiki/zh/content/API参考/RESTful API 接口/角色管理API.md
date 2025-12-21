# 角色管理API

<cite>
**本文引用的文件**
- [backend/role/urls.py](file://backend/role/urls.py)
- [backend/role/views.py](file://backend/role/views.py)
- [backend/role/models.py](file://backend/role/models.py)
- [backend/menu/models.py](file://backend/menu/models.py)
- [backend/user/middleware.py](file://backend/user/middleware.py)
- [backend/mysite/settings.py](file://backend/mysite/settings.py)
- [frontend/src/views/sys/role/index.vue](file://frontend/src/views/sys/role/index.vue)
- [frontend/src/views/sys/role/components/dialog.vue](file://frontend/src/views/sys/role/components/dialog.vue)
- [frontend/src/views/sys/role/components/menuDialog.vue](file://frontend/src/views/sys/role/components/menuDialog.vue)
- [frontend/src/util/request.js](file://frontend/src/util/request.js)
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
本文件面向“角色管理”API，覆盖 /api/role/ 路径下的接口，包括：
- 角色创建、查询、修改、删除
- 角色菜单权限查询与分配
- 分页查询、过滤条件（关键词、分页）
- 与前端 sys/role/index.vue 组件的数据交互模式
- RBAC 权限校验与 JWT 中间件集成

本API基于 Django + Django REST Framework 实现，采用视图类（View）处理请求，返回统一 JSON 结构；角色与菜单之间通过 SysRoleMenu 关联表实现多对多关系；前端通过 Element Plus 与 Axios 进行交互。

## 项目结构
角色管理相关后端模块位于 backend/role，菜单模块位于 backend/menu，用户模块包含 JWT 认证中间件。前端角色页面位于 frontend/src/views/sys/role。

```mermaid
graph TB
subgraph "后端"
R["role/urls.py<br/>定义 /api/role/* 路由"]
RV["role/views.py<br/>RoleSearchView / RoleActionView / RoleDetailView / RoleMenuView / RoleGrantView"]
RM["role/models.py<br/>SysRole / SysUserRole / SysRoleSerializer"]
MM["menu/models.py<br/>SysMenu / SysRoleMenu"]
UM["user/middleware.py<br/>JwtAuthenticationMiddleware"]
ST["mysite/settings.py<br/>REST_FRAMEWORK / MIDDLEWARE / CORS"]
end
subgraph "前端"
IDX["sys/role/index.vue<br/>列表/分页/搜索/删除"]
DIALOG["sys/role/components/dialog.vue<br/>新增/编辑角色"]
MENUDLG["sys/role/components/menuDialog.vue<br/>分配菜单权限"]
REQ["util/request.js<br/>Axios封装"]
end
R --> RV
RV --> RM
RV --> MM
ST --> UM
IDX --> REQ
DIALOG --> REQ
MENUDLG --> REQ
```

图表来源
- [backend/role/urls.py](file://backend/role/urls.py#L1-L18)
- [backend/role/views.py](file://backend/role/views.py#L1-L352)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L1-L190)
- [frontend/src/views/sys/role/index.vue](file://frontend/src/views/sys/role/index.vue#L1-L183)
- [frontend/src/views/sys/role/components/dialog.vue](file://frontend/src/views/sys/role/components/dialog.vue#L1-L141)
- [frontend/src/views/sys/role/components/menuDialog.vue](file://frontend/src/views/sys/role/components/menuDialog.vue#L1-L127)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)

章节来源
- [backend/role/urls.py](file://backend/role/urls.py#L1-L18)
- [backend/role/views.py](file://backend/role/views.py#L1-L352)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L1-L190)
- [frontend/src/views/sys/role/index.vue](file://frontend/src/views/sys/role/index.vue#L1-L183)
- [frontend/src/views/sys/role/components/dialog.vue](file://frontend/src/views/sys/role/components/dialog.vue#L1-L141)
- [frontend/src/views/sys/role/components/menuDialog.vue](file://frontend/src/views/sys/role/components/menuDialog.vue#L1-L127)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)

## 核心组件
- 路由层：backend/role/urls.py 定义 /api/role/search、/api/role/action、/api/role/detail/<int:role_id>、/api/role/menus、/api/role/grant 等端点。
- 视图层：RoleSearchView（分页+关键词搜索）、RoleActionView（增删改）、RoleDetailView（详情）、RoleMenuView（查询角色已分配菜单）、RoleGrantView（分配菜单权限）。
- 模型层：SysRole（角色）、SysUserRole（用户-角色关联）、SysMenu（菜单）、SysRoleMenu（角色-菜单关联）。
- 序列化器：SysRoleSerializer、SysUserRoleSerializer、SysMenuSerializer、SysRoleMenuSerializer。
- 前端：index.vue 负责列表展示、分页、搜索、删除；dialog.vue 负责新增/编辑；menuDialog.vue 负责菜单权限分配。

章节来源
- [backend/role/urls.py](file://backend/role/urls.py#L1-L18)
- [backend/role/views.py](file://backend/role/views.py#L1-L352)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [frontend/src/views/sys/role/index.vue](file://frontend/src/views/sys/role/index.vue#L1-L183)
- [frontend/src/views/sys/role/components/dialog.vue](file://frontend/src/views/sys/role/components/dialog.vue#L1-L141)
- [frontend/src/views/sys/role/components/menuDialog.vue](file://frontend/src/views/sys/role/components/menuDialog.vue#L1-L127)

## 架构总览
后端采用 Django 视图类处理请求，返回统一 JSON 结构（code、message、data）。前端通过 Axios 封装的 request.js 发起 GET/POST/DELETE 请求，携带 Authorization 头部（JWT Token）。

```mermaid
sequenceDiagram
participant FE as "前端(index.vue)"
participant AX as "request.js"
participant BE as "RoleSearchView"
participant DB as "数据库"
FE->>AX : "post('role/search', {query, pageNum, pageSize})"
AX->>BE : "POST /api/role/search"
BE->>DB : "分页查询 SysRole"
DB-->>BE : "角色列表 + 总数"
BE-->>AX : "{code, roleList, total}"
AX-->>FE : "渲染表格/分页"
```

图表来源
- [frontend/src/views/sys/role/index.vue](file://frontend/src/views/sys/role/index.vue#L136-L140)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L40-L76)
- [backend/role/views.py](file://backend/role/views.py#L31-L67)
- [backend/role/urls.py](file://backend/role/urls.py#L1-L18)

章节来源
- [backend/role/views.py](file://backend/role/views.py#L1-L352)
- [backend/role/urls.py](file://backend/role/urls.py#L1-L18)
- [frontend/src/views/sys/role/index.vue](file://frontend/src/views/sys/role/index.vue#L1-L183)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)

## 详细组件分析

### 角色管理API定义
- 基础路径：/api/role
- 路由映射与端点：
  - GET /api/role/search —— 分页+关键词搜索
  - POST /api/role/action —— 新增角色
  - PUT /api/role/action —— 更新角色
  - DELETE /api/role/action —— 批量删除角色
  - GET /api/role/detail/<int:role_id> —— 获取角色详情
  - GET /api/role/menus —— 查询角色已分配菜单权限（参数 id）
  - POST /api/role/grant —— 分配角色菜单权限（请求体含 id、menuIds）

章节来源
- [backend/role/urls.py](file://backend/role/urls.py#L1-L18)
- [backend/role/views.py](file://backend/role/views.py#L1-L352)

### 角色创建（新增）
- 方法与路径：POST /api/role/action
- 请求体字段：
  - name：角色名称（必填）
  - code：权限字符（必填）
  - remark：备注（可选）
- 成功响应：code=200，message=“角色添加成功”，返回 id
- 异常响应：400/500，message 包含错误信息

章节来源
- [backend/role/views.py](file://backend/role/views.py#L81-L107)

### 角色查询（分页+关键词）
- 方法与路径：POST /api/role/search
- 请求体字段：
  - query：关键词（可选）
  - pageNum：页码（默认1）
  - pageSize：每页条数（默认10）
- 成功响应：code=200，返回 roleList（SysRole序列化结果数组）、total（总数）、message
- 异常响应：500，message 包含错误信息

章节来源
- [backend/role/views.py](file://backend/role/views.py#L31-L67)

### 角色详情
- 方法与路径：GET /api/role/detail/<int:role_id>
- 成功响应：code=200，返回 role（SysRole序列化结果）、message
- 异常响应：404（角色不存在），500（其他错误）

章节来源
- [backend/role/views.py](file://backend/role/views.py#L205-L235)

### 角色修改（更新）
- 方法与路径：PUT /api/role/action
- 请求体字段：
  - id：角色ID（必填）
  - name/code/remark：可选更新项
- 成功响应：code=200，message=“角色更新成功”
- 异常响应：404/500

章节来源
- [backend/role/views.py](file://backend/role/views.py#L109-L141)

### 角色删除（批量）
- 方法与路径：DELETE /api/role/action
- 请求体：数组 ids（角色ID列表）
- 业务规则：
  - 不允许删除 code=admin 的角色
  - 删除前清理 SysRoleMenu 与 SysUserRole 关联
- 成功响应：code=200，message=“成功删除 X 个角色”
- 异常响应：400/404/500

章节来源
- [backend/role/views.py](file://backend/role/views.py#L143-L202)

### 角色菜单权限查询
- 方法与路径：GET /api/role/menus?id={role_id}
- 成功响应：code=200，返回 menuIdList（角色已分配菜单ID数组）、message
- 异常响应：400/404/500

章节来源
- [backend/role/views.py](file://backend/role/views.py#L237-L277)

### 角色菜单权限分配
- 方法与路径：POST /api/role/grant
- 请求体字段：
  - id：角色ID（必填）
  - menuIds：菜单ID数组（必填）
- 业务规则：先删除旧关联，再插入新关联
- 成功响应：code=200，message=“权限分配成功”
- 异常响应：400/404/500

章节来源
- [backend/role/views.py](file://backend/role/views.py#L280-L327)

### 数据模型与关系
```mermaid
erDiagram
SYS_ROLE {
int id PK
varchar name
varchar code
date create_time
date update_time
varchar remark
}
SYS_MENU {
int id PK
varchar name
int parent_id
int order_num
varchar path
varchar component
char menu_type
varchar perms
date create_time
date update_time
varchar remark
}
SYS_USER_ROLE {
int id PK
int role_id FK
int user_id FK
}
SYS_ROLE_MENU {
int id PK
int role_id FK
int menu_id FK
}
SYS_ROLE ||--o{ SYS_USER_ROLE : "拥有"
SYS_MENU ||--o{ SYS_ROLE_MENU : "被授予"
SYS_ROLE ||--o{ SYS_ROLE_MENU : "授予"
```

图表来源
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)

章节来源
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)

### 前端交互模式
- 列表与分页：index.vue 通过 request.js.post("role/search", {query, pageNum, pageSize}) 获取 roleList 与 total，渲染表格与分页控件。
- 新增/编辑：dialog.vue 通过 request.js.get("role/action?id=...") 获取角色详情，提交 request.js.post("role/save", form) 完成保存（注意：后端未实现名为 role/save 的路由，应改为 POST /api/role/action 或 PUT /api/role/action，具体以后端为准）。
- 批量删除：index.vue 通过 request.js.del("role/action", ids) 发起批量删除。
- 分配菜单权限：menuDialog.vue 先获取菜单树 request.js.get("menu/treeList")，再获取已分配菜单 request.js.get("role/menus?id=...")，最后通过 request.js.post("role/grant", {id, menuIds}) 提交。

章节来源
- [frontend/src/views/sys/role/index.vue](file://frontend/src/views/sys/role/index.vue#L112-L140)
- [frontend/src/views/sys/role/components/dialog.vue](file://frontend/src/views/sys/role/components/dialog.vue#L86-L120)
- [frontend/src/views/sys/role/components/menuDialog.vue](file://frontend/src/views/sys/role/components/menuDialog.vue#L74-L110)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L40-L100)

### 权限校验与RBAC
- JWT 认证中间件：JwtAuthenticationMiddleware 对非白名单路径（如 /user/login、/user/captcha）进行 JWT 校验，缺失或无效 token 将返回提示。
- 白名单：/user/login、/user/captcha。
- 角色与菜单权限：SysRole.code 作为权限字符，SysRoleMenu 作为角色-菜单多对多关联，前端通过 /api/role/menus 与 /api/role/grant 控制菜单授权。

章节来源
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L56-L90)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L54-L61)

## 依赖分析
- 后端依赖：
  - Django + Django REST Framework
  - MySQL（settings 中配置）
  - CORS 与 JWT 认证
- 前端依赖：
  - Element Plus（UI）
  - Axios（网络请求）
- 关键耦合点：
  - RoleSearchView 依赖 SysRole 与 SysRoleSerializer
  - RoleGrantView 依赖 SysRoleMenu
  - 前端通过 request.js 统一发起请求

```mermaid
graph LR
FE["前端组件"] --> REQ["request.js"]
REQ --> URLS["role/urls.py"]
URLS --> VIEWS["role/views.py"]
VIEWS --> MODELS["role/models.py / menu/models.py"]
MODELS --> DB["MySQL"]
```

图表来源
- [backend/role/urls.py](file://backend/role/urls.py#L1-L18)
- [backend/role/views.py](file://backend/role/views.py#L1-L352)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)

章节来源
- [backend/role/urls.py](file://backend/role/urls.py#L1-L18)
- [backend/role/views.py](file://backend/role/views.py#L1-L352)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)

## 性能考虑
- 分页查询：后端使用 Paginator，建议前端合理设置 pageSize，避免过大页导致数据库压力。
- 批量删除：逐个删除并清理关联，建议在高并发场景下考虑事务与锁策略。
- 序列化：ModelSerializer 自动生成字段，注意避免 N+1 查询（如嵌套序列化时）。
- CORS 与 JWT：生产环境建议限制 CORS 源与暴露头部，减少不必要的跨域开销。

## 故障排查指南
- 400 参数错误：检查请求体格式（如 DELETE /api/role/action 的 body 是否为数组）。
- 404 角色不存在：确认 role_id 是否正确，或角色是否已被删除。
- 500 服务器错误：查看后端日志，定位异常堆栈。
- JWT 未通过：确认 Authorization 头部是否携带有效 token，且不在白名单路径。

章节来源
- [backend/role/views.py](file://backend/role/views.py#L143-L202)
- [backend/role/views.py](file://backend/role/views.py#L237-L277)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)

## 结论
本角色管理API提供了完整的基础 CRUD 与菜单权限控制能力，配合前端组件实现了良好的用户体验。建议后续补充：
- 补充 /api/role/save 路由或规范前端调用（当前 dialog.vue 提交至 role/save，但后端未实现）。
- 增加角色状态字段与过滤条件（如 status、roleKey）。
- 在高并发场景优化批量删除与权限分配流程。

## 附录

### API一览表
- GET /api/role/search
  - 请求体：{ query, pageNum, pageSize }
  - 响应：{ code, roleList[], total, message }
- POST /api/role/action
  - 请求体：{ name, code, remark }
  - 响应：{ code, message, id }
- PUT /api/role/action
  - 请求体：{ id, name?, code?, remark? }
  - 响应：{ code, message }
- DELETE /api/role/action
  - 请求体：[id1, id2, ...]
  - 响应：{ code, message }
- GET /api/role/detail/<int:role_id>
  - 响应：{ code, role, message }
- GET /api/role/menus?id=<int>
  - 响应：{ code, menuIdList[], message }
- POST /api/role/grant
  - 请求体：{ id, menuIds[] }
  - 响应：{ code, message }

章节来源
- [backend/role/urls.py](file://backend/role/urls.py#L1-L18)
- [backend/role/views.py](file://backend/role/views.py#L1-L352)

### 实际调用示例（路径参考）
- 创建新角色并分配菜单权限
  - 步骤1：POST /api/role/action（请求体含 name、code、remark）
  - 步骤2：POST /api/role/grant（请求体含 id、menuIds[]）
  - 参考前端：menuDialog.vue 提交 grant 请求
- 批量更新角色状态
  - 当前后端未提供状态字段与过滤条件，需扩展模型与视图后再实现

章节来源
- [frontend/src/views/sys/role/components/menuDialog.vue](file://frontend/src/views/sys/role/components/menuDialog.vue#L105-L120)
- [backend/role/views.py](file://backend/role/views.py#L280-L327)