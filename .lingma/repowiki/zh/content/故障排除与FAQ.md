# 故障排除与FAQ

<cite>
**本文引用的文件**
- [settings.py](file://backend/mysite/settings.py)
- [requirements.txt](file://backend/requirements.txt)
- [manage.py](file://backend/manage.py)
- [urls.py](file://backend/mysite/urls.py)
- [middleware.py](file://backend/user/middleware.py)
- [views.py（用户模块）](file://backend/user/views.py)
- [views.py（菜单模块）](file://backend/menu/views.py)
- [models.py（用户模型）](file://backend/user/models.py)
- [models.py（菜单模型）](file://backend/menu/models.py)
- [request.js](file://frontend/src/util/request.js)
- [vue.config.js](file://frontend/vue.config.js)
- [.env.example](file://backend/.env.example)
- [start_django.sh](file://scripts/start_django.sh)
- [start_vue.sh](file://scripts/start_vue.sh)
- [setup_mysql.sh](file://scripts/setup_mysql.sh)
- [system_architecture.puml](file://docs/architecture/system_architecture.puml)
- [schema.py](file://backend/mysite/schema.py)
- [verify_admin_login.py](file://docs/tests/verify_admin_login.py)
- [test_models.py](file://backend/tests/unit/test_models.py)
- [README.md](file://README.md)
</cite>

## 目录
1. [引言](#引言)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)
10. [附录](#附录)

## 引言
本文件面向DjangoTest项目的开发者与运维人员，系统性梳理开发与运行过程中的常见问题与排障方法，覆盖环境配置、依赖安装、数据库连接、跨域、认证与权限、GraphQL与REST API、前端代理、日志与错误追踪、性能优化、安全加固以及版本兼容性等方面，并提供调试工具使用建议与社区支持渠道。

## 项目结构
项目采用前后端分离架构：后端基于Django 5.2，提供REST API与GraphQL；前端基于Vue 3，通过Axios发起HTTP请求。文档还包含一键启动脚本、数据库初始化脚本与架构图，便于快速定位问题与复现环境。

```mermaid
graph TB
FE["前端(Vue)"] --> BE["后端(Django)"]
BE --> DB["数据库(MySQL)"]
FE --> Proxy["开发代理(Nginx/浏览器代理)"]
subgraph "后端应用"
U["用户(user)"]
R["角色(role)"]
M["菜单(menu)"]
I["情报(intelligence)"]
L["LLM(llm)"]
B["组织(bsns)"]
end
BE --> U
BE --> R
BE --> M
BE --> I
BE --> L
BE --> B
```

图表来源
- [system_architecture.puml](file://docs/architecture/system_architecture.puml#L1-L112)

章节来源
- [README.md](file://README.md#L47-L84)
- [system_architecture.puml](file://docs/architecture/system_architecture.puml#L1-L112)

## 核心组件
- 后端设置与中间件
  - CORS与跨域：允许凭据、暴露自定义响应头、允许所有来源。
  - 会话Cookie：SameSite=None、Secure=False、HttpOnly=False，配合Session保存策略。
  - JWT认证中间件：对非白名单路径统一校验Authorization头。
- 前端请求封装：Axios实例、请求/响应拦截器、统一头部携带Token。
- GraphQL：Schema基础定义，GraphiQL入口。
- 数据库：默认MySQL，提供初始化脚本与一键启动脚本。

章节来源
- [settings.py](file://backend/mysite/settings.py#L58-L110)
- [settings.py](file://backend/mysite/settings.py#L118-L171)
- [middleware.py](file://backend/user/middleware.py#L1-L40)
- [request.js](file://frontend/src/util/request.js#L1-L33)
- [schema.py](file://backend/mysite/schema.py#L1-L6)

## 架构总览
下图展示前后端交互、路由与数据流的关键节点，有助于定位跨域、认证与接口异常等问题。

```mermaid
sequenceDiagram
participant Browser as "浏览器"
participant FE as "前端Axios"
participant Proxy as "开发代理/后端CORS"
participant Django as "Django中间件/视图"
participant DB as "MySQL数据库"
Browser->>FE : 发起请求(携带Token)
FE->>Proxy : 代理转发至后端
Proxy->>Django : 跨域放行/路由匹配
Django->>Django : JWT中间件校验
Django->>DB : ORM查询/写入
DB-->>Django : 返回数据
Django-->>FE : JSON响应
FE-->>Browser : 展示结果
```

图表来源
- [request.js](file://frontend/src/util/request.js#L1-L33)
- [vue.config.js](file://frontend/vue.config.js#L14-L51)
- [middleware.py](file://backend/user/middleware.py#L1-L40)
- [urls.py](file://backend/mysite/urls.py#L1-L26)
- [settings.py](file://backend/mysite/settings.py#L58-L110)

## 详细组件分析

### 认证与权限中间件
- 白名单路径不校验Token，媒体文件路径也不校验。
- 从请求头读取Authorization进行JWT解码，捕获过期、无效与通用异常并返回明确提示。
- 建议：确保前端请求头携带正确的Token；若频繁出现“Token过期”，检查签发方与有效期配置。

```mermaid
flowchart TD
Start(["进入process_request"]) --> CheckPath["是否在白名单或/media路径?"]
CheckPath --> |是| Allow["放行"]
CheckPath --> |否| GetToken["读取Authorization头"]
GetToken --> HasToken{"是否存在Token?"}
HasToken --> |否| Deny["返回未授权"]
HasToken --> |是| Verify["JWT解码验证"]
Verify --> Expired{"过期?"}
Expired --> |是| RespExpired["返回Token过期提示"]
Expired --> |否| Invalid{"无效/异常?"}
Invalid --> |是| RespInvalid["返回验证失败提示"]
Invalid --> |否| Allow
```

图表来源
- [middleware.py](file://backend/user/middleware.py#L1-L40)

章节来源
- [middleware.py](file://backend/user/middleware.py#L1-L40)

### 用户登录与验证码流程
- 行为验证码：基于鼠标移动、按键次数、停留时间判定真人，生成短期token。
- 图形验证码：生成ID与图片，支持按ID获取图片，带过期清理。
- 登录视图：负责签发JWT，需结合中间件完成鉴权。

```mermaid
sequenceDiagram
participant FE as "前端"
participant UserView as "用户视图"
participant Captcha as "验证码视图"
participant JWT as "JWT中间件"
FE->>Captcha : GET /user/captcha?id=... 或 GET /user/captcha?get_id=1
Captcha-->>FE : 返回验证码ID/图片
FE->>UserView : POST /user/login(携带验证码/行为验证码)
UserView->>JWT : 校验Token(若启用)
JWT-->>UserView : 放行
UserView-->>FE : 返回Token与用户信息
```

图表来源
- [views.py（用户模块）](file://backend/user/views.py#L116-L198)
- [views.py（用户模块）](file://backend/user/views.py#L1-L115)
- [middleware.py](file://backend/user/middleware.py#L1-L40)

章节来源
- [views.py（用户模块）](file://backend/user/views.py#L1-L115)
- [views.py（用户模块）](file://backend/user/views.py#L116-L198)

### 菜单管理与树形结构
- 支持树形菜单与平铺列表两种返回形式，按查询参数切换。
- 删除菜单前检查是否存在子菜单，避免破坏层级关系。

```mermaid
flowchart TD
Req["请求菜单树/列表"] --> HasQuery{"是否带查询参数?"}
HasQuery --> |是| Flat["返回平铺列表"]
HasQuery --> |否| Build["遍历构建父子关系"]
Build --> Tree["返回树形结构"]
DelReq["删除菜单"] --> CheckChild{"是否存在子菜单?"}
CheckChild --> |是| Err["返回错误: 存在子菜单"]
CheckChild --> |否| DoDel["删除并返回成功"]
```

图表来源
- [views.py（菜单模块）](file://backend/menu/views.py#L1-L149)

章节来源
- [views.py（菜单模块）](file://backend/menu/views.py#L1-L149)

### GraphQL与Schema
- 当前Schema仅提供基础查询入口，GraphiQL可在后端开启。
- 建议：在各应用内完善Query/Mutation，结合权限中间件统一鉴权。

章节来源
- [schema.py](file://backend/mysite/schema.py#L1-L6)
- [urls.py](file://backend/mysite/urls.py#L1-L26)

### 前端请求与代理
- Axios实例统一设置基础URL与超时；请求拦截器从sessionStorage读取Token并注入请求头。
- Vue开发服务器配置了多条API路径代理，确保跨域请求转发到后端。

```mermaid
sequenceDiagram
participant FE as "前端组件"
participant Axios as "Axios实例"
participant Proxy as "Vue代理"
participant Django as "Django路由"
FE->>Axios : 调用get/post/del
Axios->>Axios : 注入Authorization头
Axios->>Proxy : 发送请求
Proxy->>Django : 代理转发
Django-->>Proxy : 返回响应
Proxy-->>Axios : 透传响应
Axios-->>FE : Promise.resolve
```

图表来源
- [request.js](file://frontend/src/util/request.js#L1-L33)
- [vue.config.js](file://frontend/vue.config.js#L14-L51)

章节来源
- [request.js](file://frontend/src/util/request.js#L1-L33)
- [vue.config.js](file://frontend/vue.config.js#L14-L51)

## 依赖分析
- 后端依赖：Django、DRF、Graphene-Django、JWT、CORS、mysqlclient、python-decouple等。
- 前端依赖：Vue 3、Element Plus、Axios、Vue Router、Vuex、Webpack等。
- 一键启动脚本：自动检测环境、安装依赖、执行迁移并启动服务。

```mermaid
graph LR
Django["Django 5.2"] --> DRF["Django REST Framework"]
Django --> CORS["django-cors-headers"]
Django --> JWT["PyJWT / djangorestframework-simplejwt"]
Django --> GQL["graphene-django"]
Django --> DB["mysqlclient"]
FE["Vue 3"] --> Axios["Axios"]
FE --> Router["Vue Router"]
FE --> Store["Vuex"]
```

图表来源
- [requirements.txt](file://backend/requirements.txt#L1-L31)
- [vue.config.js](file://frontend/vue.config.js#L1-L102)

章节来源
- [requirements.txt](file://backend/requirements.txt#L1-L31)
- [start_django.sh](file://scripts/start_django.sh#L1-L39)
- [start_vue.sh](file://scripts/start_vue.sh#L1-L25)

## 性能考虑
- 数据库查询优化
  - 使用select_related/many_to_one与prefetch_related减少N+1查询。
  - 对高频查询建立索引，避免全表扫描。
  - 合理分页与限制返回字段，避免一次性加载过多数据。
- 前端渲染优化
  - 组件懒加载与路由级分割，减少首屏体积。
  - 使用虚拟滚动处理长列表。
  - 缓存静态资源与CDN加速。
- 缓存策略
  - 对只读数据使用Redis/本地缓存，设置合理TTL。
  - 对热点接口使用HTTP缓存头或网关缓存。
- 并发与异步
  - 异步任务使用Celery队列处理耗时任务。
  - 控制并发数，避免数据库与外部接口抖动。

## 故障排除指南

### 环境配置问题
- Python版本与虚拟环境
  - 确保使用推荐Python版本；建议使用venv隔离依赖。
  - 若pip安装失败，尝试升级pip并更换源。
- Node.js与npm
  - 清理npm缓存、删除node_modules后重装依赖。
  - 若端口冲突，查找并终止占用进程。
- 环境变量
  - 复制.env.example为实际.env，设置SECRET_KEY、DEBUG、QWEN_*等必要项。

章节来源
- [README.md](file://README.md#L88-L128)
- [start_django.sh](file://scripts/start_django.sh#L1-L39)
- [start_vue.sh](file://scripts/start_vue.sh#L1-L25)
- [.env.example](file://backend/.env.example#L1-L10)

### 依赖安装问题
- Python依赖
  - 使用requirements.txt安装；如mysqlclient安装失败，参考平台文档安装MySQL开发库后再试。
- Node.js依赖
  - npm install失败时，清理缓存并重装；检查网络与镜像源。
- 一键脚本
  - start_django.sh与start_vue.sh会自动安装依赖并启动服务，便于快速复现问题。

章节来源
- [requirements.txt](file://backend/requirements.txt#L1-L31)
- [start_django.sh](file://scripts/start_django.sh#L1-L39)
- [start_vue.sh](file://scripts/start_vue.sh#L1-L25)

### 数据库连接问题
- 连接失败
  - 检查MySQL服务状态与端口；确认数据库名、用户名、密码与主机配置一致。
  - 使用脚本setup_mysql.sh进行初始化与连接测试。
- 迁移与初始化
  - 执行migrate前确保数据库存在且可连接；必要时导入初始数据SQL。
- 配置位置
  - 数据库配置位于settings.py的DATABASES段落。

章节来源
- [setup_mysql.sh](file://scripts/setup_mysql.sh#L1-L35)
- [settings.py](file://backend/mysite/settings.py#L118-L171)
- [README.md](file://README.md#L112-L128)

### 跨域问题
- 后端CORS
  - CORS_ORIGIN_ALLOW_ALL=True、CORS_ALLOW_CREDENTIALS=True、CORS_ALLOW_METHODS与CORS_EXPOSE_HEADERS已配置。
  - 会话Cookie相关设置需注意SameSite/Secure策略。
- 前端代理
  - vue.config.js配置了/user、/role、/menu、/intelligence、/llm、/media、/api、/graphql等路径代理。
- 建议
  - 前后端均需处于同一域或正确配置CORS；开发阶段可保持宽松配置，生产环境收紧。

章节来源
- [settings.py](file://backend/mysite/settings.py#L58-L110)
- [vue.config.js](file://frontend/vue.config.js#L14-L51)
- [README.md](file://README.md#L191-L209)

### 认证与权限问题
- Token缺失或过期
  - 前端请求拦截器需注入Authorization头；若提示过期，请重新登录获取新Token。
- 中间件白名单
  - 登录、验证码等接口应加入白名单，避免被JWT中间件拦截。
- JWT配置
  - 确认JWT库版本与签名算法一致；检查密钥与过期时间。

章节来源
- [middleware.py](file://backend/user/middleware.py#L1-L40)
- [request.js](file://frontend/src/util/request.js#L1-L33)
- [views.py（用户模块）](file://backend/user/views.py#L1-L115)

### GraphQL与REST API问题
- GraphQL入口
  - /graphql与/graphql/均可访问GraphiQL；如无法打开，检查路由与中间件顺序。
- 响应格式
  - 登录与业务接口应返回统一的code/message/data结构，便于前端与自动化脚本解析。
- 自动化验证
  - verify_admin_login.py可验证登录流程、Token有效性与错误处理。

章节来源
- [urls.py](file://backend/mysite/urls.py#L1-L26)
- [schema.py](file://backend/mysite/schema.py#L1-L6)
- [verify_admin_login.py](file://docs/tests/verify_admin_login.py#L132-L268)

### 日志分析与错误追踪
- 后端日志
  - 使用Django日志配置输出异常堆栈；结合中间件打印信息定位请求链路。
- 前端日志
  - 控制台输出错误信息与响应结构；结合拦截器记录请求详情。
- 自动化脚本
  - verify_admin_login.py对连接错误、超时、响应格式异常等情况给出具体建议。

章节来源
- [middleware.py](file://backend/user/middleware.py#L1-L40)
- [request.js](file://frontend/src/util/request.js#L1-L33)
- [verify_admin_login.py](file://docs/tests/verify_admin_login.py#L132-L268)

### 性能分析与优化
- 接口耗时
  - 使用浏览器性能面板与后端日志分析慢查询；对热点接口增加缓存。
- 数据库压力
  - 优化查询语句、添加索引、拆分读写库或引入连接池。
- 前端渲染
  - 减少不必要的重渲染、使用计算属性与缓存；对大数据量使用分页与懒加载。

### 安全问题排查与修复
- 权限漏洞
  - 确保所有受保护接口均经过JWT中间件校验；白名单严格控制。
- SQL注入
  - 使用ORM与参数化查询，避免原生SQL拼接；对输入进行严格校验与过滤。
- XSS与CSRF
  - 启用Django内置CSRF保护（当前中间件注释了CSRF中间件，建议按需恢复）；对输出内容进行HTML转义。
- 传输安全
  - 生产环境启用HTTPS与安全Cookie标志位；限制CORS范围。

章节来源
- [settings.py](file://backend/mysite/settings.py#L58-L110)
- [middleware.py](file://backend/user/middleware.py#L1-L40)

### 版本兼容性问题
- Python/Django
  - 确保Python版本满足要求；升级Django后检查中间件与路由兼容性。
- Node.js/Vue
  - 保持Vue CLI与依赖版本稳定；升级时逐项验证代理与构建配置。
- 数据库
  - MySQL版本升级后检查字符集与排序规则；迁移前做好备份。

章节来源
- [README.md](file://README.md#L20-L37)
- [requirements.txt](file://backend/requirements.txt#L1-L31)

### 调试工具使用
- 浏览器开发者工具
  - Network查看请求/响应头、状态码与耗时；Console查看错误与警告。
- Python调试器
  - 在视图或中间件关键位置设置断点，逐步跟踪请求链路。
- 网络抓包
  - 使用Wireshark或Charles抓取HTTP/HTTPS流量，定位跨域与代理问题。

### 社区支持与问题反馈
- 优先查阅本仓库的README与故障排除章节。
- 通过Issues提交问题，附带环境信息、错误日志与复现步骤。

章节来源
- [README.md](file://README.md#L462-L485)

## 结论
通过统一的CORS配置、JWT中间件、Axios拦截器与完善的启动脚本，DjangoTest项目在开发阶段具备较好的可维护性与可排障性。建议在生产环境收紧CORS与Cookie策略、恢复CSRF保护、完善日志与监控，并持续进行性能与安全评估。

## 附录

### 常用端点与默认账号
- 默认登录账号：用户名admin，密码123456（生产环境务必修改）。
- GraphQL入口：/graphql与/graphql/。
- 前端访问：http://localhost:8080；后端API：http://127.0.0.1:8000。

章节来源
- [README.md](file://README.md#L143-L162)
- [urls.py](file://backend/mysite/urls.py#L1-L26)