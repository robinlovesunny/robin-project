# RBAC权限模型

<cite>
**本文引用的文件**
- [backend/user/models.py](file://backend/user/models.py)
- [backend/role/models.py](file://backend/role/models.py)
- [backend/menu/models.py](file://backend/menu/models.py)
- [backend/user/views.py](file://backend/user/views.py)
- [backend/role/views.py](file://backend/role/views.py)
- [backend/menu/views.py](file://backend/menu/views.py)
- [backend/user/middleware.py](file://backend/user/middleware.py)
- [backend/mysite/settings.py](file://backend/mysite/settings.py)
- [frontend/src/router/index.js](file://frontend/src/router/index.js)
- [frontend/src/views/sys/role/components/menuDialog.vue](file://frontend/src/views/sys/role/components/menuDialog.vue)
- [frontend/src/views/login.vue](file://frontend/src/views/login.vue)
- [docs/architecture/archi1107.uml](file://docs/architecture/archi1107.uml)
</cite>

## 目录
1. [引言](#引言)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 引言
本文件系统性阐述基于角色的访问控制（RBAC）权限模型在本项目中的实现与使用。围绕RBAC三要素“用户（User）、角色（Role）、权限（Permission）”的关系设计，重点说明：
- 用户-角色多对多关系：用户可拥有多个角色，角色也可被多个用户拥有。
- 角色-菜单多对多关系：通过“角色-菜单”关联表实现动态权限控制。
- 权限继承与合并策略：基于角色集合计算可访问菜单集合，实现权限合并。
- 权限验证流程：接口权限检查、页面权限控制、按钮级权限控制。
- 最佳实践与性能优化建议。
- 提供模型关系图与使用示例路径，帮助快速落地。

## 项目结构
本项目采用前后端分离架构，后端以Django为核心，REST接口提供RBAC相关能力；前端使用Vue 3 + Element Plus构建管理界面，路由与权限联动。

```mermaid
graph TB
subgraph "前端"
FE_Router["前端路由<br/>frontend/src/router/index.js"]
FE_Login["登录页<br/>frontend/src/views/login.vue"]
FE_MenuDialog["角色菜单分配弹窗<br/>frontend/src/views/sys/role/components/menuDialog.vue"]
end
subgraph "后端"
Settings["Django设置<br/>backend/mysite/settings.py"]
MW["JWT认证中间件<br/>backend/user/middleware.py"]
V_User["用户视图登录/菜单构建<br/>backend/user/views.py"]
V_Role["角色视图授权/查询<br/>backend/role/views.py"]
V_Menu["菜单视图树形/增删改<br/>backend/menu/views.py"]
M_User["用户模型<br/>backend/user/models.py"]
M_Role["角色模型<br/>backend/role/models.py"]
M_Menu["菜单模型<br/>backend/menu/models.py"]
end
FE_Router --> FE_Login
FE_Router --> FE_MenuDialog
Settings --> MW
MW --> V_User
MW --> V_Role
MW --> V_Menu
V_User --> M_User
V_User --> M_Role
V_User --> M_Menu
V_Role --> M_Role
V_Role --> M_Menu
V_Menu --> M_Menu
```

图表来源
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L30-L69)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/user/views.py](file://backend/user/views.py#L200-L323)
- [backend/role/views.py](file://backend/role/views.py#L237-L353)
- [backend/menu/views.py](file://backend/menu/views.py#L25-L61)
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [frontend/src/router/index.js](file://frontend/src/router/index.js#L1-L77)
- [frontend/src/views/sys/role/components/menuDialog.vue](file://frontend/src/views/sys/role/components/menuDialog.vue#L1-L69)
- [frontend/src/views/login.vue](file://frontend/src/views/login.vue#L41-L83)

章节来源
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L30-L69)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/user/views.py](file://backend/user/views.py#L200-L323)
- [backend/role/views.py](file://backend/role/views.py#L237-L353)
- [backend/menu/views.py](file://backend/menu/views.py#L25-L61)
- [frontend/src/router/index.js](file://frontend/src/router/index.js#L1-L77)

## 核心组件
- 用户模型（SysUser）：承载用户基本信息与部门关联，序列化器提供部门名称与岗位列表。
- 角色模型（SysRole）：角色实体，包含角色名称与权限字符串（code），用于标识角色权限集合。
- 菜单模型（SysMenu）：菜单树形结构，包含菜单类型（目录/菜单/按钮）与权限标识（perms），支持父子关系与排序。
- 用户-角色关联（SysUserRole）：用户与角色的多对多中间表，支持用户拥有多个角色。
- 角色-菜单关联（SysRoleMenu）：角色与菜单的多对多中间表，支持角色拥有多个菜单权限。
- 登录视图（LoginView）：登录时根据用户角色集合计算其可访问菜单集合，构建菜单树并返回JWT。
- JWT认证中间件（JwtAuthenticationMiddleware）：统一拦截非白名单请求，验证JWT有效性。
- 角色授权视图（RoleGrantView/GrantMenu）：分配角色菜单权限，先清空再重建。
- 菜单树构建工具（buildTreeMenu）：将扁平菜单列表构造成树形结构。

章节来源
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/user/views.py](file://backend/user/views.py#L200-L323)
- [backend/role/views.py](file://backend/role/views.py#L237-L353)
- [backend/menu/views.py](file://backend/menu/views.py#L25-L61)

## 架构总览
RBAC权限流程序列图（登录时构建菜单树与权限）：

```mermaid
sequenceDiagram
participant FE as "前端"
participant API as "后端接口"
participant MW as "JWT认证中间件"
participant VU as "用户视图(LoginView)"
participant DB as "数据库"
FE->>API : "POST /user/login"
API->>MW : "拦截请求并验证JWT"
MW-->>API : "通过/拒绝"
API->>VU : "调用登录处理"
VU->>DB : "查询用户角色"
DB-->>VU : "角色列表"
VU->>DB : "查询角色对应的菜单"
DB-->>VU : "菜单集合"
VU->>VU : "去重+排序+构建树"
VU-->>FE : "返回token+用户+菜单树"
```

图表来源
- [backend/user/views.py](file://backend/user/views.py#L200-L323)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)

章节来源
- [backend/user/views.py](file://backend/user/views.py#L200-L323)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)

## 详细组件分析

### 模型关系与数据结构
RBAC三要素与关联表的数据模型关系图：

```mermaid
erDiagram
SYS_USER {
int id PK
varchar username UK
varchar password
varchar email
varchar avatar
varchar phonenumber
char status
datetime create_time
datetime update_time
varchar remark
int dept_id FK
}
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
varchar icon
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
int user_id FK
int role_id FK
}
SYS_ROLE_MENU {
int id PK
int role_id FK
int menu_id FK
}
SYS_USER ||--o{ SYS_USER_ROLE : "拥有"
SYS_ROLE ||--o{ SYS_ROLE_MENU : "拥有"
SYS_MENU ||--o{ SYS_ROLE_MENU : "被授予"
```

图表来源
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)

章节来源
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)

### 用户-角色多对多关系
- 用户与角色通过中间表（SysUserRole）建立多对多关系，支持用户拥有多个角色，角色也可分配给多个用户。
- 登录时通过“用户→角色→菜单”的链路聚合菜单集合，实现权限合并。
- 用户信息序列化器提供岗位列表，便于前端展示用户角色与岗位信息。

章节来源
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/user/views.py](file://backend/user/views.py#L294-L323)

### 角色-菜单多对多关系与动态权限控制
- 角色与菜单通过中间表（SysRoleMenu）建立多对多关系，实现角色对菜单的动态授权。
- 登录视图在返回菜单树前，先查询用户角色对应的所有菜单，去重、排序并构建树形结构，从而实现动态权限控制。
- 角色授权视图提供“清空旧权限→新增新权限”的原子化授权流程，保证权限变更一致性。

章节来源
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/user/views.py](file://backend/user/views.py#L294-L323)
- [backend/role/views.py](file://backend/role/views.py#L280-L353)

### 权限继承与权限合并策略
- 权限继承：通过“用户→角色→菜单”的链式查询，将多个角色的菜单集合合并，形成最终可访问菜单集合。
- 权限合并：登录时使用集合去重，避免重复菜单项；随后按显示顺序排序并构建树形结构，确保最终菜单树稳定有序。
- 菜单类型区分：菜单类型（目录/菜单/按钮）在前端渲染时决定页面导航与按钮级权限控制。

章节来源
- [backend/user/views.py](file://backend/user/views.py#L294-L323)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)

### 权限验证流程

#### 接口权限检查
- JWT认证中间件对非白名单路径进行拦截，校验Authorization头中的JWT有效性，过期或无效则直接拒绝请求。
- 白名单包括登录、验证码与媒体资源路径，避免对静态资源与鉴权接口产生不必要的开销。

```mermaid
flowchart TD
Start(["请求进入"]) --> CheckPath["检查是否在白名单或以/media开头"]
CheckPath --> |是| Allow["放行"]
CheckPath --> |否| GetToken["读取Authorization头"]
GetToken --> Verify["JWT解码与验证"]
Verify --> |成功| Allow
Verify --> |过期| Deny["返回过期提示"]
Verify --> |无效| Deny
Allow --> End(["结束"])
Deny --> End
```

图表来源
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L30-L69)

章节来源
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L30-L69)

#### 页面权限控制
- 前端路由定义了可访问的页面路径，结合后端返回的菜单树，实现页面级权限控制。
- 登录页与角色菜单分配弹窗展示了前端如何与后端交互，完成安全验证与权限分配。

章节来源
- [frontend/src/router/index.js](file://frontend/src/router/index.js#L1-L77)
- [frontend/src/views/login.vue](file://frontend/src/views/login.vue#L41-L83)
- [frontend/src/views/sys/role/components/menuDialog.vue](file://frontend/src/views/sys/role/components/menuDialog.vue#L1-L69)

#### 按钮级权限控制
- 菜单模型包含菜单类型字段，按钮级权限可通过菜单类型为“按钮”的菜单项进行标识与控制。
- 前端在渲染按钮时依据菜单树中的按钮节点进行显隐控制，实现细粒度权限。

章节来源
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)

### 使用示例与最佳实践

- 示例一：登录并获取菜单树
  - 路径参考：[登录接口](file://backend/user/views.py#L200-L323)
  - 步骤要点：校验行为验证码→查询用户角色→查询角色菜单→去重排序→构建树→返回JWT与菜单树

- 示例二：角色授权（分配菜单权限）
  - 路径参考：[角色授权视图](file://backend/role/views.py#L280-L353)
  - 步骤要点：先删除旧授权→再批量写入新授权，保证幂等性

- 示例三：前端路由与权限联动
  - 路径参考：[前端路由](file://frontend/src/router/index.js#L1-L77)
  - 步骤要点：定义页面路由→结合后端菜单树控制页面可见性

- 最佳实践
  - 使用中间表实现多对多关系，避免在实体上冗余权限字段。
  - 授权采用“清空旧授权→新增新授权”的原子化策略，减少并发冲突。
  - 登录时对菜单集合进行去重与排序，确保菜单树稳定一致。
  - 对静态资源与鉴权接口设置白名单，降低中间件开销。
  - 前端按钮级权限通过菜单类型字段进行控制，保持前后端一致的权限语义。

章节来源
- [backend/user/views.py](file://backend/user/views.py#L200-L323)
- [backend/role/views.py](file://backend/role/views.py#L280-L353)
- [frontend/src/router/index.js](file://frontend/src/router/index.js#L1-L77)

## 依赖分析
- 模块耦合
  - 用户视图依赖角色与菜单模型，用于构建菜单树与返回权限。
  - 角色视图依赖角色-菜单关联表，用于授权与查询。
  - 菜单视图提供菜单树与增删改能力，支撑前端权限配置。
  - 中间件依赖JWT配置，统一拦截请求并验证令牌。
- 外部依赖
  - REST Framework与JWT用于接口与认证。
  - 前端Element Plus与Vue Router用于界面与路由控制。

```mermaid
graph LR
VU["用户视图(LoginView)"] --> MR["角色模型(SysRole)"]
VU --> MM["菜单模型(SysMenu)"]
VR["角色视图(RoleGrantView)"] --> SRM["角色-菜单关联(SysRoleMenu)"]
VM["菜单视图(TreeListView)"] --> MM
MW["JWT中间件"] --> VU
MW --> VR
MW --> VM
```

图表来源
- [backend/user/views.py](file://backend/user/views.py#L200-L323)
- [backend/role/views.py](file://backend/role/views.py#L280-L353)
- [backend/menu/views.py](file://backend/menu/views.py#L25-L61)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)

章节来源
- [backend/user/views.py](file://backend/user/views.py#L200-L323)
- [backend/role/views.py](file://backend/role/views.py#L280-L353)
- [backend/menu/views.py](file://backend/menu/views.py#L25-L61)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)

## 性能考虑
- 数据库查询优化
  - 登录时对用户角色与菜单查询采用原生SQL聚合，减少ORM开销；后续可考虑使用select_related/only与缓存策略进一步优化。
  - 菜单树构建在内存中完成，建议对菜单数量较大的场景增加索引与分页。
- 中间件开销
  - 白名单与媒体资源路径放行，避免对静态资源与鉴权接口的JWT解码开销。
- 前端渲染
  - 菜单树构建完成后一次性下发至前端，减少多次请求；按钮级权限控制基于菜单类型字段，避免额外网络请求。

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
- JWT过期或无效
  - 现象：中间件返回过期或验证失败提示。
  - 排查：确认Authorization头格式与签名是否正确；检查服务端JWT配置。
  - 参考：[JWT中间件](file://backend/user/middleware.py#L1-L40)

- 登录失败或菜单为空
  - 现象：登录成功但菜单树为空。
  - 排查：确认用户是否已分配角色；确认角色是否已授权菜单；检查菜单排序与父子关系。
  - 参考：[登录视图](file://backend/user/views.py#L294-L323)

- 角色授权未生效
  - 现象：授权后仍无权限。
  - 排查：确认授权流程是否执行“清空旧授权→新增新授权”；检查角色与菜单ID是否正确。
  - 参考：[角色授权视图](file://backend/role/views.py#L280-L353)

- 前端按钮不可见
  - 现象：按钮在界面中不显示。
  - 排查：确认菜单类型是否为按钮；确认后端返回的菜单树是否包含该按钮节点。
  - 参考：[菜单模型](file://backend/menu/models.py#L1-L67)

章节来源
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/user/views.py](file://backend/user/views.py#L294-L323)
- [backend/role/views.py](file://backend/role/views.py#L280-L353)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)

## 结论
本项目以清晰的RBAC三要素模型为基础，通过用户-角色-菜单的多对多关联与中间表实现灵活的权限控制。登录时的权限合并与菜单树构建，配合JWT中间件与前端路由，形成了从前端到后端的完整权限闭环。建议在生产环境中进一步引入缓存、索引与更细粒度的权限校验策略，持续优化性能与安全性。

[本节为总结性内容，不直接分析具体文件]

## 附录
- 架构图参考：[RBAC架构UML](file://docs/architecture/archi1107.uml#L56-L128)

章节来源
- [docs/architecture/archi1107.uml](file://docs/architecture/archi1107.uml#L56-L128)