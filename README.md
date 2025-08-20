# 🌟 Django + Vue.js 管理系统

一个现代化的前后端分离管理系统，采用Django 5.2作为后端API服务，Vue 3作为前端界面框架。

## 📋 项目简介

本项目是一个企业级管理系统，实现了用户管理、角色管理、菜单管理等核心功能。采用前后端分离架构，支持RESTful API和GraphQL双重接口，具备完整的权限控制体系。

### 🎯 核心功能

- **用户管理**: 用户信息维护、状态管理、权限分配
- **角色管理**: 角色定义、权限绑定、角色分配  
- **菜单管理**: 系统菜单配置、权限控制、动态路由
- **权限系统**: 基于RBAC的细粒度权限控制
- **认证授权**: JWT Token认证，安全可靠
- **数据接口**: 同时支持REST API和GraphQL

## 🏗️ 技术架构

### 后端技术栈
- **框架**: Django 5.2
- **数据库**: MySQL 8.0
- **API框架**: Django REST Framework
- **GraphQL**: Graphene-Django
- **认证**: JWT (PyJWT + django-rest-framework-jwt)
- **跨域**: django-cors-headers
- **Python版本**: 3.13.3

### 前端技术栈
- **框架**: Vue 3.2.13
- **UI组件**: Element Plus 2.2.6
- **路由**: Vue Router 4.0.3
- **状态管理**: Vuex 4.0.0
- **HTTP客户端**: Axios 1.7.2
- **构建工具**: Vue CLI 5.0
- **Node.js版本**: v23.11.0

### 数据库设计
- **主数据库**: unicom
- **核心表结构**:
  - `sys_user`: 系统用户表
  - `sys_role`: 系统角色表  
  - `sys_menu`: 系统菜单表
  - `sys_user_role`: 用户角色关联表
  - `sys_role_menu`: 角色菜单关联表

## 📁 项目结构

```
DjangoTest_20250820/
├── mysite/                          # Django后端项目
│   ├── manage.py                   # Django管理命令
│   ├── requirements.txt            # Python依赖清单
│   ├── mysite/                     # 项目配置包
│   │   ├── settings.py            # 项目设置
│   │   ├── urls.py                # 主路由配置
│   │   ├── schema.py              # GraphQL Schema
│   │   └── wsgi.py                # WSGI配置
│   ├── user/                       # 用户管理应用
│   │   ├── models.py              # 用户模型
│   │   ├── views.py               # 用户视图
│   │   ├── urls.py                # 用户路由
│   │   ├── middleware.py          # JWT认证中间件
│   │   ├── test_login.py          # 登录功能单元测试
│   │   └── migrations/            # 数据库迁移文件
│   ├── role/                       # 角色管理应用
│   │   ├── models.py              # 角色模型
│   │   ├── views.py               # 角色视图
│   │   └── migrations/            # 数据库迁移文件
│   ├── menu/                       # 菜单管理应用
│   │   ├── models.py              # 菜单模型
│   │   ├── views.py               # 菜单视图
│   │   └── migrations/            # 数据库迁移文件
│   └── templates/                  # 模板文件
├── python222_vue3_admin3/           # Vue前端项目
│   ├── package.json               # npm依赖配置
│   ├── vue.config.js              # Vue项目配置
│   ├── public/                    # 静态资源
│   └── src/                       # 源代码
│       ├── components/            # 通用组件
│       ├── views/                 # 页面组件
│       │   ├── sys/              # 系统管理页面
│       │   │   ├── user/         # 用户管理
│       │   │   ├── role/         # 角色管理
│       │   │   └── menu/         # 菜单管理
│       │   ├── bsns/             # 业务管理页面
│       │   └── userCenter/       # 个人中心
│       ├── router/                # 路由配置
│       ├── store/                 # Vuex状态管理
│       ├── util/                  # 工具函数
│       └── layout/                # 布局组件
├── landing_page/                    # 项目介绍页面
├── unicom_database_setup.sql       # 数据库初始化脚本
├── sql_formatted.sql              # 格式化SQL脚本
├── verify_admin_login.py          # 管理员账号验证脚本
└── 项目启动指南.md                 # 原始启动指南
```

