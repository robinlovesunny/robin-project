# ORM模型与数据库设计

<cite>
**本文档引用的文件**  
- [user/models.py](file://backend/user/models.py)
- [role/models.py](file://backend/role/models.py)
- [menu/models.py](file://backend/menu/models.py)
- [bsns/models.py](file://backend/bsns/models.py)
- [docs/database/sql_formatted.sql](file://docs/database/sql_formatted.sql)
- [user/migrations/0001_initial.py](file://backend/user/migrations/0001_initial.py)
- [user/migrations/0002_update_sysuser_fields.py](file://backend/user/migrations/0002_update_sysuser_fields.py)
- [role/migrations/0001_initial.py](file://backend/role/migrations/0001_initial.py)
- [menu/migrations/0001_initial.py](file://backend/menu/migrations/0001_initial.py)
- [bsns/migrations/0001_initial.py](file://backend/bsns/migrations/0001_initial.py)
</cite>

## 目录
1. [引言](#引言)
2. [核心数据模型定义](#核心数据模型定义)
3. [模型关系分析](#模型关系分析)
4. [数据库表结构与索引策略](#数据库表结构与索引策略)
5. [数据访问最佳实践](#数据访问最佳实践)
6. [性能优化建议](#性能优化建议)
7. [结论](#结论)

## 引言
本项目采用Django框架实现基于角色的权限管理系统（RBAC），包含用户、角色、菜单和业务部门等核心模块。本文档详细描述了`SysUser`、`SysRole`、`SysMenu`等核心ORM模型的字段定义、约束条件和业务含义，分析模型间的关联关系，并基于SQL脚本说明数据库设计策略，为后端开发者提供数据访问的最佳实践指导。

## 核心数据模型定义

### SysUser 用户模型
`SysUser`模型定义系统用户的基本信息和状态，对应数据库表`sys_user`。

**字段定义：**
- `id`: 自增主键，唯一标识用户
- `username`: 字符串(100)，唯一，用户名（登录凭证）
- `password`: 字符串(100)，密码（加密存储）
- `avatar`: 字符串(255)，可为空，用户头像URL
- `email`: 字符串(100)，可为空，用户邮箱
- `phonenumber`: 字符串(20)，可为空，手机号码
- `login_date`: 日期，可为空，最后登录时间
- `status`: 字符串(1)，默认'0'，账号状态（0正常，1停用）
- `create_time`: 日期时间，可为空，创建时间
- `update_time`: 日期时间，可为空，更新时间
- `remark`: 字符串(500)，可为空，备注
- `dept`: 外键，关联`bsns.SysDept`，所属部门

**约束条件：**
- `username`字段具有唯一性约束，确保用户名不重复
- `create_time`和`update_time`字段在模型中允许为空，但在实际应用中应通过业务逻辑填充

**业务含义：**
该模型是系统身份认证的基础，存储所有系统用户的注册信息和状态，通过`status`字段控制账户的启用与停用。

**本节来源**
- [user/models.py](file://backend/user/models.py#L5-L33)
- [user/migrations/0001_initial.py](file://backend/user/migrations/0001_initial.py#L14-L28)
- [user/migrations/0002_update_sysuser_fields.py](file://backend/user/migrations/0002_update_sysuser_fields.py#L13-L32)

### SysRole 角色模型
`SysRole`模型定义系统角色的权限配置，对应数据库表`sys_role`。

**字段定义：**
- `id`: 自增主键，唯一标识角色
- `name`: 字符串(30)，可为空，角色名称（如"超级管理员"）
- `code`: 字符串(100)，可为空，角色权限字符串（如"admin"）
- `create_time`: 日期，可为空，创建时间
- `update_time`: 日期，可为空，更新时间
- `remark`: 字符串(500)，可为空，备注

**约束条件：**
- 无字段级唯一约束，但`code`在业务逻辑中应保持唯一
- `create_time`和`update_time`为日期类型，精度为天

**业务含义：**
角色是权限分配的单位，通过`code`字段标识角色的权限级别，用于前端菜单显示和后端接口访问控制。

**本节来源**
- [role/models.py](file://backend/role/models.py#L13-L22)
- [role/migrations/0001_initial.py](file://backend/role/migrations/0001_initial.py#L16-L25)

### SysMenu 菜单模型
`SysMenu`模型定义系统菜单的树形结构，对应数据库表`sys_menu`。

**字段定义：**
- `id`: 自增主键，唯一标识菜单项
- `name`: 字符串(50)，唯一，菜单名称
- `icon`: 字符串(100)，可为空，菜单图标（如"system"）
- `parent_id`: 整数，可为空，父菜单ID（自引用）
- `order_num`: 整数，可为空，显示顺序
- `path`: 字符串(200)，可为空，路由地址
- `component`: 字符串(255)，可为空，前端组件路径
- `menu_type`: 字符串(1)，可为空，菜单类型（M:目录, C:菜单, F:按钮）
- `perms`: 字符串(100)，可为空，权限标识（如"system:user:list"）
- `create_time`: 日期，可为空，创建时间
- `update_time`: 日期，可为空，更新时间
- `remark`: 字符串(500)，可为空，备注

**约束条件：**
- `name`字段具有唯一性约束
- `parent_id`为整数类型而非外键，需通过业务逻辑维护树形结构完整性

**业务含义：**
该模型支持动态菜单配置，通过`menu_type`区分不同层级和类型的菜单项，`perms`字段用于细粒度的按钮级权限控制。

**本节来源**
- [menu/models.py](file://backend/menu/models.py#L10-L28)
- [menu/migrations/0001_initial.py](file://backend/menu/migrations/0001_initial.py#L16-L30)

### SysDept 部门模型
`SysDept`模型定义组织架构中的部门信息，支持树形结构，对应数据库表`sys_dept`。

**字段定义：**
- `id`: 自增主键，唯一标识部门
- `name`: 字符串(50)，部门名称
- `parent`: 外键，自引用，上级部门
- `order_num`: 整数，默认0，显示顺序
- `leader`: 字符串(50)，可为空，负责人
- `phone`: 字符串(20)，可为空，联系电话
- `email`: 字符串(100)，可为空，邮箱
- `status`: 字符串(1)，默认'0'，状态（0正常，1停用）
- `create_time`: 日期时间，自动填充，创建时间
- `update_time`: 日期时间，自动填充，更新时间
- `remark`: 字符串(500)，可为空，备注

**约束条件：**
- `parent`字段为自引用外键，使用`SET_NULL`删除策略
- `order_num`和`id`共同决定排序顺序

**业务含义：**
该模型实现组织架构管理，支持多级部门嵌套，`SysUser`通过外键关联到此模型，实现用户与部门的归属关系。

**本节来源**
- [bsns/models.py](file://backend/bsns/models.py#L5-L33)
- [bsns/migrations/0001_initial.py](file://backend/bsns/migrations/0001_initial.py#L34-L48)

### SysPost 岗位模型
`SysPost`模型定义系统岗位信息，对应数据库表`sys_post`。

**字段定义：**
- `id`: 自增主键，唯一标识岗位
- `code`: 字符串(64)，唯一，岗位编码
- `name`: 字符串(50)，岗位名称
- `order_num`: 整数，默认0，显示顺序
- `status`: 字符串(1)，默认'0'，状态（0正常，1停用）
- `create_time`: 日期时间，自动填充，创建时间
- `update_time`: 日期时间，自动填充，更新时间
- `remark`: 字符串(500)，可为空，备注

**约束条件：**
- `code`字段具有唯一性约束

**业务含义：**
该模型用于管理岗位信息，可通过`SysUserPost`关联表与用户建立多对多关系，实现岗位分配功能。

**本节来源**
- [bsns/models.py](file://backend/bsns/models.py#L36-L54)
- [bsns/migrations/0001_initial.py](file://backend/bsns/migrations/0001_initial.py#L15-L26)

## 模型关系分析

### SysUser与SysRole的多对多关联
用户与角色之间存在多对多关系，一个用户可以拥有多个角色，一个角色也可以被多个用户拥有。这种关系通过中间表`sys_user_role`实现。

```mermaid
erDiagram
SYS_USER ||--o{ SYS_USER_ROLE : "拥有"
SYS_ROLE ||--o{ SYS_USER_ROLE : "被分配"
SYS_USER {
int id PK
string username UK
string password
string avatar
string email
string phonenumber
date login_date
string status
datetime create_time
datetime update_time
string remark
int dept_id FK
}
SYS_ROLE {
int id PK
string name
string code
date create_time
date update_time
string remark
}
SYS_USER_ROLE {
int id PK
int user_id FK
int role_id FK
}
```

**图示来源**
- [role/models.py](file://backend/role/models.py#L31-L39)
- [user/models.py](file://backend/user/models.py#L5-L33)

### SysMenu的自引用树形结构
菜单模型通过`parent_id`字段实现自引用，形成树形结构。顶级菜单的`parent_id`为NULL或0，子菜单通过`parent_id`指向父菜单的`id`。

```mermaid
graph TD
A[系统管理] --> B[用户管理]
A --> C[角色管理]
A --> D[菜单管理]
E[业务管理] --> F[部门管理]
E --> G[岗位管理]
style A fill:#f9f,stroke:#333
style E fill:#f9f,stroke:#333
```

**图示来源**
- [menu/models.py](file://backend/menu/models.py#L10-L28)
- [docs/database/sql_formatted.sql](file://docs/database/sql_formatted.sql#L16-L22)

### SysUser与bsns模块的部门关联
用户模型通过`dept`外键字段与`SysDept`模型建立一对多关系，表示一个部门可以有多个用户，但一个用户只能属于一个部门。

```mermaid
erDiagram
SYS_DEPT ||--o{ SYS_USER : "包含"
SYS_DEPT {
int id PK
string name
int parent_id FK
int order_num
string leader
string phone
string email
string status
datetime create_time
datetime update_time
string remark
}
SYS_USER {
int id PK
string username UK
string password
string avatar
string email
string phonenumber
date login_date
string status
datetime create_time
datetime update_time
string remark
int dept_id FK
}
```

**图示来源**
- [user/models.py](file://backend/user/models.py#L20-L27)
- [bsns/models.py](file://backend/bsns/models.py#L5-L33)

### 角色与菜单的权限关联
角色与菜单之间通过`sys_role_menu`中间表建立多对多关系，定义角色可以访问的菜单项，实现基于角色的菜单权限控制。

```mermaid
erDiagram
SYS_ROLE ||--o{ SYS_ROLE_MENU : "授权"
SYS_MENU ||--o{ SYS_ROLE_MENU : "被授权"
SYS_ROLE {
int id PK
string name
string code
date create_time
date update_time
string remark
}
SYS_MENU {
int id PK
string name UK
string icon
int parent_id
int order_num
string path
string component
string menu_type
string perms
date create_time
date update_time
string remark
}
SYS_ROLE_MENU {
int id PK
int role_id FK
int menu_id FK
}
```

**图示来源**
- [menu/models.py](file://backend/menu/models.py#L53-L60)
- [role/models.py](file://backend/role/models.py#L13-L22)

## 数据库表结构与索引策略

### 表结构设计分析
基于`sql_formatted.sql`文件和Django迁移文件，系统数据库包含以下核心表：

**sys_user 表**
- 主键：`id`
- 唯一索引：`username`
- 外键：`dept_id` → `sys_dept.id`
- 字段：存储用户基本信息和状态

**sys_role 表**
- 主键：`id`
- 字段：存储角色名称、权限码和元数据

**sys_menu 表**
- 主键：`id`
- 唯一索引：`name`
- 字段：存储菜单树形结构和路由信息

**sys_dept 表**
- 主键：`id`
- 外键：`parent_id` → `sys_dept.id`
- 字段：存储部门树形结构和联系信息

**关联表**
- `sys_user_role`: 用户-角色多对多关联
- `sys_role_menu`: 角色-菜单多对多关联
- `sys_user_post`: 用户-岗位多对多关联（未在SQL中显式定义）

### 索引策略
当前数据库设计中，Django自动为以下字段创建索引：
- 所有主键字段（`id`）
- 外键字段（如`dept_id`、`role_id`、`menu_id`）
- 唯一约束字段（如`username`、`name`）

**建议的额外索引：**
1. 在`sys_user.status`字段上创建索引，优化用户状态查询性能
2. 在`sys_menu.parent_id`字段上创建索引，加速树形结构查询
3. 在`sys_role.code`字段上创建唯一索引，确保角色权限码唯一性

```sql
-- 建议的索引创建语句
CREATE INDEX idx_sys_user_status ON sys_user(status);
CREATE INDEX idx_sys_menu_parent_id ON sys_menu(parent_id);
CREATE UNIQUE INDEX idx_sys_role_code ON sys_role(code);
```

**本节来源**
- [docs/database/sql_formatted.sql](file://docs/database/sql_formatted.sql)
- [user/migrations/0001_initial.py](file://backend/user/migrations/0001_initial.py)
- [role/migrations/0001_initial.py](file://backend/role/migrations/0001_initial.py)
- [menu/migrations/0001_initial.py](file://backend/menu/migrations/0001_initial.py)
- [bsns/migrations/0001_initial.py](file://backend/bsns/migrations/0001_initial.py)

## 数据访问最佳实践

### ORM查询示例
以下是针对核心模型的典型ORM查询示例：

**获取用户及其部门信息**
```python
# 使用select_related优化外键查询
user = SysUser.objects.select_related('dept').get(id=user_id)
dept_name = user.dept.name if user.dept else None
```

**获取角色的所有菜单权限**
```python
# 使用prefetch_related优化多对多查询
role = SysRole.objects.prefetch_related('sysrolemenu_set__menu').get(id=role_id)
menus = [item.menu for item in role.sysrolemenu_set.all()]
```

**查询部门及其子部门**
```python
# 获取指定部门的所有子部门（一级）
dept = SysDept.objects.get(id=dept_id)
children = dept.children.all()
```

**用户-角色关联查询**
```python
# 获取用户的所有角色
user = SysUser.objects.get(id=user_id)
roles = [user_role.role for user_role in user.sysuserrole_set.all()]
```

**本节来源**
- [user/models.py](file://backend/user/models.py)
- [role/models.py](file://backend/role/models.py)
- [bsns/models.py](file://backend/bsns/models.py)

## 性能优化建议

### 查询优化
1. **使用select_related**：对于外键关系（如`SysUser.dept`），使用`select_related()`进行SQL JOIN，避免N+1查询问题。
2. **使用prefetch_related**：对于多对多关系（如`SysUser`到`SysRole`），使用`prefetch_related()`批量加载关联数据。
3. **字段选择优化**：使用`only()`或`defer()`方法仅加载必要的字段，减少数据传输量。

### 缓存策略
1. **部门树缓存**：将部门树形结构缓存到Redis，避免频繁数据库查询。
2. **角色权限缓存**：将用户的角色和菜单权限缓存，减少认证时的数据库访问。
3. **使用Django缓存框架**：合理配置缓存后端，对频繁读取但不常变更的数据进行缓存。

### 数据库层面优化
1. **添加复合索引**：在常用查询条件组合上创建复合索引，如`(status, create_time)`。
2. **定期分析查询计划**：使用`explain`分析慢查询，优化查询语句和索引设计。
3. **考虑读写分离**：对于高并发场景，可配置数据库读写分离，提高系统吞吐量。

**本节来源**
- [user/models.py](file://backend/user/models.py)
- [role/models.py](file://backend/role/models.py)
- [menu/models.py](file://backend/menu/models.py)
- [bsns/models.py](file://backend/bsns/models.py)

## 结论
本项目通过Django ORM实现了完整的RBAC权限管理系统，核心模型设计合理，关系清晰。`SysUser`、`SysRole`、`SysMenu`等模型通过中间关联表实现了灵活的多对多关系，`SysDept`的自引用设计支持组织架构的树形管理。数据库表结构与ORM模型高度一致，但在索引策略上仍有优化空间。建议开发者遵循ORM最佳实践，合理使用`select_related`和`prefetch_related`，并结合缓存机制提升系统性能。