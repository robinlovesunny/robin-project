# ER关系图设计

<cite>
**本文引用的文件**
- [backend/mysite/settings.py](file://backend/mysite/settings.py)
- [docs/database/unicom_database_setup.sql](file://docs/database/unicom_database_setup.sql)
- [docs/database/sql_formatted.sql](file://docs/database/sql_formatted.sql)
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
- [backend/user/views.py](file://backend/user/views.py)
- [backend/role/views.py](file://backend/role/views.py)
- [backend/menu/views.py](file://backend/menu/views.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心实体与关系总览](#核心实体与关系总览)
4. [架构概览](#架构概览)
5. [详细实体分析](#详细实体分析)
6. [依赖与约束分析](#依赖与约束分析)
7. [性能与扩展性考虑](#性能与扩展性考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：绘制规范与命名约定](#附录绘制规范与命名约定)

## 简介
本设计文档面向DjangoTest项目，基于仓库中的Django模型、迁移脚本与SQL初始化脚本，系统梳理并可视化“用户、角色、菜单、部门、岗位”等核心实体之间的ER关系。文档重点说明一对一、一对多、多对多关系的设计原理与实现方式，解释外键约束、引用完整性与级联操作规则，并结合登录鉴权流程展示如何通过数据库设计支撑RBAC权限模型与组织架构管理。

## 项目结构
- 后端采用Django多应用架构，核心模块包括：
  - user：用户与用户-岗位多对多关联
  - role：角色与角色-菜单多对多关联
  - menu：菜单树形结构与权限标识
  - bsns：组织架构（部门树形结构、岗位）
- 数据库默认使用MySQL，已在settings中配置连接参数。

```mermaid
graph TB
subgraph "后端应用"
U["user 应用<br/>用户模型/用户-岗位关联"]
R["role 应用<br/>角色模型/用户-角色关联/角色-菜单关联"]
M["menu 应用<br/>菜单模型/角色-菜单关联"]
B["bsns 应用<br/>部门模型/岗位模型"]
end
D["数据库(MySQL)"]
U --> D
R --> D
M --> D
B --> D
```

图表来源
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L115-L136)

章节来源
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L115-L136)

## 核心实体与关系总览
- 实体清单
  - sys_user：用户
  - sys_role：角色
  - sys_menu：菜单（支持树形父子关系）
  - sys_dept：部门（树形父子关系）
  - sys_post：岗位
  - sys_user_role：用户-角色 多对多关联表
  - sys_role_menu：角色-菜单 多对多关联表
  - sys_user_post：用户-岗位 多对多关联表
- 关系概览
  - 用户与部门：一对一（用户可归属一个部门；删除部门时，用户部门字段置空）
  - 用户与岗位：多对多（通过sys_user_post关联）
  - 用户与角色：多对多（通过sys_user_role关联）
  - 角色与菜单：多对多（通过sys_role_menu关联）
  - 菜单与自身：一对多（parent_id树形父子关系）
  - 部门与自身：一对多（parent自引用树形父子关系）

章节来源
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/bsns/models.py](file://backend/bsns/models.py#L1-L82)

## 架构概览
下图展示实体间的关系与典型调用链（登录时根据用户角色聚合菜单权限）：

```mermaid
erDiagram
SYS_USER ||--o{ SYS_USER_POST : "多对多"
SYS_USER }o--|| SYS_DEPT : "一对一"
SYS_USER_POST }o--|| SYS_POST : "多对多"
SYS_ROLE ||--o{ SYS_USER_ROLE : "多对多"
SYS_MENU ||--o{ SYS_ROLE_MENU : "多对多"
SYS_ROLE ||--o{ SYS_ROLE_MENU : "多对多"
SYS_MENU ||--o{ SYS_MENU : "树形父子(自关联)"
SYS_DEPT ||--o{ SYS_DEPT : "树形父子(自关联)"
```

图表来源
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/bsns/models.py](file://backend/bsns/models.py#L1-L82)

## 详细实体分析

### 用户 sys_user
- 字段要点
  - 主键：id（自增）
  - 唯一索引：username
  - 一对一：dept → sys_dept（on_delete=SET_NULL）
  - 多对多：user_posts → sys_post（通过sys_user_post）
- 迁移要点
  - 初始创建与字段调整、表名修正
  - 后续添加dept字段与用户-岗位关联表
- 业务要点
  - 登录时会查询用户角色与菜单集合，构建权限树
  - 支持头像上传、状态变更、分页检索等

章节来源
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/user/migrations/0001_initial.py](file://backend/user/migrations/0001_initial.py#L1-L31)
- [backend/user/migrations/0002_update_sysuser_fields.py](file://backend/user/migrations/0002_update_sysuser_fields.py#L1-L38)
- [backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py](file://backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py#L1-L73)
- [backend/user/views.py](file://backend/user/views.py#L200-L323)

### 角色 sys_role
- 字段要点
  - 主键：id
  - 多对多：roles → sys_user（通过sys_user_role）
  - 多对多：roles → sys_menu（通过sys_role_menu）
- 迁移要点
  - 初始创建角色表与用户-角色关联表
  - 后续补全角色-菜单关联表字段

章节来源
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/role/migrations/0001_initial.py](file://backend/role/migrations/0001_initial.py#L1-L42)
- [backend/menu/migrations/0002_initial.py](file://backend/menu/migrations/0002_initial.py#L1-L23)

### 菜单 sys_menu
- 字段要点
  - 主键：id
  - 树形字段：parent_id（自关联一对多）
  - 权限标识：perms
  - 多对多：menus → sys_role（通过sys_role_menu）
- 迁移要点
  - 初始创建菜单表与角色-菜单关联表
  - 后续补全角色-菜单关联表字段

章节来源
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/menu/migrations/0001_initial.py](file://backend/menu/migrations/0001_initial.py#L1-L46)
- [backend/menu/migrations/0002_initial.py](file://backend/menu/migrations/0002_initial.py#L1-L23)

### 部门 sys_dept
- 字段要点
  - 主键：id
  - 树形字段：parent → self（自关联一对多）
  - 多对多：users（related_name='users'）
- 迁移要点
  - 初始创建部门表（含parent自引用）

章节来源
- [backend/bsns/models.py](file://backend/bsns/models.py#L1-L82)
- [backend/bsns/migrations/0001_initial.py](file://backend/bsns/migrations/0001_initial.py#L1-L57)

### 岗位 sys_post
- 字段要点
  - 主键：id
  - 唯一索引：code
  - 多对多：posts → sys_user（通过sys_user_post）
- 迁移要点
  - 初始创建岗位表

章节来源
- [backend/bsns/models.py](file://backend/bsns/models.py#L1-L82)
- [backend/bsns/migrations/0001_initial.py](file://backend/bsns/migrations/0001_initial.py#L1-L57)

### 关联表
- sys_user_role：用户-角色 多对多
  - 外键：user → sys_user（PROTECT）
  - 外键：role → sys_role（PROTECT）
- sys_role_menu：角色-菜单 多对多
  - 外键：role → sys_role（PROTECT）
  - 外键：menu → sys_menu（PROTECT）
- sys_user_post：用户-岗位 多对多
  - 外键：user → sys_user（CASCADE）
  - 外键：post → sys_post（CASCADE）
  - 唯一约束：(user, post)

章节来源
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py](file://backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py#L60-L73)
- [backend/menu/migrations/0002_initial.py](file://backend/menu/migrations/0002_initial.py#L1-L23)

## 依赖与约束分析

### 外键与级联规则
- sys_user.dept → sys_dept：SET_NULL（删除部门不影响用户，但用户所属部门置空）
- sys_user_role.user → sys_user：PROTECT（禁止删除仍有角色绑定的用户）
- sys_user_role.role → sys_role：PROTECT（禁止删除仍有用户绑定的角色）
- sys_role_menu.role → sys_role：PROTECT（删除角色前需清理角色-菜单关联）
- sys_role_menu.menu → sys_menu：PROTECT（删除菜单前需清理角色-菜单关联）
- sys_user_post.user → sys_user：CASCADE（删除用户时级联删除用户-岗位关联）
- sys_user_post.post → sys_post：CASCADE（删除岗位时级联删除用户-岗位关联）
- sys_menu.parent_id 自关联：树形父子关系，删除子菜单不受影响；删除父菜单需先处理子项
- sys_dept.parent 自关联：树形父子关系，删除子部门不受影响；删除父部门需先处理子项

章节来源
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/bsns/models.py](file://backend/bsns/models.py#L1-L82)
- [backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py](file://backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py#L60-L73)
- [backend/menu/migrations/0002_initial.py](file://backend/menu/migrations/0002_initial.py#L1-L23)

### 引用完整性与索引
- sys_user.username：唯一索引，保障用户名唯一性
- sys_post.code：唯一索引，保障岗位编码唯一性
- sys_menu.name：唯一索引，保障菜单名称唯一性
- sys_user_post：联合唯一索引(user, post)，避免重复关联
- sys_menu.parent_id：建议建立索引以优化树形查询与排序
- sys_dept.parent：建议建立索引以优化树形查询与排序

章节来源
- [backend/user/migrations/0001_initial.py](file://backend/user/migrations/0001_initial.py#L1-L31)
- [backend/bsns/migrations/0001_initial.py](file://backend/bsns/migrations/0001_initial.py#L1-L57)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/user/models.py](file://backend/user/models.py#L1-L62)

### RBAC权限模型支撑
- 登录流程要点
  - 根据用户名与密码查找用户
  - 查询用户对应的角色ID集合
  - 查询角色对应的菜单ID集合，去重并排序
  - 构建菜单树（parent_id=0为根）
  - 序列化返回菜单列表与JWT令牌
- 该流程直接依赖多对多关系与树形结构字段，确保权限下发与界面渲染高效稳定

```mermaid
sequenceDiagram
participant C as "客户端"
participant V as "LoginView"
participant UQ as "用户查询"
participant RQ as "角色查询"
participant MQ as "菜单查询"
participant S as "序列化"
C->>V : "提交用户名/密码/行为验证token"
V->>UQ : "按用户名密码查询用户"
UQ-->>V : "返回用户对象"
V->>RQ : "查询用户的角色ID集合"
RQ-->>V : "返回角色ID列表"
V->>MQ : "查询每个角色的菜单ID集合"
MQ-->>V : "返回菜单ID集合(去重+排序)"
V->>V : "构建菜单树(parent_id=0为根)"
V->>S : "序列化菜单树"
S-->>C : "返回token+菜单树"
```

图表来源
- [backend/user/views.py](file://backend/user/views.py#L200-L323)
- [backend/menu/views.py](file://backend/menu/views.py#L24-L61)
- [backend/role/views.py](file://backend/role/views.py#L237-L327)

章节来源
- [backend/user/views.py](file://backend/user/views.py#L200-L323)
- [backend/menu/views.py](file://backend/menu/views.py#L24-L61)
- [backend/role/views.py](file://backend/role/views.py#L237-L327)

### 组织架构管理支撑
- 部门树形结构
  - parent自引用，支持无限层级
  - 支持排序字段order_num，便于前端展示
- 用户归属部门
  - 用户dept字段关联sys_dept，删除部门时用户部门清空，避免悬挂引用
- 岗位管理
  - 岗位编码唯一，用户-岗位多对多，支持多岗位并行

章节来源
- [backend/bsns/models.py](file://backend/bsns/models.py#L1-L82)
- [backend/user/models.py](file://backend/user/models.py#L1-L62)

## 性能与扩展性考虑
- 查询优化
  - 菜单与部门树形查询建议在parent字段上建立索引，减少递归查询成本
  - 用户-角色、角色-菜单关联查询建议在role_id/menu_id上建立复合索引
- 写入优化
  - 用户-岗位批量写入时，建议使用事务与批量插入，避免重复关联
- 缓存策略
  - 登录成功后可缓存用户权限树，减少数据库压力
- 可扩展性
  - 新增权限粒度（按钮级）可在菜单表增加perms字段基础上扩展
  - 组织架构扩展可通过部门树形结构自然支持

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
- 删除角色失败（被保护）
  - 现象：删除角色时报错或提示“受保护”
  - 原因：存在用户或菜单关联
  - 处理：先清理sys_user_role与sys_role_menu中的关联再删除
- 删除用户失败（被保护）
  - 现象：删除用户时报错
  - 原因：存在角色关联（PROTECT）
  - 处理：先清理sys_user_role中的关联再删除
- 删除菜单失败（存在子菜单）
  - 现象：删除菜单时报错
  - 原因：存在子菜单
  - 处理：先删除子菜单或转移子菜单父级
- 删除部门失败（存在子部门）
  - 现象：删除部门时报错
  - 原因：存在子部门
  - 处理：先删除子部门或转移子部门父级
- 用户重复岗位
  - 现象：新增用户岗位报错
  - 原因：sys_user_post联合唯一约束
  - 处理：检查重复关联并去重

章节来源
- [backend/role/views.py](file://backend/role/views.py#L143-L203)
- [backend/menu/views.py](file://backend/menu/views.py#L134-L149)
- [backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py](file://backend/user/migrations/0003_sysuser_dept_alter_sysuser_avatar_and_more.py#L60-L73)

## 结论
本ER设计以Django模型与迁移脚本为基础，清晰地建立了用户、角色、菜单、部门、岗位之间的多对多与树形自关联关系。通过合理的外键约束与级联规则，既保证了引用完整性，又满足RBAC权限模型与组织架构管理需求。建议在生产环境中补充必要的索引与缓存策略，持续优化查询与写入性能。

[本节为总结性内容，不直接分析具体文件]

## 附录：绘制规范与命名约定

### 绘制规范
- 节点形状
  - 实体：矩形框，标注主键PK、唯一索引UK、普通字段
  - 关联表：矩形框，标注外键FK、唯一约束UNIQUE
- 连线与基数
  - 一对一：两端均为“1”
  - 一对多：一端“1”，另一端“n”
  - 多对多：两端均为“n”
- 约束标注
  - 外键：标注on_delete策略（如SET_NULL、PROTECT、CASCADE）
  - 唯一索引：标注UNIQUE
  - 复合唯一：标注UNIQUE(user, post)
- 说明
  - 树形自关联：使用parent_id或parent字段标注父子关系

### 命名约定
- 表名：小写下划线，如sys_user、sys_role、sys_menu、sys_dept、sys_post
- 字段名：小写下划线，如parent_id、order_num、create_time、update_time
- 关联表：使用“主实体_从实体”命名，如sys_user_role、sys_role_menu、sys_user_post
- 外键：使用“实体_字段”命名，如user_id、role_id、menu_id、post_id、dept_id

[本节为规范性内容，不直接分析具体文件]