# 用户表 (sys_user)

<cite>
**本文引用的文件**
- [backend/user/models.py](file://backend/user/models.py)
- [backend/user/migrations/0001_initial.py](file://backend/user/migrations/0001_initial.py)
- [backend/user/migrations/0002_update_sysuser_fields.py](file://backend/user/migrations/0002_update_sysuser_fields.py)
- [backend/role/models.py](file://backend/role/models.py)
- [backend/menu/models.py](file://backend/menu/models.py)
- [docs/database/unicom_database_setup.sql](file://docs/database/unicom_database_setup.sql)
- [backend/user/views.py](file://backend/user/views.py)
- [backend/user/test_login.py](file://backend/user/test_login.py)
- [README.md](file://README.md)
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
本文件围绕用户表 sys_user 的数据模型展开，系统性梳理其字段定义、数据类型、约束条件以及在数据库中的物理实现；同时对比 Django ORM 模型与 SQL 建表语句的一致性，重点说明 username 的唯一性约束、status 字段默认值及时间字段的自动更新机制；并阐述该表在 RBAC 权限体系中的核心地位，作为用户身份认证与权限分配的基础数据源。文档还提供实际测试数据示例，并解释各字段在登录、权限校验等关键流程中的使用方式。

## 项目结构
- 用户模型与序列化位于 user 应用，迁移文件定义了表结构演进历史。
- 角色与菜单模型位于 role 与 menu 应用，用户-角色关联表由 role 应用维护。
- 数据库初始化脚本提供了标准的 SQL 建表与测试数据，便于对照验证。

```mermaid
graph TB
subgraph "用户域"
U["SysUser 模型<br/>字段: id, username, password, avatar, email, phonenumber, login_date, status, create_time, update_time, remark"]
US["SysUserSerializer 序列化器"]
end
subgraph "角色域"
R["SysRole 模型"]
UR["SysUserRole 模型<br/>多对多关联: user <-> role"]
end
subgraph "菜单域"
M["SysMenu 模型"]
RM["SysRoleMenu 模型<br/>多对多关联: role <-> menu"]
end
U --- UR
R --- RM
U --- M
```

图表来源
- [backend/user/models.py](file://backend/user/models.py#L5-L27)
- [backend/role/models.py](file://backend/role/models.py#L12-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L10-L67)

章节来源
- [backend/user/models.py](file://backend/user/models.py#L5-L27)
- [backend/role/models.py](file://backend/role/models.py#L12-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L10-L67)

## 核心组件
- SysUser 模型：定义用户实体的字段、主键、唯一性与空值策略，并指定数据库表名为 sys_user。
- SysUserSerializer：基于 ModelSerializer 自动生成字段映射，支持全字段序列化。
- SysUserRole：用户与角色的多对多关联表，支撑 RBAC 权限体系。
- SysMenu/SysRoleMenu：菜单与角色的多对多关联表，支撑动态菜单与权限控制。

章节来源
- [backend/user/models.py](file://backend/user/models.py#L5-L27)
- [backend/role/models.py](file://backend/role/models.py#L12-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L10-L67)

## 架构总览
用户表在 RBAC 权限体系中处于中心地位：登录时通过 SysUser 校验凭据并发放 JWT；随后依据 SysUserRole 与 SysRoleMenu 构建用户可访问的菜单树与权限集合。下图展示登录流程的关键调用链。

```mermaid
sequenceDiagram
participant FE as "前端"
participant LV as "LoginView"
participant UM as "SysUser 模型"
participant RS as "SysRole 模型"
participant MS as "SysMenu 模型"
participant JWT as "JWT 令牌"
FE->>LV : "提交用户名/密码/验证码"
LV->>UM : "按用户名与密码查询用户"
UM-->>LV : "返回用户对象"
LV->>RS : "查询用户拥有的角色"
RS-->>LV : "返回角色列表"
LV->>MS : "查询角色对应的菜单"
MS-->>LV : "返回菜单集合"
LV->>JWT : "生成并返回访问令牌"
LV-->>FE : "返回 token、用户信息、菜单树"
```

图表来源
- [backend/user/views.py](file://backend/user/views.py#L143-L236)
- [backend/user/models.py](file://backend/user/models.py#L5-L27)
- [backend/role/models.py](file://backend/role/models.py#L12-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L10-L67)

## 详细组件分析

### 字段定义与业务含义
- id：自增主键，唯一标识用户。
- username：用户名，长度上限 100，唯一约束；作为登录凭据之一。
- password：密码，长度上限 100；当前实现为明文存储（测试用途），生产环境建议加密。
- avatar：头像 URL，最大长度 255，可为空。
- email：邮箱，最大长度 100，可为空。
- phonenumber：手机号，最大长度 20，可为空。
- login_date：最后登录日期，可为空。
- status：用户状态，长度 1，可为空；当前逻辑中默认值为“正常”，但模型层未强制默认值。
- create_time：创建时间，DateTimeField，可为空。
- update_time：更新时间，DateTimeField，可为空。
- remark：备注，最大长度 500，可为空。

章节来源
- [backend/user/models.py](file://backend/user/models.py#L5-L27)

### 数据库物理实现与迁移一致性
- 初始迁移（0001_initial.py）定义了 SysUser 的字段与约束，其中：
  - username 长度为 100，唯一约束；
  - status 为 IntegerField；
  - create_time/update_time 为 DateField；
  - phonenumber 长度为 11。
- 后续迁移（0002_update_sysuser_fields.py）修正：
  - create_time/update_time 改为 DateTimeField；
  - phonenumber 长度改为 20；
  - status 改为 CharField(1)；
  - 明确表名为 sys_user。
- 对照 SQL 初始化脚本（unicom_database_setup.sql）：
  - username 长度为 50，且声明为 NOT NULL；
  - avatar 默认值为 'default.jpg'；
  - status 默认值为 '1'（正常）；
  - create_time/update_time 具有默认值与自动更新行为；
  - 未声明 username 的唯一性约束。
  
结论：ORM 与 SQL 在以下方面存在差异：
- username 唯一性：ORM 层已声明唯一，SQL 层未声明唯一索引，存在潜在冲突风险。
- status 默认值：SQL 层默认 '1'，ORM 层未设置默认值，需注意默认值差异。
- 时间字段默认值与自动更新：SQL 层具备默认值与自动更新，ORM 层未体现，需在业务侧补充。

章节来源
- [backend/user/migrations/0001_initial.py](file://backend/user/migrations/0001_initial.py#L14-L29)
- [backend/user/migrations/0002_update_sysuser_fields.py](file://backend/user/migrations/0002_update_sysuser_fields.py#L13-L37)
- [docs/database/unicom_database_setup.sql](file://docs/database/unicom_database_setup.sql#L8-L20)

### 字段约束与默认值
- 唯一性：username 在 ORM 中声明唯一；SQL 中未声明唯一索引，建议在数据库层面补全唯一约束。
- 默认值：
  - SQL 层 status 默认 '1'，ORM 层未设置默认值；
  - SQL 层 create_time/update_time 具有默认值与自动更新；
  - SQL 层 avatar 默认 'default.jpg'。
- 空值策略：除 username、password、status、avatar、email、phonenumber、login_date、remark 外，其余字段均允许为空。

章节来源
- [backend/user/models.py](file://backend/user/models.py#L5-L27)
- [docs/database/unicom_database_setup.sql](file://docs/database/unicom_database_setup.sql#L8-L20)

### RBAC 权限体系中的核心作用
- 用户认证：登录接口通过 SysUser 校验用户名与密码，成功后签发 JWT。
- 角色与菜单：SysUserRole 将用户与角色关联，SysRoleMenu 将角色与菜单关联，从而动态生成用户可见菜单与权限。
- 权限校验：前端在访问受保护资源时携带 JWT，后端解析并据此决定是否放行。

章节来源
- [backend/user/views.py](file://backend/user/views.py#L143-L236)
- [backend/role/models.py](file://backend/role/models.py#L12-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L10-L67)
- [README.md](file://README.md#L222-L253)

### 关键流程中的字段使用
- 登录流程：
  - 读取 username/password 作为凭据；
  - 成功后生成 token 并返回用户信息；
  - 会根据用户角色与菜单构建权限树。
- 用户管理：
  - 新增用户时，status 默认值为 '0'（正常），create_time/update_time 设置为当前时间；
  - 修改用户时，仅更新传入字段并更新 update_time；
  - 删除用户时，先删除关联的角色关系再删除用户记录。
- 搜索与展示：
  - 搜索按 username 模糊匹配；
  - 展示时将 status 转换为整数以便前端开关组件使用。

章节来源
- [backend/user/views.py](file://backend/user/views.py#L143-L236)
- [backend/user/views.py](file://backend/user/views.py#L321-L387)
- [backend/user/views.py](file://backend/user/views.py#L582-L628)

### 实际测试数据示例
- SQL 初始化脚本包含多条测试数据，字段覆盖完整，可用于验证字段映射与序列化输出。
- 测试用例包含超级管理员、普通用户与禁用用户，验证登录与错误处理。

章节来源
- [docs/database/unicom_database_setup.sql](file://docs/database/unicom_database_setup.sql#L23-L31)
- [backend/user/test_login.py](file://backend/user/test_login.py#L44-L69)
- [backend/user/test_login.py](file://backend/user/test_login.py#L342-L347)

## 依赖分析
- SysUser 与 SysUserRole：用户与角色的多对多关联，支撑权限分配。
- SysRole 与 SysRoleMenu：角色与菜单的多对多关联，支撑菜单授权。
- SysUser 与 SysMenu：通过中间表间接关联，形成“用户-角色-菜单”的权限链路。

```mermaid
erDiagram
SYS_USER {
int id PK
varchar username UK
varchar password
varchar avatar
varchar email
varchar phonenumber
date login_date
char status
datetime create_time
datetime update_time
varchar remark
}
SYS_ROLE {
int id PK
varchar name
varchar code
date create_time
date update_time
varchar remark
}
SYS_USER_ROLE {
int id PK
int role_id FK
int user_id FK
}
SYS_MENU {
int id PK
varchar name UK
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
SYS_ROLE_MENU {
int id PK
int role_id FK
int menu_id FK
}
SYS_USER ||--o{ SYS_USER_ROLE : "拥有"
SYS_ROLE ||--o{ SYS_ROLE_MENU : "授权"
SYS_USER_ROLE ||--o{ SYS_MENU : "通过角色访问"
```

图表来源
- [backend/user/models.py](file://backend/user/models.py#L5-L27)
- [backend/role/models.py](file://backend/role/models.py#L12-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L10-L67)

章节来源
- [backend/user/models.py](file://backend/user/models.py#L5-L27)
- [backend/role/models.py](file://backend/role/models.py#L12-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L10-L67)

## 性能考虑
- 唯一性索引：username 唯一性应在数据库层补全，避免 ORM 与 SQL 不一致导致的并发写入问题。
- 时间字段：create_time/update_time 在 SQL 层具备默认值与自动更新，建议在 ORM 层也统一处理，减少业务侧重复赋值。
- 查询优化：登录与搜索涉及 username 的等值/模糊匹配，建议在 username 上建立索引以提升查询效率。
- 序列化开销：大量用户数据的序列化与菜单树构建可能带来额外开销，建议在高并发场景下引入缓存与分页。

## 故障排查指南
- 登录失败：
  - 检查用户名与密码是否正确；确认 SQL 初始化脚本中的测试数据是否与预期一致。
  - 查看登录接口的异常分支与错误返回，定位具体原因。
- 用户名冲突：
  - 若出现唯一性冲突，检查数据库是否已存在相同 username，或确认迁移是否同步至数据库。
- 状态异常：
  - status 默认值在 SQL 与 ORM 层不一致，新增用户时需明确传入 status 或在 ORM 层设置默认值。
- 时间字段异常：
  - create_time/update_time 在 SQL 层具备默认值与自动更新，若 ORM 层未设置，可能导致时间字段为空或不一致。

章节来源
- [backend/user/views.py](file://backend/user/views.py#L143-L236)
- [docs/database/unicom_database_setup.sql](file://docs/database/unicom_database_setup.sql#L8-L20)
- [backend/user/test_login.py](file://backend/user/test_login.py#L44-L69)

## 结论
- SysUser 是 RBAC 权限体系的基石，承载用户身份与权限入口。
- ORM 与 SQL 在 username 唯一性、status 默认值与时间字段自动更新方面存在差异，建议在数据库层补齐唯一性约束与默认值，确保一致性。
- 生产环境中应强化安全措施，如密码加密、验证码与登录频率限制等。
- 通过 SysUserRole 与 SysRoleMenu 的多对多关联，系统实现了灵活的权限分配与动态菜单生成。

## 附录

### 字段映射与约束对照表
- 字段名：id
  - 类型：自增主键
  - 约束：PK
  - 业务含义：用户唯一标识
- 字段名：username
  - 类型：CharField(100)
  - 约束：唯一
  - 业务含义：登录凭据之一
  - 与 SQL 差异：SQL 中 username 长度为 50，且未声明唯一索引
- 字段名：password
  - 类型：CharField(100)
  - 约束：无唯一性
  - 业务含义：登录凭据之一
  - 安全建议：生产环境应加密存储
- 字段名：avatar
  - 类型：CharField(255)
  - 约束：可空
  - 业务含义：头像 URL
  - SQL 默认值：'default.jpg'
- 字段名：email
  - 类型：CharField(100)
  - 约束：可空
  - 业务含义：联系邮箱
- 字段名：phonenumber
  - 类型：CharField(20)
  - 约束：可空
  - 业务含义：手机号
- 字段名：login_date
  - 类型：DateField
  - 约束：可空
  - 业务含义：最后登录日期
- 字段名：status
  - 类型：CharField(1)
  - 约束：可空
  - 业务含义：用户状态（0停用 1正常）
  - SQL 默认值：'1'
- 字段名：create_time
  - 类型：DateTimeField
  - 约束：可空
  - 业务含义：创建时间
  - SQL 默认值：CURRENT_TIMESTAMP
- 字段名：update_time
  - 类型：DateTimeField
  - 约束：可空
  - 业务含义：更新时间
  - SQL 默认值：CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
- 字段名：remark
  - 类型：CharField(500)
  - 约束：可空
  - 业务含义：备注

章节来源
- [backend/user/models.py](file://backend/user/models.py#L5-L27)
- [docs/database/unicom_database_setup.sql](file://docs/database/unicom_database_setup.sql#L8-L20)