## 🚀 快速开始

### 环境要求

- **Python**: 3.13.3+
- **Node.js**: v23.11.0+
- **MySQL**: 8.0+
- **操作系统**: macOS/Linux (推荐)

### 1. 克隆项目

```bash
git clone <repository-url>
cd DjangoTest_20250820
```

### 2. 后端环境搭建

```bash
# 进入Django项目目录
cd mysite

# 创建虚拟环境 (推荐)
python3 -m venv venv
source venv/bin/activate  # Linux/macOS

# 安装Python依赖
pip install -r requirements.txt

# 配置数据库 (MySQL)
# 1. 创建数据库
mysql -u root -p
CREATE DATABASE unicom CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# 2. 导入初始数据（包含默认管理员账号）
mysql -u root -p unicom < ../unicom_database_setup.sql

# 执行数据库迁移
python manage.py migrate

# 启动Django开发服务器
python manage.py runserver 127.0.0.1:8000
```

### 3. 前端环境搭建

```bash
# 新开终端，进入Vue项目目录
cd python222_vue3_admin3

# 安装Node.js依赖
npm install

# 启动Vue开发服务器
npm run serve
```

### 4. 访问应用

- **前端界面**: http://localhost:8080
- **后端API**: http://127.0.0.1:8000
- **GraphQL接口**: http://127.0.0.1:8000/graphql
- **API文档**: http://127.0.0.1:8000/api/docs/ (如果配置了)

### 5. 默认登录账号

系统提供以下默认账号用于快速体验：

**超级管理员账号**:
- 用户名: `admin`
- 密码: `123456`
- 权限: 拥有系统所有功能权限

> 🎉 **快速体验**: 服务启动后，可使用超级管理员账号 `admin`/`123456` 登录系统。

> ⚠️ **安全提醒**: 生产环境中请务必修改默认密码！

## ⚙️ 配置说明

### 数据库配置

编辑 `mysite/mysite/settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'unicom',           # 数据库名
        'USER': 'root',            # 用户名
        'PASSWORD': '123456',       # 密码
        'HOST': 'localhost',        # 主机地址
        'PORT': '3306',            # 端口
    }
}
```

### CORS跨域配置

已在settings.py中配置CORS允许跨域请求：

```python
CORS_ORIGIN_ALLOW_ALL = True
CORS_ALLOW_CREDENTIALS = True
```

### 前端代理配置

Vue项目已配置API代理 (`vue.config.js`):

```javascript
devServer: {
    proxy: {
        '/api': {
            target: 'http://127.0.0.1:8000',
            changeOrigin: true,
            pathRewrite: { '^/api': '' }
        },
        '/graphql': {
            target: 'http://127.0.0.1:8000',
            changeOrigin: true
        }
    }
}
```

## 🔐 认证与权限

### JWT认证机制

系统采用JWT Token进行用户认证：

1. 用户登录获取Token
2. 前端在请求头中携带Token
3. 后端中间件验证Token有效性
4. 基于用户角色进行权限控制

### 权限体系

- **用户 (User)** ← 多对多 → **角色 (Role)** ← 多对多 → **菜单 (Menu)**
- 支持细粒度的权限控制
- 动态菜单根据用户权限生成

## 🛠️ 开发指南

### 后端开发

1. **添加新应用**:
```bash
cd mysite
python manage.py startapp your_app_name
```

2. **数据库操作**:
```bash
# 生成迁移文件
python manage.py makemigrations

# 执行迁移
python manage.py migrate

# 创建超级用户
python manage.py createsuperuser
```

3. **API开发规范**:
- 使用Django REST Framework开发RESTful API
- 遵循RESTful设计原则
- 统一的响应格式和错误处理

### 前端开发

1. **组件开发**:
- 使用Element Plus组件库
- 组件放置在 `src/components/` 目录
- 页面组件放置在 `src/views/` 目录

