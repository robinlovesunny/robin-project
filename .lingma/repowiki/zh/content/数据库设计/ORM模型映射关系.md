# ORM模型映射关系

<cite>
**本文引用的文件**
- [backend/user/models.py](file://backend/user/models.py)
- [backend/user/migrations/0001_initial.py](file://backend/user/migrations/0001_initial.py)
- [backend/user/migrations/0002_update_sysuser_fields.py](file://backend/user/migrations/0002_update_sysuser_fields.py)
- [backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py](file://backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py)
- [backend/role/models.py](file://backend/role/models.py)
- [backend/role/migrations/0001_initial.py](file://backend/role/migrations/0001_initial.py)
- [backend/menu/models.py](file://backend/menu/models.py)
- [backend/menu/migrations/0001_initial.py](file://backend/menu/migrations/0001_initial.py)
- [backend/menu/migrations/0002_initial.py](file://backend/menu/migrations/0002_initial.py)
- [backend/bsns/models.py](file://backend/bsns/models.py)
- [backend/bsns/migrations/0001_initial.py](file://backend/bsns/migrations/0001_initial.py)
- [backend/llm/models.py](file://backend/llm/models.py)
- [backend/llm/migrations/0001_initial.py](file://backend/llm/migrations/0001_initial.py)
- [backend/intelligence/models.py](file://backend/intelligence/models.py)
- [backend/intelligence/migrations/0001_initial.py](file://backend/intelligence/migrations/0001_initial.py)
- [backend/intelligence/migrations/0002_swebenchleaderboard.py](file://backend/intelligence/migrations/0002_swebenchleaderboard.py)
- [backend/intelligence/serializers.py](file://backend/intelligence/serializers.py)
- [backend/tests/unit/test_models.py](file://backend/tests/unit/test_models.py)
</cite>

## 目录
1. [引言](#引言)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考量](#性能考量)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 引言
本文件聚焦于DjangoTest项目的ORM模型映射关系，系统梳理用户、角色、菜单、部门、岗位等核心模型的字段类型映射、关系字段定义、约束声明与元数据配置；解释外键与多对多关系在Django中的实现方式；总结模型继承与抽象基类的使用现状；并给出模型设计最佳实践、常见陷阱以及迁移策略与版本兼容性建议。

## 项目结构
项目采用按功能域划分的模块化组织方式，核心业务模型分布在user、role、menu、bsns、llm、intelligence等子应用中，每个应用包含models.py、migrations/*、admin.py、apps.py、tests.py等标准文件，便于职责清晰与独立演进。

```mermaid
graph TB
subgraph "用户域"
UModels["user/models.py<br/>SysUser, SysUserPost"]
UMig1["user/migrations/0001_initial.py"]
UMig2["user/migrations/0002_update_sysuser_fields.py"]
UMig3["user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py"]
end
subgraph "角色域"
RModels["role/models.py<br/>SysRole, SysUserRole"]
RMig1["role/migrations/0001_initial.py"]
end
subgraph "菜单域"
MModels["menu/models.py<br/>SysMenu, SysRoleMenu"]
MMig1["menu/migrations/0001_initial.py"]
MMig2["menu/migrations/0002_initial.py"]
end
subgraph "组织域"
BModels["bsns/models.py<br/>SysDept, SysPost"]
BMig1["bsns/migrations/0001_initial.py"]
end
subgraph "智能域"
IModels["intelligence/models.py<br/>AppLeaderboard, SweBenchLeaderboard"]
IMig1["intelligence/migrations/0001_initial.py"]
IMig2["intelligence/migrations/0002_swebenchleaderboard.py"]
end
subgraph "LLM域"
LModels["llm/models.py<br/>Conversation, Message"]
LMig1["llm/migrations/0001_initial.py"]
end
UModels --- UMig1
UModels --- UMig2
UModels --- UMig3
RModels --- RMig1
MModels --- MMig1
MModels --- MMig2
BModels --- BMig1
IModels --- IMig1
IModels --- IMig2
LModels --- LMig1
```

图表来源
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/user/migrations/0001_initial.py](file://backend/user/migrations/0001_initial.py#L1-L31)
- [backend/user/migrations/0002_update_sysuser_fields.py](file://backend/user/migrations/0002_update_sysuser_fields.py#L1-L38)
- [backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py](file://backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py#L1-L73)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/role/migrations/0001_initial.py](file://backend/role/migrations/0001_initial.py#L1-L42)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/menu/migrations/0001_initial.py](file://backend/menu/migrations/0001_initial.py#L1-L46)
- [backend/menu/migrations/0002_initial.py](file://backend/menu/migrations/0002_initial.py#L1-L23)
- [backend/bsns/models.py](file://backend/bsns/models.py#L1-L82)
- [backend/bsns/migrations/0001_initial.py](file://backend/bsns/migrations/0001_initial.py#L1-L57)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L47)
- [backend/intelligence/migrations/0001_initial.py](file://backend/intelligence/migrations/0001_initial.py#L1-L37)
- [backend/intelligence/migrations/0002_swebenchleaderboard.py](file://backend/intelligence/migrations/0002_swebenchleaderboard.py#L1-L35)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)
- [backend/llm/migrations/0001_initial.py](file://backend/llm/migrations/0001_initial.py#L1-L51)

章节来源
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/bsns/models.py](file://backend/bsns/models.py#L1-L82)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L47)

## 核心组件
本节从“字段映射”“关系字段”“约束声明”“元数据配置”四个维度，逐项解析核心模型。

- 用户模型（SysUser）
  - 字段映射要点：主键自增；字符类字段含长度与唯一性；日期/时间字段支持空值；状态字段默认值；备注字段允许空值。
  - 关系字段：与部门（一对一）通过外键关联，删除策略为SET_NULL，related_name为users。
  - 约束声明：迁移中显式声明表名为sys_user，并在后续迁移中逐步调整字段类型与空值策略。
  - 元数据：Meta.db_table指定数据库表名；__str__返回username。
  - 迁移策略：初始创建、字段类型修正、表名固定、新增dept外键与多对多中间表创建。

- 角色模型（SysRole）
  - 字段映射要点：名称与权限字符串字段；日期类更新时间字段。
  - 关系字段：无直接外键，通过中间表SysUserRole建立多对多。
  - 约束声明：迁移中创建表与中间表，中间表未声明唯一约束，但实际在ORM层通过外键保护策略避免重复。
  - 元数据：Meta.db_table指定数据库表名。

- 菜单模型（SysMenu）
  - 字段映射要点：名称唯一；图标、路由、组件路径、类型、权限标识等；父子ID支持树形结构。
  - 关系字段：无直接外键，通过中间表SysRoleMenu建立多对多。
  - 约束声明：名称唯一；迁移中创建表与中间表。
  - 元数据：Meta.db_table指定数据库表名；__lt__用于比较显示顺序，便于排序。

- 部门模型（SysDept）
  - 字段映射要点：名称、排序序号、负责人、电话、邮箱、状态、时间戳、备注。
  - 关系字段：自引用外键指向自身，形成树形父子关系，related_name为children。
  - 约束声明：迁移中创建表，设置排序规则与元数据。
  - 元数据：Meta.verbose_name/verbose_name_plural用于后台显示；ordering按序号与ID排序；__str__返回name。

- 岗位模型（SysPost）
  - 字段映射要点：唯一编码、名称、排序序号、状态、时间戳、备注。
  - 关系字段：无直接外键，通过中间表SysUserPost建立多对多。
  - 约束声明：岗位编码唯一；迁移中创建表，设置排序规则与元数据。
  - 元数据：Meta.verbose_name/verbose_name_plural用于后台显示；ordering按序号与ID排序；__str__返回name。

- 用户-岗位中间表（SysUserPost）
  - 关系字段：user与post均为外键，CASCADE删除策略，related_name分别为user_posts与post_users。
  - 约束声明：unique_together确保用户-岗位不重复关联。
  - 元数据：Meta.db_table指定数据库表名。

- 用户-角色中间表（SysUserRole）
  - 关系字段：role与user均为外键，PROTECT删除策略，防止级联删除。
  - 约束声明：迁移中创建表。
  - 元数据：Meta.db_table指定数据库表名。

- 角色-菜单中间表（SysRoleMenu）
  - 关系字段：role与menu均为外键，PROTECT删除策略。
  - 约束声明：迁移中先创建含menu字段的表，后追加role字段完成完整中间表。
  - 元数据：Meta.db_table指定数据库表名。

- LLM对话与消息（Conversation/Message）
  - 字段映射要点：对话标题、激活状态、时间戳；消息角色枚举、内容、JSON元数据、时间戳。
  - 关系字段：Message外键关联Conversation，related_name为messages；Conversation可选关联SysUser。
  - 约束声明：迁移中创建两张表，设置排序与元数据。
  - 元数据：verbose_name/verbose_name_plural与ordering。

- 智能领域模型（AppLeaderboard/SweBenchLeaderboard）
  - 字段映射要点：排名、名称、描述、营收/解决率/成本等；部分字段允许空值；自动时间戳。
  - 约束声明：迁移中创建表，设置排序规则与元数据。
  - 元数据：verbose_name/verbose_name_plural与ordering。

章节来源
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/bsns/models.py](file://backend/bsns/models.py#L1-L82)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L47)

## 架构总览
下图展示核心模型间的外键与多对多关系，以及跨应用的依赖（如用户模型引用部门模型）。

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
varchar status
datetime create_time
datetime update_time
varchar remark
int dept_id FK
}
SYS_DEPT {
int id PK
varchar name
int parent_id FK
int order_num
varchar leader
varchar phone
varchar email
varchar status
datetime create_time
datetime update_time
varchar remark
}
SYS_POST {
int id PK
varchar code UK
varchar name
int order_num
varchar status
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
SYS_MENU {
int id PK
varchar name UK
varchar icon
int parent_id
int order_num
varchar path
varchar component
varchar menu_type
varchar perms
date create_time
date update_time
varchar remark
}
SYS_USER_POST {
int id PK
int user_id FK
int post_id FK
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
SYS_LLM_CONVERSATION {
int id PK
int user_id FK
varchar title
datetime created_at
datetime updated_at
boolean is_active
}
SYS_LLM_MESSAGE {
int id PK
int conversation_id FK
varchar role
text content
datetime created_at
json metadata
}
SYS_APP_LEADERBOARD {
int id PK
int rank
varchar name
text description
varchar revenue
varchar growth
varchar founder
varchar status
varchar website_url
datetime created_at
datetime updated_at
}
SYS_SWEBENCH_LEADERBOARD {
int id PK
int rank
varchar name
float resolved_rate
decimal instance_cost
date date
varchar release_version
varchar logo_url
boolean is_open_source
datetime updated_at
}
SYS_USER }o--|| SYS_DEPT : "dept"
SYS_DEPT }o--o| SYS_DEPT : "children"
SYS_USER ||--o{ SYS_USER_POST : "user_posts"
SYS_POST ||--o{ SYS_USER_POST : "post_users"
SYS_USER ||--o{ SYS_USER_ROLE : "user_roles"
SYS_ROLE ||--o{ SYS_USER_ROLE : "user_roles"
SYS_ROLE ||--o{ SYS_ROLE_MENU : "role_menus"
SYS_MENU ||--o{ SYS_ROLE_MENU : "role_menus"
SYS_LLM_MESSAGE }|--|| SYS_LLM_CONVERSATION : "conversation"
SYS_LLM_CONVERSATION ||--o{ SYS_LLM_MESSAGE : "messages"
```

图表来源
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/bsns/models.py](file://backend/bsns/models.py#L1-L82)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L47)

## 详细组件分析

### 用户模型（SysUser）与部门模型（SysDept）
- 设计思路
  - 用户与部门为一对一关系，通过外键dept指向SysDept，删除策略为SET_NULL，避免硬删除导致数据丢失。
  - 字段覆盖常用属性（头像、邮箱、手机、登录时间、状态、时间戳、备注），满足基础用户信息管理。
- 外键关系
  - SysUser.dept -> SysDept，related_name="users"，支持反向查询部门下的所有用户。
  - SysDept.parent -> SysDept，形成树形父子关系，related_name="children"。
- 元数据
  - SysUser.Meta.db_table="sys_user"；SysDept.Meta.db_table="sys_dept"，并设置verbose_name/verbose_name_plural与ordering。
- 迁移策略
  - 初始迁移创建SysUser字段集合；
  - 后续迁移修正字段类型与空值策略，并固定表名为sys_user；
  - 再后续迁移添加dept外键，同时创建多对多中间表sys_user_post并声明unique_together。

```mermaid
sequenceDiagram
participant Dev as "开发者"
participant Mig as "迁移脚本"
participant DB as "数据库"
Dev->>Mig : "添加dept外键到SysUser"
Mig->>DB : "ALTER TABLE sys_user ADD COLUMN dept_id"
Mig->>DB : "CREATE TABLE sys_user_post (user_id, post_id)"
Mig->>DB : "CREATE UNIQUE INDEX ON sys_user_post(user_id, post_id)"
Mig-->>Dev : "迁移完成"
```

图表来源
- [backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py](file://backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py#L1-L73)
- [backend/bsns/migrations/0001_initial.py](file://backend/bsns/migrations/0001_initial.py#L1-L57)

章节来源
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/bsns/models.py](file://backend/bsns/models.py#L1-L82)
- [backend/user/migrations/0001_initial.py](file://backend/user/migrations/0001_initial.py#L1-L31)
- [backend/user/migrations/0002_update_sysuser_fields.py](file://backend/user/migrations/0002_update_sysuser_fields.py#L1-L38)
- [backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py](file://backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py#L1-L73)
- [backend/bsns/migrations/0001_initial.py](file://backend/bsns/migrations/0001_initial.py#L1-L57)

### 角色模型（SysRole）、菜单模型（SysMenu）与中间表
- 设计思路
  - 角色与菜单通过中间表建立多对多关系，删除策略采用PROTECT，避免误删造成权限数据不一致。
  - 菜单模型支持树形结构（parent_id），并通过__lt__按order_num进行排序。
- 中间表
  - SysUserRole：用户-角色多对多；
  - SysRoleMenu：角色-菜单多对多。
- 迁移策略
  - SysRole与SysUserRole在role应用的初始迁移中创建；
  - SysMenu在menu应用的初始迁移中创建；
  - SysRoleMenu的迁移先创建含menu字段的表，再追加role字段，最终形成完整中间表。

```mermaid
sequenceDiagram
participant RoleMig as "role迁移"
participant MenuMig as "menu迁移"
participant DB as "数据库"
RoleMig->>DB : "CREATE TABLE sys_role"
RoleMig->>DB : "CREATE TABLE sys_user_role"
MenuMig->>DB : "CREATE TABLE sys_menu"
MenuMig->>DB : "CREATE TABLE sys_role_menu (menu_id)"
MenuMig->>DB : "ALTER TABLE sys_role_menu ADD COLUMN role_id"
```

图表来源
- [backend/role/migrations/0001_initial.py](file://backend/role/migrations/0001_initial.py#L1-L42)
- [backend/menu/migrations/0001_initial.py](file://backend/menu/migrations/0001_initial.py#L1-L46)
- [backend/menu/migrations/0002_initial.py](file://backend/menu/migrations/0002_initial.py#L1-L23)

章节来源
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/role/migrations/0001_initial.py](file://backend/role/migrations/0001_initial.py#L1-L42)
- [backend/menu/migrations/0001_initial.py](file://backend/menu/migrations/0001_initial.py#L1-L46)
- [backend/menu/migrations/0002_initial.py](file://backend/menu/migrations/0002_initial.py#L1-L23)

### 岗位模型（SysPost）与用户-岗位多对多
- 设计思路
  - 岗位模型以唯一编码约束岗位身份，支持多用户拥有多个岗位。
  - 中间表SysUserPost通过unique_together防止重复关联。
- 关系字段
  - user与post均为外键，CASCADE删除策略，related_name分别为user_posts与post_users。
- 迁移策略
  - 在user应用的迁移中创建中间表，并声明unique_together。

```mermaid
flowchart TD
Start(["创建用户-岗位关联"]) --> CheckDup["检查 unique_together(user, post)"]
CheckDup --> Dup{"是否已存在该关联？"}
Dup --> |是| Skip["跳过创建或提示重复"]
Dup --> |否| CreateRel["创建关联记录"]
CreateRel --> Done(["完成"])
Skip --> Done
```

图表来源
- [backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py](file://backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py#L60-L71)
- [backend/user/models.py](file://backend/user/models.py#L36-L45)

章节来源
- [backend/bsns/models.py](file://backend/bsns/models.py#L36-L55)
- [backend/user/models.py](file://backend/user/models.py#L36-L45)
- [backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py](file://backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py#L60-L71)

### LLM对话与消息模型
- 设计思路
  - Conversation与Message构成一对多关系，支持用户与匿名对话；消息角色使用choices枚举；metadata使用JSONField扩展能力。
- 关系字段
  - Message.conversation -> Conversation，related_name="messages"；
  - Conversation.user -> SysUser（可空），related_name="conversations"。
- 元数据
  - 表名与verbose_name设置；排序规则按更新时间或创建时间。

章节来源
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)
- [backend/llm/migrations/0001_initial.py](file://backend/llm/migrations/0001_initial.py#L1-L51)

### 智能领域模型
- 设计思路
  - AppLeaderboard与SweBenchLeaderboard分别承载不同榜单数据，字段覆盖排名、名称、关键指标与时间戳。
- 元数据
  - verbose_name/verbose_name_plural与ordering。

章节来源
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L47)
- [backend/intelligence/migrations/0001_initial.py](file://backend/intelligence/migrations/0001_initial.py#L1-L37)
- [backend/intelligence/migrations/0002_swebenchleaderboard.py](file://backend/intelligence/migrations/0002_swebenchleaderboard.py#L1-L35)

## 依赖分析
- 应用内依赖
  - user.models.SysUser依赖bsns.SysDept（跨应用外键）。
  - role.models.SysRole与menu.models.SysMenu通过中间表建立多对多关系。
  - bsns.SysDept自引用外键形成树形结构。
- 迁移依赖
  - user应用迁移依赖bsns初始迁移（创建SysDept/SysPost）。
  - menu应用迁移依赖role初始迁移（创建SysRoleMenu所需的role字段）。
- 测试依赖
  - 单元测试覆盖字段验证、关系测试与模型方法行为。

```mermaid
graph LR
UserMig["user迁移"] --> BsnsMig["bsns迁移"]
MenuMig["menu迁移"] --> RoleMig["role迁移"]
UserModel["user.models.SysUser"] --> DeptModel["bsns.models.SysDept"]
```

图表来源
- [backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py](file://backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py#L1-L20)
- [backend/bsns/migrations/0001_initial.py](file://backend/bsns/migrations/0001_initial.py#L1-L57)
- [backend/menu/migrations/0002_initial.py](file://backend/menu/migrations/0002_initial.py#L1-L23)
- [backend/role/migrations/0001_initial.py](file://backend/role/migrations/0001_initial.py#L1-L42)

章节来源
- [backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py](file://backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py#L1-L20)
- [backend/bsns/migrations/0001_initial.py](file://backend/bsns/migrations/0001_initial.py#L1-L57)
- [backend/menu/migrations/0002_initial.py](file://backend/menu/migrations/0002_initial.py#L1-L23)
- [backend/role/migrations/0001_initial.py](file://backend/role/migrations/0001_initial.py#L1-L42)

## 性能考量
- 索引与唯一约束
  - 唯一索引：SysUser.username、SysPost.code；名称唯一：SysMenu.name。
  - 唯一联合索引：SysUserPost.user+post，避免重复关联。
- 查询优化
  - 使用select_related/ prefetch_related减少N+1查询（例如用户-部门、用户-岗位、角色-菜单的反查）。
  - 对树形结构查询（部门父子关系）建议缓存根节点列表或使用Treebeard等第三方库。
- 时间字段
  - auto_now/auto_now_add仅用于时间戳字段，避免在业务逻辑中频繁更新。
- JSON字段
  - LLM消息的metadata适合存放非结构化扩展信息，避免频繁变更时的Schema迁移成本。

## 故障排查指南
- 常见问题与定位
  - 外键冲突：当删除角色或菜单时出现PROTECT错误，需先清理中间表数据或调整on_delete策略。
  - 重复关联：创建用户-岗位或用户-角色时触发唯一约束冲突，需先检查unique_together或去重。
  - 跨应用外键：迁移顺序错误会导致缺失表或列，需确保bsns迁移先于user迁移执行。
- 单元测试参考
  - 用户模型字段与关系测试、部门父子关系测试、用户-岗位/用户-角色/角色-菜单多对多关系测试、模型__str__输出测试等，均可作为回归验证依据。

章节来源
- [backend/tests/unit/test_models.py](file://backend/tests/unit/test_models.py#L1-L237)

## 结论
本项目在Django ORM层面实现了清晰的用户-组织-权限-内容模型映射，通过外键与中间表构建了稳定的关系网络。迁移文件体现了版本演进与兼容性处理（字段类型修正、表名固定、唯一约束引入）。建议在生产环境中配合索引、缓存与批量查询优化，持续完善跨应用依赖的迁移顺序与回滚策略。

## 附录
- 最佳实践
  - 明确on_delete策略：删除保护（PROTECT）适用于权限相关中间表；级联删除（CASCADE）适用于附属数据；SET_NULL适用于可空关联。
  - 使用unique_together与数据库唯一索引保证业务唯一性。
  - 为高频查询字段建立索引，避免全表扫描。
  - 使用Meta.ordering与自定义排序方法提升前端展示一致性。
- 常见陷阱
  - 忽视跨应用迁移依赖顺序，导致迁移失败。
  - 在中间表上遗漏唯一约束，导致重复关联。
  - 将复杂业务逻辑写入模型__str__或__lt__，影响查询与排序性能。
- 迁移策略与版本兼容性
  - 优先使用AlterField修正字段类型与空值，避免重建表。
  - 通过AddField添加可选字段，逐步替换旧字段。
  - 对唯一约束与索引变更，先添加后删除旧约束，确保数据一致性。
  - 严格控制verbose_name与ordering等元数据变更，避免破坏已有界面与排序逻辑。