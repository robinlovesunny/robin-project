# 用户角色关联表 (sys_user_role)

<cite>
**本文引用的文件**
- [backend/role/models.py](file://backend/role/models.py)
- [backend/role/migrations/0001_initial.py](file://backend/role/migrations/0001_initial.py)
- [backend/user/views.py](file://backend/user/views.py)
- [backend/role/views.py](file://backend/role/views.py)
- [README.md](file://README.md)
- [docs/architecture/user_management_inheritance.uml](file://docs/architecture/user_management_inheritance.uml)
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

## 引言
本文件围绕用户与角色之间的多对多关联表 sys_user_role 展开，系统性阐述其设计目的、技术实现与在 RBAC 权限模型中的关键作用。重点解释字段 id、user、role 的语义，以及 on_delete=models.PROTECT 的约束策略如何保护关键数据不被意外删除；同时说明该中间表在权限分配流程中的作用：用户登录时通过该表查询其所属角色，再据此获取菜单与接口权限；并结合管理员为用户分配角色的业务场景，给出该表在增删改操作上的逻辑与注意事项。

## 项目结构
- 后端采用 Django 5.2 + Django REST Framework，采用前后端分离架构，数据库为 MySQL 8.0。
- 权限模型采用 RBAC（基于角色的访问控制），核心表包括 sys_user、sys_role、sys_user_role、sys_role_menu。
- 用户、角色、菜单等模型与视图分别位于 user、role、menu 应用下，权限分配与登录流程在对应视图中实现。

```mermaid
graph TB
subgraph "后端应用"
U["user 应用<br/>用户相关模型与视图"]
R["role 应用<br/>角色与关联模型、视图"]
M["menu 应用<br/>菜单与权限模型、视图"]
end
subgraph "数据库"
T1["sys_user"]
T2["sys_role"]
T3["sys_user_role"]
T4["sys_role_menu"]
end
U --> T1
R --> T2
R --> T3
M --> T4
T3 --- T1
T3 --- T2
T4 --- T2
```

图表来源
- [README.md](file://README.md#L38-L46)
- [backend/role/models.py](file://backend/role/models.py#L12-L45)

章节来源
- [README.md](file://README.md#L38-L46)

## 核心组件
- SysUserRole 模型：定义用户与角色的多对多中间表，包含自增主键 id，以及指向 SysUser 和 SysRole 的外键字段 user 与 role。
- on_delete 策略：两个外键均设置为 PROTECT，即当尝试删除被引用的角色或用户时，若存在关联记录，则阻止删除并抛出异常，从而保护关键数据不被意外删除。
- 数据库表：sys_user_role，对应 Django 模型 SysUserRole。

章节来源
- [backend/role/models.py](file://backend/role/models.py#L31-L45)
- [backend/role/migrations/0001_initial.py](file://backend/role/migrations/0001_initial.py#L30-L41)

## 架构总览
RBAC 权限模型通过四张核心表实现：
- sys_user：用户基本信息
- sys_role：角色定义
- sys_user_role：用户与角色的多对多关联
- sys_role_menu：角色与菜单的多对多关联

登录与权限获取流程：
- 用户登录成功后，系统通过 sys_user_role 查询该用户所拥有的角色集合；
- 再通过 sys_role_menu 获取这些角色对应的菜单权限；
- 最终生成动态菜单树与接口权限集合，供前端渲染与鉴权使用。

```mermaid
sequenceDiagram
participant C as "客户端"
participant V as "登录视图"
participant DB as "数据库"
participant S as "序列化器"
C->>V : "提交用户名/密码"
V->>DB : "校验用户凭据"
DB-->>V : "返回用户对象"
V->>DB : "查询 sys_user_role 获取用户角色ID集合"
DB-->>V : "返回角色ID列表"
V->>DB : "查询 sys_role_menu 获取菜单ID集合"
DB-->>V : "返回菜单ID列表"
V->>DB : "查询 sys_menu 构建菜单树"
DB-->>V : "返回菜单树"
V->>S : "序列化用户与菜单"
S-->>V : "序列化结果"
V-->>C : "返回 token、用户信息、菜单列表"
```

图表来源
- [backend/user/views.py](file://backend/user/views.py#L296-L324)

章节来源
- [backend/user/views.py](file://backend/user/views.py#L296-L324)

## 详细组件分析

### SysUserRole 模型设计与字段语义
- 字段 id：自增主键，唯一标识每一条用户-角色关联记录。
- 字段 user：外键指向 SysUser，表示该记录将某用户与某角色关联起来。
- 字段 role：外键指向 SysRole，表示该记录将某用户与某角色关联起来。
- on_delete 策略：两个外键均设置为 PROTECT，避免在存在关联的情况下直接删除用户或角色，从而保护关键数据完整性。

```mermaid
classDiagram
class SysUser {
+id
+username
+password
+avatar
+email
+phonenumber
+login_date
+status
+create_time
+update_time
+remark
}
class SysRole {
+id
+name
+code
+create_time
+update_time
+remark
}
class SysUserRole {
+id
+role
+user
}
SysUserRole --> SysUser : "外键 user"
SysUserRole --> SysRole : "外键 role"
```

图表来源
- [backend/role/models.py](file://backend/role/models.py#L12-L45)
- [docs/architecture/user_management_inheritance.uml](file://docs/architecture/user_management_inheritance.uml#L52-L62)

章节来源
- [backend/role/models.py](file://backend/role/models.py#L31-L45)

### on_delete=models.PROTECT 的约束策略
- 当尝试删除一个仍被 sys_user_role 关联的角色时，数据库会拒绝删除并抛出异常，防止角色被误删导致权限数据丢失。
- 当尝试删除一个仍被 sys_user_role 关联的用户时，同样会被拒绝，确保用户权限数据的完整性。
- 在实际业务中，删除角色或用户前，需先清理 sys_user_role 中的关联记录，再执行删除操作，否则会触发 PROTECT 约束。

章节来源
- [backend/role/migrations/0001_initial.py](file://backend/role/migrations/0001_initial.py#L30-L41)
- [backend/role/views.py](file://backend/role/views.py#L143-L200)
- [backend/user/views.py](file://backend/user/views.py#L770-L784)
- [backend/user/views.py](file://backend/user/views.py#L915-L928)

### 登录流程中的权限获取
- 登录成功后，系统通过原生 SQL 查询 sys_user_role，获取当前用户的角色集合；
- 再通过 sys_role_menu 获取这些角色对应的菜单权限；
- 最终生成菜单树并返回给前端，完成动态权限展示。

```mermaid
flowchart TD
Start(["登录成功"]) --> QueryUR["查询 sys_user_role 获取用户角色ID集合"]
QueryUR --> HasRoles{"是否有角色？"}
HasRoles --> |否| NoPerm["返回空菜单/无权限"]
HasRoles --> |是| QueryRM["查询 sys_role_menu 获取菜单ID集合"]
QueryRM --> BuildMenu["查询 sys_menu 构建菜单树"]
BuildMenu --> Serialize["序列化用户与菜单"]
Serialize --> End(["返回 token、用户信息、菜单列表"])
NoPerm --> End
```

图表来源
- [backend/user/views.py](file://backend/user/views.py#L296-L324)

章节来源
- [backend/user/views.py](file://backend/user/views.py#L296-L324)

### 管理员为用户分配角色的增删改逻辑
- 新增分配：管理员选择用户与角色后，向 sys_user_role 插入一条新记录，建立用户与角色的关联。
- 删除分配：管理员取消用户的角色时，删除 sys_user_role 中对应的记录，解除用户与角色的关联。
- 批量删除：在删除用户或角色时，需先清理 sys_user_role 中的关联记录，再执行删除操作，避免 PROTECT 约束导致删除失败。

```mermaid
sequenceDiagram
participant Admin as "管理员"
participant RoleView as "角色视图"
participant UserView as "用户视图"
participant DB as "数据库"
Admin->>RoleView : "删除角色批量"
RoleView->>DB : "删除 sys_role_menu 中该角色的菜单关联"
RoleView->>DB : "删除 sys_user_role 中该角色的用户关联"
RoleView->>DB : "删除 sys_role 该角色记录"
Admin->>UserView : "删除用户批量"
UserView->>DB : "删除 sys_user_role 中该用户的关联记录"
UserView->>DB : "删除 sys_user 该用户记录"
```

图表来源
- [backend/role/views.py](file://backend/role/views.py#L143-L200)
- [backend/role/views.py](file://backend/role/views.py#L170-L185)
- [backend/user/views.py](file://backend/user/views.py#L770-L784)
- [backend/user/views.py](file://backend/user/views.py#L915-L928)

章节来源
- [backend/role/views.py](file://backend/role/views.py#L143-L200)
- [backend/role/views.py](file://backend/role/views.py#L170-L185)
- [backend/user/views.py](file://backend/user/views.py#L770-L784)
- [backend/user/views.py](file://backend/user/views.py#L915-L928)

## 依赖分析
- SysUserRole 依赖 SysUser 与 SysRole，形成用户-角色的多对多关系。
- 登录视图依赖 sys_user_role 与 sys_role_menu 获取用户权限。
- 角色与用户视图在删除角色或用户前，依赖 sys_user_role 清理关联，避免 PROTECT 约束导致删除失败。

```mermaid
graph LR
SysUserRole["SysUserRole 模型"] --> SysUser["SysUser 模型"]
SysUserRole --> SysRole["SysRole 模型"]
LoginView["登录视图"] --> SysUserRole
LoginView --> SysRoleMenu["SysRoleMenu 模型"]
RoleActionView["角色操作视图"] --> SysUserRole
UserDeleteView["用户删除视图"] --> SysUserRole
```

图表来源
- [backend/role/models.py](file://backend/role/models.py#L31-L45)
- [backend/user/views.py](file://backend/user/views.py#L296-L324)
- [backend/role/views.py](file://backend/role/views.py#L143-L200)
- [backend/user/views.py](file://backend/user/views.py#L915-L928)

章节来源
- [backend/role/models.py](file://backend/role/models.py#L31-L45)
- [backend/user/views.py](file://backend/user/views.py#L296-L324)
- [backend/role/views.py](file://backend/role/views.py#L143-L200)
- [backend/user/views.py](file://backend/user/views.py#L915-L928)

## 性能考虑
- 登录时通过原生 SQL 查询 sys_user_role 与 sys_role_menu，减少 ORM 层级开销，提升权限查询效率。
- 建议在 sys_user_role 上为 user_id 与 role_id 建立索引，以优化查询性能。
- 批量删除用户或角色时，先清理 sys_user_role 再删除主表记录，避免多次触发 PROTECT 约束导致的事务回滚与性能损耗。

## 故障排查指南
- 删除角色失败：若提示无法删除角色，请确认 sys_user_role 中是否仍有该角色的用户关联未清理，或是否包含受保护的角色（如管理员角色）。
- 删除用户失败：若提示无法删除用户，请确认 sys_user_role 中是否仍有该用户的角色关联未清理。
- 登录后无权限：请检查 sys_user_role 是否正确记录了用户的角色关联，以及 sys_role_menu 是否正确建立了角色与菜单的权限映射。

章节来源
- [backend/role/views.py](file://backend/role/views.py#L143-L200)
- [backend/user/views.py](file://backend/user/views.py#L770-L784)
- [backend/user/views.py](file://backend/user/views.py#L915-L928)

## 结论
sys_user_role 作为用户与角色之间的多对多关联桥梁，在 RBAC 权限模型中承担着“角色授予”的关键职责。通过 PROTECT 约束策略，有效保护了用户与角色的关联数据不被误删；在登录流程中，它驱动了权限查询与菜单生成；在管理操作中，它明确了角色分配与回收的增删改逻辑。遵循本文所述的设计与实践，可确保权限系统的稳定性与可维护性。