2. **路由配置**:
- 在 `src/router/index.js` 中配置路由
- 支持嵌套路由和动态路由

3. **状态管理**:
- 使用Vuex管理全局状态
- 模块化管理不同业务的状态

## 🧪 测试

### 后端测试

```bash
# 运行Django测试
cd mysite
python manage.py test

# 运行特定应用测试
python manage.py test user
python manage.py test role
python manage.py test menu

# 运行登录功能测试
python manage.py test user.test_login
```

### 管理员账号验证

我们提供了专门的验证脚本来测试超级管理员账号：

```bash
# 运行管理员登录验证脚本
python3 verify_admin_login.py
```

该脚本会自动检查：
- Django服务器可用性
- 管理员账号登录功能
- Token生成和验证
- 错误处理机制

**验证成功示例**:
```
✅ 验证结果: 登录成功
📝 消息: 管理员账号登录成功！
👤 用户信息:
   用户名: admin
   邮箱: admin@example.com
   状态: 正常
🔑 访问令牌: eyJ0eXAiOiJKV1QiLCJhbGci...
```

### 前端测试

```bash
# 运行Vue测试 (如果配置了)
cd python222_vue3_admin3
npm run test
```

## 📦 部署

### 生产环境部署

1. **后端部署**:
```bash
# 收集静态文件
python manage.py collectstatic

# 使用Gunicorn启动
pip install gunicorn
gunicorn mysite.wsgi:application
```

2. **前端部署**:
```bash
# 构建生产版本
npm run build

# 部署到Web服务器 (Nginx等)
```

3. **数据库配置**:
- 生产环境建议使用独立的MySQL服务器
- 配置数据库连接池
- 定期备份数据库

## 🐛 故障排除

### 常见问题

1. **MySQL连接失败**:
```bash
# 检查MySQL服务状态
brew services list | grep mysql
brew services start mysql
```

2. **端口被占用**:
```bash
# 查找占用进程
lsof -i :8000  # Django
lsof -i :8080  # Vue

# 终止进程
kill -9 <PID>
```

3. **依赖安装失败**:
```bash
# Python依赖问题
pip install --upgrade pip
pip install -r requirements.txt

# Node.js依赖问题
npm cache clean --force
rm -rf node_modules
npm install
```

4. **CORS跨域错误**:
- 检查Django的CORS配置
- 检查Vue的代理配置
- 确认前后端服务都正常启动

## 📚 API文档

### REST API端点

- `POST /api/auth/login/` - 用户登录
- `GET /api/users/` - 获取用户列表
- `POST /api/users/` - 创建用户
- `PUT /api/users/{id}/` - 更新用户
- `DELETE /api/users/{id}/` - 删除用户
- `GET /api/roles/` - 获取角色列表
- `GET /api/menus/` - 获取菜单列表

#### 登录API示例

```bash
# 使用超级管理员账号登录
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "123456"
  }'
```

**响应示例**:
```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "user": {
      "id": 1,
      "username": "admin",
      "email": "admin@example.com",
      "roles": ["超级管理员"]
    }
  }
}
```

### GraphQL查询示例

```graphql
query {
  users {
    id
    username
    email
    roles {
      name
      code
    }
  }
}
```

## 🤝 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 👥 开发团队

- **后端开发**: Django + MySQL + GraphQL
- **前端开发**: Vue.js + Element Plus
- **数据库设计**: MySQL + 权限体系设计

## 📞 技术支持

如遇到技术问题，请：

1. 查看本文档的故障排除部分
2. 检查项目Issues
3. 创建新的Issue描述问题

---

## 📝 更新日志

### v1.0.0 (2025-01-20)
- ✨ 初始版本发布
- ✨ 实现用户管理功能
- ✨ 实现角色管理功能  
- ✨ 实现菜单管理功能
- ✨ 集成JWT认证
- ✨ 支持GraphQL接口
- ✨ 完善前端UI界面

---

**🎉 感谢使用本项目！**