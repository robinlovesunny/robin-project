# RBAC权限控制

<cite>
**本文档引用文件**   
- [SysUserRole](file://backend/role/models.py)
- [SysRoleMenu](file://backend/menu/models.py)
- [LoginView](file://backend/user/views.py)
- [buildTreeMenu](file://backend/user/views.py)
- [menuDialog.vue](file://frontend/src/views/sys/role/components/menuDialog.vue)
- [login.vue](file://frontend/src/views/login.vue)
- [request.js](file://frontend/src/util/request.js)
</cite>

## 目录
1. [引言](#引言)
2. [RBAC数据模型](#rbac数据模型)
3. [用户-角色-菜单权限映射](#用户-角色-菜单权限映射)
4. [登录流程与权限获取](#登录流程与权限获取)
5. [菜单树构建机制](#菜单树构建机制)
6. [前端动态渲染](#前端动态渲染)
7. [权限变更与实时生效](#权限变更与实时生效)
8. [API调用示例](#api调用示例)
9. [常见问题排查](#常见问题排查)
10. [总结](#总结)

## 引言
本系统采用基于角色的访问控制（RBAC）模型，通过用户-角色-菜单三层权限映射机制实现精细化的权限管理。系统通过`SysUserRole`和`SysRoleMenu`两个关联表建立用户与角色、角色与菜单之间的多对多关系，实现灵活的权限分配。用户登录后，系统通过SQL查询获取其角色所关联的菜单权限，并动态构建菜单树在前端渲染，确保用户只能访问其被授权的功能模块。

## RBAC数据模型
系统权限控制的核心数据模型包括用户、角色和菜单三个实体，通过两个关联表建立多对多关系。

```mermaid
erDiagram
SysUser ||--o{ SysUserRole : "拥有"
SysRole ||--o{ SysUserRole : "被分配给"
SysRole ||--o{ SysRoleMenu : "拥有"
SysMenu ||--o{ SysRoleMenu : "被分配给"
SysUser {
int id PK
string username
string password
string status
}
SysRole {
int id PK
string name
string code
}
SysMenu {
int id PK
string name
string path
int parent_id
int order_num
string menu_type
}
SysUserRole {
int id PK
int user_id FK
int role_id FK
}
SysRoleMenu {
int id PK
int role_id FK
int menu_id FK
}
```

**数据模型说明**
- `SysUser`：用户表，存储用户基本信息
- `SysRole`：角色表，存储角色信息及权限标识
- `SysMenu`：菜单表，存储系统菜单结构
- `SysUserRole`：用户角色关联表，通过外键关联用户与角色
- `SysRoleMenu`：角色菜单关联表，通过外键关联角色与菜单

**Diagram sources**
- [backend/role/models.py](file://backend/role/models.py#L31-L39)
- [backend/menu/models.py](file://backend/menu/models.py#L53-L67)
- [backend/user/models.py](file://backend/user/models.py#L36-L45)

## 用户-角色-菜单权限映射
系统通过两个关联表实现用户-角色-菜单的权限映射关系，形成完整的权限链路。

### SysUserRole表
`SysUserRole`表通过外键关联用户与角色，实现用户与角色的多对多关系。

```mermaid
classDiagram
class SysUser {
+int id
+string username
+string password
+string status
}
class SysRole {
+int id
+string name
+string code
}
class SysUserRole {
+int id
+int user_id
+int role_id
}
SysUser "1" --> "0..*" SysUserRole : "拥有"
SysRole "1" --> "0..*" SysUserRole : "被分配给"
```

**字段说明**
- `id`：主键
- `user`：外键，关联`SysUser`表
- `role`：外键，关联`SysRole`表

**Diagram sources**
- [backend/role/models.py](file://backend/role/models.py#L31-L39)

### SysRoleMenu表
`SysRoleMenu`表通过外键关联角色与菜单，实现角色与菜单的多对多关系。

```mermaid
classDiagram
class SysRole {
+int id
+string name
+string code
}
class SysMenu {
+int id
+string name
+string path
+int parent_id
+int order_num
+string menu_type
}
class SysRoleMenu {
+int id
+int role_id
+int menu_id
}
SysRole "1" --> "0..*" SysRoleMenu : "拥有"
SysMenu "1" --> "0..*" SysRoleMenu : "被分配给"
```

**字段说明**
- `id`：主键
- `role`：外键，关联`SysRole`表
- `menu`：外键，关联`SysMenu`表

**Diagram sources**
- [backend/menu/models.py](file://backend/menu/models.py#L53-L67)

## 登录流程与权限获取
用户登录后，系统通过一系列步骤获取其权限菜单，确保安全访问。

```mermaid
sequenceDiagram
participant 前端 as 前端
participant LoginView as LoginView
participant SysUserRole as SysUserRole
participant SysRoleMenu as SysRoleMenu
前端->>LoginView : 发送登录请求
LoginView->>SysUserRole : 查询用户角色
SysUserRole-->>LoginView : 返回角色列表
loop 遍历每个角色
LoginView->>SysRoleMenu : 查询角色菜单
SysRoleMenu-->>LoginView : 返回菜单列表
end
LoginView->>LoginView : 合并去重菜单
LoginView->>LoginView : 构建菜单树
LoginView-->>前端 : 返回菜单树和JWT令牌
```

**流程说明**
1. 用户提交登录请求，包含用户名、密码和行为验证token
2. 系统验证用户凭证和行为验证token
3. 通过`SysUserRole`表查询用户的所有角色
4. 遍历每个角色，通过`SysRoleMenu`表查询其关联的菜单
5. 合并所有菜单并去重
6. 按照`order_num`排序
7. 调用`buildTreeMenu`方法构建树形结构
8. 返回包含菜单树和JWT令牌的响应

**Section sources**
- [backend/user/views.py](file://backend/user/views.py#L237-L322)

## 菜单树构建机制
系统通过`buildTreeMenu`方法将扁平的菜单列表转换为树形结构，便于前端渲染。

```mermaid
flowchart TD
Start([开始]) --> Input["输入扁平菜单列表"]
Input --> Loop1["遍历每个菜单项"]
Loop1 --> FindChildren["寻找子节点"]
FindChildren --> CheckParent["判断是否为父节点"]
CheckParent --> |是| AddToRoot["添加到根节点列表"]
CheckParent --> |否| Continue["继续"]
Loop1 --> |完成| Sort["按order_num排序"]
Sort --> Output["输出树形结构"]
Output --> End([结束])
style Start fill:#4CAF50,stroke:#388E3C
style End fill:#4CAF50,stroke:#388E3C
style Input fill:#2196F3,stroke:#1976D2
style Output fill:#2196F3,stroke:#1976D2
```

**buildTreeMenu方法逻辑**
1. 遍历菜单列表中的每个菜单项
2. 再次遍历菜单列表，寻找当前菜单的子节点（`parent_id`等于当前菜单`id`）
3. 如果找到子节点，将其添加到当前菜单的`children`属性中
4. 判断当前菜单是否为根节点（`parent_id`为0）
5. 如果是根节点，将其添加到结果列表中
6. 返回构建好的菜单树

```python
def buildTreeMenu(self, sysMenuList):
    resultMenuList = list()
    for menu in sysMenuList:
        # 寻找子节点
        for e in sysMenuList:
            if e.parent_id == menu.id:
                if not hasattr(menu, "children"):
                    menu.children = list()
                menu.children.append(e)
        # 判断父节点，添加到集合
        if menu.parent_id == 0:
            resultMenuList.append(menu)
    return resultMenuList
```

**Section sources**
- [backend/user/views.py](file://backend/user/views.py#L212-L235)

## 前端动态渲染
前端接收到菜单树后，通过Vue组件动态渲染侧边栏菜单。

```mermaid
graph TB
A[登录成功] --> B[存储菜单树]
B --> C[路由守卫]
C --> D{是否有权限?}
D --> |是| E[渲染菜单]
D --> |否| F[跳转403]
E --> G[点击菜单]
G --> H[路由跳转]
H --> I[加载组件]
style A fill:#4CAF50,stroke:#388E3C
style F fill:#F44336,stroke:#D32F2F
style I fill:#4CAF50,stroke:#388E3C
```

**前端处理流程**
1. 登录成功后，将菜单树存储在`sessionStorage`中
2. 通过路由守卫检查用户权限
3. 根据菜单树动态生成侧边栏
4. 用户点击菜单项时进行路由跳转
5. 加载对应组件

```javascript
// 登录成功后存储菜单
window.sessionStorage.setItem("menuList", JSON.stringify(data.menuList))

// 路由配置
const routes = [
  {
    path: '/sys/user',
    name: '用户管理',
    component: () => import('../views/sys/user/index.vue')
  },
  {
    path: '/sys/role',
    name: '角色管理',
    component: () => import('../views/sys/role/index.vue')
  }
]
```

**Section sources**
- [frontend/src/views/login.vue](file://frontend/src/views/login.vue#L226)
- [frontend/src/router/index.js](file://frontend/src/router/index.js#L4-L56)

## 权限变更与实时生效
系统支持动态修改角色权限，变更后立即生效，无需重启服务。

### 权限分配流程
```mermaid
sequenceDiagram
participant 前端 as 前端
participant menuDialog as menuDialog
participant RoleGrantView as RoleGrantView
前端->>menuDialog : 打开权限分配对话框
menuDialog->>RoleGrantView : 获取角色现有权限
RoleGrantView-->>menuDialog : 返回菜单ID列表
menuDialog->>前端 : 显示已选权限
前端->>menuDialog : 修改权限选择
menuDialog->>RoleGrantView : 提交新权限
RoleGrantView->>SysRoleMenu : 删除旧权限
RoleGrantView->>SysRoleMenu : 添加新权限
RoleGrantView-->>前端 : 返回成功响应
```

**权限变更步骤**
1. 管理员在角色管理页面点击"分配权限"
2. 系统通过`role/menus`接口获取角色当前权限
3. 在树形控件中显示已授权菜单
4. 管理员修改权限选择
5. 提交时，后端`RoleGrantView`先删除该角色所有旧权限
6. 再插入新的权限记录
7. 下次用户登录时获取更新后的权限

**Section sources**
- [backend/role/views.py](file://backend/role/views.py#L280-L321)
- [frontend/src/views/sys/role/components/menuDialog.vue](file://frontend/src/views/sys/role/components/menuDialog.vue#L105-L117)

## API调用示例
以下是扩展角色权限的API调用示例。

### 分配角色菜单权限
```http
POST /role/grant HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "id": 2,
  "menuIds": [1, 2, 3, 4, 5]
}
```

**请求参数**
- `id`：角色ID
- `menuIds`：菜单ID数组

**响应示例**
```json
{
  "code": 200,
  "message": "权限分配成功"
}
```

### 获取角色菜单权限
```http
GET /role/menus?id=2 HTTP/1.1
Host: localhost:8000
```

**响应示例**
```json
{
  "code": 200,
  "menuIdList": [1, 2, 3, 4, 5]
}
```

**Section sources**
- [backend/role/views.py](file://backend/role/views.py#L280-L321)
- [backend/role/views.py](file://backend/role/views.py#L237-L277)

## 常见问题排查
以下是常见权限问题的排查方法。

### 问题1：用户登录后看不到菜单
**可能原因**
- 用户未分配角色
- 角色未分配菜单权限
- 菜单状态异常

**排查步骤**
1. 检查`SysUserRole`表中是否存在该用户的角色关联记录
2. 检查`SysRoleMenu`表中该角色是否有菜单权限
3. 检查`SysMenu`表中菜单的`menu_type`是否正确

**SQL查询示例**
```sql
-- 检查用户角色
SELECT * FROM sys_user_role WHERE user_id = 1;

-- 检查角色菜单
SELECT * FROM sys_role_menu WHERE role_id = 2;

-- 检查菜单状态
SELECT * FROM sys_menu WHERE id IN (1,2,3);
```

### 问题2：权限变更后未生效
**可能原因**
- 浏览器缓存了旧的菜单数据
- JWT令牌未过期，仍使用旧的权限信息

**解决方案**
1. 清除浏览器`sessionStorage`中的`menuList`
2. 重新登录获取新的JWT令牌
3. 检查后端是否正确更新了`SysRoleMenu`表

### 问题3：菜单显示顺序错乱
**可能原因**
- `order_num`字段未正确设置
- 菜单排序逻辑异常

**解决方案**
1. 检查`SysMenu`表中`order_num`字段的值
2. 确保在构建菜单树前已按`order_num`排序

**Section sources**
- [backend/user/views.py](file://backend/user/views.py#L309)
- [backend/menu/models.py](file://backend/menu/models.py#L15)

## 总结
本RBAC权限控制系统通过`SysUserRole`和`SysRoleMenu`两个关联表实现了灵活的用户-角色-菜单权限映射。系统在用户登录时通过SQL查询获取其权限，并通过`buildTreeMenu`方法构建树形菜单结构，在前端动态渲染。权限变更通过删除旧权限并插入新权限的方式实现，确保变更立即生效。整个系统设计合理，权限控制精细，能够满足复杂的权限管理需求。