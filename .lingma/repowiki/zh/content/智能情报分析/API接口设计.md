# API接口设计

<cite>
**本文引用的文件**
- [backend/intelligence/views.py](file://backend/intelligence/views.py)
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py)
- [backend/intelligence/serializers.py](file://backend/intelligence/serializers.py)
- [backend/intelligence/models.py](file://backend/intelligence/models.py)
- [backend/intelligence/migrations/0001_initial.py](file://backend/intelligence/migrations/0001_initial.py)
- [backend/intelligence/migrations/0002_swebenchleaderboard.py](file://backend/intelligence/migrations/0002_swebenchleaderboard.py)
- [backend/intelligence/management/commands/sync_trustmrr.py](file://backend/intelligence/management/commands/sync_trustmrr.py)
- [backend/mysite/urls.py](file://backend/mysite/urls.py)
- [backend/mysite/settings.py](file://backend/mysite/settings.py)
- [backend/user/middleware.py](file://backend/user/middleware.py)
- [frontend/src/util/request.js](file://frontend/src/util/request.js)
- [frontend/src/views/intelligence/RankingList.vue](file://frontend/src/views/intelligence/RankingList.vue)
- [frontend/src/views/intelligence/HotAppTracking.vue](file://frontend/src/views/intelligence/HotAppTracking.vue)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考量](#性能考量)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件面向“智能情报分析”模块，系统化梳理APP排行榜与编码大模型榜单的RESTful API设计与实现，覆盖HTTP方法、URL模式、请求参数、响应格式、视图函数逻辑、序列化器使用、认证与授权、错误处理与异常响应、以及API版本管理与向后兼容性建议。同时提供基于curl、JavaScript fetch、Python requests的完整调用示例指引，帮助前后端协作与集成。

## 项目结构
- 后端采用Django + Django REST Framework，模块化组织在backend目录下，情报分析相关代码集中在intelligence子应用。
- URL入口由mysite/urls.py聚合，intelligence子应用通过include引入其内部路由。
- 前端使用Vue 3 + Element Plus，通过统一的axios封装发起请求。

```mermaid
graph TB
subgraph "后端"
A["mysite/urls.py<br/>聚合路由"]
B["intelligence/urls.py<br/>注册路由"]
C["intelligence/views.py<br/>视图与动作"]
D["intelligence/serializers.py<br/>序列化器"]
E["intelligence/models.py<br/>数据模型"]
F["intelligence/management/commands/sync_trustmrr.py<br/>数据同步命令"]
end
subgraph "前端"
G["frontend/src/util/request.js<br/>Axios封装"]
H["frontend/src/views/intelligence/RankingList.vue<br/>编码榜单页面"]
I["frontend/src/views/intelligence/HotAppTracking.vue<br/>APP榜单页面"]
end
A --> B --> C
C --> D
C --> E
F -.-> C
G --> H
G --> I
```

图表来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L25)
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L12)
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L30)
- [backend/intelligence/serializers.py](file://backend/intelligence/serializers.py#L1-L14)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L47)
- [backend/intelligence/management/commands/sync_trustmrr.py](file://backend/intelligence/management/commands/sync_trustmrr.py#L1-L111)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)
- [frontend/src/views/intelligence/RankingList.vue](file://frontend/src/views/intelligence/RankingList.vue#L1-L153)
- [frontend/src/views/intelligence/HotAppTracking.vue](file://frontend/src/views/intelligence/HotAppTracking.vue#L1-L186)

章节来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L25)
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L12)

## 核心组件
- APP排行榜视图集：提供标准CRUD与自定义动作“同步”，支持分页、排序、搜索等。
- 编码大模型榜单视图：提供一次性抓取与解析外部站点数据的API，支持刷新与回退策略。
- 序列化器：基于ModelSerializer，自动映射模型字段。
- 数据模型：定义APP与SWE-Bench榜单的数据结构与排序规则。
- 认证中间件：基于JWT的全局认证拦截，白名单放行。

章节来源
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L30)
- [backend/intelligence/serializers.py](file://backend/intelligence/serializers.py#L1-L14)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L47)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)

## 架构总览
- URL路由：mysite/urls.py将/intelligence/前缀下的请求转发至intelligence子应用；子应用内通过DefaultRouter注册ModelViewSet，并额外挂载一个APIView。
- 视图层：ModelViewSet自动生成列表/详情等REST端点；APIView负责SWE-Bench榜单的抓取与落库。
- 序列化层：ModelSerializer自动序列化/反序列化模型字段，支持校验与输出。
- 认证层：JWT中间件对非白名单路径进行拦截校验，白名单包括登录、验证码等。

```mermaid
sequenceDiagram
participant FE as "前端"
participant DJ as "Django路由"
participant IV as "intelligence.views"
participant CMD as "management.commands"
participant DB as "数据库"
FE->>DJ : GET /intelligence/leaderboard/
DJ->>IV : AppLeaderboardViewSet.list()
IV->>DB : 查询AppLeaderboard并排序
DB-->>IV : 列表数据
IV-->>FE : JSON序列化结果
FE->>DJ : POST /intelligence/leaderboard/sync/
DJ->>IV : AppLeaderboardViewSet.sync()
IV->>CMD : 调用sync_trustmrr命令
CMD->>DB : 更新APP榜单
DB-->>CMD : 成功
CMD-->>IV : 完成
IV-->>FE : {status,message}
FE->>DJ : GET /intelligence/coding-ranking/
DJ->>IV : SweBenchListView.get()
IV->>IV : 抓取外部站点脚本并解析
IV->>DB : 批量写入SWE-Bench榜单
DB-->>IV : 成功
IV-->>FE : {results,sync_success,error_message}
```

图表来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L25)
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L12)
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L30)
- [backend/intelligence/management/commands/sync_trustmrr.py](file://backend/intelligence/management/commands/sync_trustmrr.py#L1-L111)

## 详细组件分析

### APP排行榜API（ModelViewSet）
- URL模式
  - 列表与分页：GET /intelligence/leaderboard/
  - 详情：GET /intelligence/leaderboard/{id}/
  - 新增：POST /intelligence/leaderboard/
  - 修改：PUT/PATCH /intelligence/leaderboard/{id}/
  - 删除：DELETE /intelligence/leaderboard/{id}/
  - 自定义动作：POST /intelligence/leaderboard/sync/
- HTTP方法与语义
  - GET：读取列表/详情
  - POST：新增
  - PUT/PATCH：更新
  - DELETE：删除
  - POST /sync：触发数据同步
- 请求参数
  - 列表接口支持查询参数（如前端示例中使用search），具体由视图集与DRF分页器决定。
  - 自定义动作sync无请求体。
- 响应格式
  - 列表/详情：JSON，字段来自序列化器映射。
  - 自定义动作：返回{status,message}。
- 视图函数逻辑
  - queryset按rank升序排序；序列化器自动映射字段；自定义sync动作调用命令执行数据同步。
- 序列化器
  - AppLeaderboardSerializer继承ModelSerializer，fields='__all__'，自动包含模型全部字段。

```mermaid
classDiagram
class AppLeaderboard {
+整型rank
+字符串name
+文本description
+字符串revenue
+字符串growth
+字符串founder
+字符串status
+字符串website_url
+时间created_at
+时间updated_at
}
class AppLeaderboardSerializer {
+Meta.model=AppLeaderboard
+Meta.fields='__all__'
}
class AppLeaderboardViewSet {
+queryset
+serializer_class
+sync(request)
}
AppLeaderboardViewSet --> AppLeaderboardSerializer : "使用"
AppLeaderboardSerializer --> AppLeaderboard : "序列化/反序列化"
```

图表来源
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L47)
- [backend/intelligence/serializers.py](file://backend/intelligence/serializers.py#L1-L14)
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L30)

章节来源
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L12)
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L30)
- [backend/intelligence/serializers.py](file://backend/intelligence/serializers.py#L1-L14)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L47)

### 编码大模型榜单API（APIView）
- URL模式
  - GET /intelligence/coding-ranking/
- HTTP方法与语义
  - GET：抓取外部站点数据，解析并入库，返回最新榜单；若抓取失败则回退到本地缓存。
- 请求参数
  - 无查询参数。
- 响应格式
  - 返回JSON对象，包含：
    - results：榜单数组
    - sync_success：布尔，是否成功
    - error_message：字符串，失败原因（可为空）
- 视图函数逻辑
  - 从外部站点提取脚本中的JSON片段，解析bash-only段，计算解决率，排序并批量写入数据库；最后使用序列化器返回数据。
  - 若过程中出现异常，记录错误并回退到本地已有数据。
- 序列化器
  - SweBenchLeaderboardSerializer继承ModelSerializer，fields='__all__'。

```mermaid
sequenceDiagram
participant FE as "前端"
participant DJ as "Django路由"
participant SV as "SweBenchListView"
participant EXT as "外部站点"
participant DB as "数据库"
FE->>DJ : GET /intelligence/coding-ranking/
DJ->>SV : get(request)
SV->>EXT : 请求HTML内容
EXT-->>SV : HTML
SV->>SV : 解析脚本JSON片段
SV->>DB : 批量写入SWE-Bench榜单
DB-->>SV : 成功
SV-->>FE : {results,sync_success,error_message}
alt 失败
SV->>DB : 查询本地数据
DB-->>SV : 列表
SV-->>FE : {results,sync_success=false,error_message}
end
```

图表来源
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L30-L157)
- [backend/intelligence/serializers.py](file://backend/intelligence/serializers.py#L1-L14)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L27-L47)

章节来源
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L12)
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L30-L157)
- [backend/intelligence/serializers.py](file://backend/intelligence/serializers.py#L1-L14)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L27-L47)

### 数据模型与迁移
- APP排行榜模型
  - 字段：rank、name、description、revenue、growth、founder、status、website_url、created_at、updated_at
  - 排序：按rank升序
- SWE-Bench榜单模型
  - 字段：rank、name、resolved_rate、instance_cost、date、release_version、logo_url、is_open_source、updated_at
  - 排序：按resolved_rate降序优先，id升序
- 迁移文件
  - 初始创建APP榜单表
  - 新增SWE-Bench榜单表

章节来源
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L47)
- [backend/intelligence/migrations/0001_initial.py](file://backend/intelligence/migrations/0001_initial.py#L1-L37)
- [backend/intelligence/migrations/0002_swebenchleaderboard.py](file://backend/intelligence/migrations/0002_swebenchleaderboard.py#L1-L35)

### 认证与授权机制
- 全局JWT中间件
  - 对除白名单外的所有请求进行JWT校验
  - 白名单：/user/login、/user/captcha、/user/behavior-captcha
  - 中间件从HTTP_AUTHORIZATION头读取token并解码验证
- 前端请求头
  - Axios拦截器统一注入Authorization头，值来自会话存储
- GraphQL与静态资源
  - settings中开启CORS，允许跨域与携带Cookie，暴露自定义响应头

```mermaid
flowchart TD
Start(["请求进入"]) --> CheckPath["检查是否在白名单"]
CheckPath --> |是| Pass["直接放行"]
CheckPath --> |否| GetToken["从Authorization头读取token"]
GetToken --> Verify["JWT解码与验证"]
Verify --> |成功| Pass
Verify --> |失败| Reject["返回错误响应"]
```

图表来源
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L58-L93)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L33)

章节来源
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L58-L93)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L33)

### 错误处理与异常响应
- 视图层
  - 自定义sync动作捕获异常并返回{status,message}，状态码500
  - SweBenchListView在抓取/解析失败时回退到本地数据，并返回{results,sync_success,error_message}
- 前端
  - RankingList.vue对返回结构进行兼容处理，当sync_success为false时提示用户
  - HotAppTracking.vue对列表返回结构进行兼容处理
- 建议
  - 统一错误响应结构，便于前端一致处理
  - 明确HTTP状态码与业务状态码的映射

章节来源
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L22-L30)
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L142-L157)
- [frontend/src/views/intelligence/RankingList.vue](file://frontend/src/views/intelligence/RankingList.vue#L98-L132)
- [frontend/src/views/intelligence/HotAppTracking.vue](file://frontend/src/views/intelligence/HotAppTracking.vue#L96-L121)

### API调用示例（curl / fetch / requests）
- 获取APP排行榜列表
  - curl
    - curl -H "Authorization: Bearer <你的JWT>" http://localhost:8000/intelligence/leaderboard/
  - JavaScript fetch
    - fetch("http://localhost:8000/intelligence/leaderboard/", { headers: { "Authorization": "Bearer <你的JWT>" } })
  - Python requests
    - import requests; r = requests.get("http://localhost:8000/intelligence/leaderboard/", headers={"Authorization": "Bearer <你的JWT>"})
- 同步APP榜单数据
  - curl
    - curl -X POST -H "Authorization: Bearer <你的JWT>" http://localhost:8000/intelligence/leaderboard/sync/
  - JavaScript fetch
    - fetch("http://localhost:8000/intelligence/leaderboard/sync/", { method: "POST", headers: { "Authorization": "Bearer <你的JWT>" } })
  - Python requests
    - import requests; r = requests.post("http://localhost:8000/intelligence/leaderboard/sync/", headers={"Authorization": "Bearer <你的JWT>"})
- 获取编码大模型榜单
  - curl
    - curl http://localhost:8000/intelligence/coding-ranking/
  - JavaScript fetch
    - fetch("http://localhost:8000/intelligence/coding-ranking/")
  - Python requests
    - import requests; r = requests.get("http://localhost:8000/intelligence/coding-ranking/")

章节来源
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L12)
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L30)
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L30-L157)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)

### API版本管理与向后兼容性
- 版本策略建议
  - 在URL中加入版本号，如/intelligence/v1/leaderboard/，避免未来破坏性变更影响现有客户端
- 向后兼容建议
  - 保持字段命名稳定，新增字段时提供默认值
  - 对于返回结构变化，保留兼容字段或提供多版本端点
  - 文档与变更日志同步更新

[本节为通用建议，不直接分析具体文件]

## 依赖分析
- 组件耦合
  - views依赖models与serializers，形成清晰的分层
  - 自定义动作依赖management command，实现数据同步
- 外部依赖
  - requests、BeautifulSoup用于外部站点抓取与解析
  - DRF用于视图与序列化
- 前后端交互
  - 前端通过Axios统一请求，后端通过JWT中间件统一鉴权

```mermaid
graph LR
V["views.py"] --> M["models.py"]
V --> S["serializers.py"]
V --> C["management.commands/sync_trustmrr.py"]
FE["frontend request.js"] --> V
M --> DB["数据库"]
```

图表来源
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L30)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L47)
- [backend/intelligence/serializers.py](file://backend/intelligence/serializers.py#L1-L14)
- [backend/intelligence/management/commands/sync_trustmrr.py](file://backend/intelligence/management/commands/sync_trustmrr.py#L1-L111)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)

章节来源
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L30)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L47)
- [backend/intelligence/serializers.py](file://backend/intelligence/serializers.py#L1-L14)
- [backend/intelligence/management/commands/sync_trustmrr.py](file://backend/intelligence/management/commands/sync_trustmrr.py#L1-L111)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)

## 性能考量
- 数据抓取
  - 外部站点抓取设置了超时，建议结合重试与缓存策略
- 批量写入
  - SweBenchListView使用事务与批量创建，减少多次写入开销
- 前端渲染
  - 前端对列表进行了本地分页与搜索，减轻后端压力

[本节提供一般性指导，不直接分析具体文件]

## 故障排查指南
- JWT认证失败
  - 检查Authorization头是否正确传递
  - 确认中间件白名单路径是否覆盖当前请求
- 同步失败
  - 查看后端日志，定位外部站点抓取或解析异常
  - 确认management command执行环境与网络可达
- 前端无法展示数据
  - 检查返回结构是否符合前端预期（兼容旧版结构）

章节来源
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L142-L157)
- [frontend/src/views/intelligence/RankingList.vue](file://frontend/src/views/intelligence/RankingList.vue#L98-L132)
- [frontend/src/views/intelligence/HotAppTracking.vue](file://frontend/src/views/intelligence/HotAppTracking.vue#L96-L121)

## 结论
本API以DRF为核心，结合ModelViewSet与APIView分别满足APP榜单的标准CRUD与SWE-Bench榜单的动态抓取需求。通过JWT中间件实现统一认证，前端通过Axios封装统一请求。建议后续引入版本化URL与更严格的错误响应规范，以提升系统的可维护性与向后兼容性。

[本节为总结性内容，不直接分析具体文件]

## 附录
- 前端页面与请求路径
  - 编码榜单页面：/intelligence/coding-ranking/
  - APP榜单页面：/intelligence/leaderboard/

章节来源
- [frontend/src/views/intelligence/RankingList.vue](file://frontend/src/views/intelligence/RankingList.vue#L98-L132)
- [frontend/src/views/intelligence/HotAppTracking.vue](file://frontend/src/views/intelligence/HotAppTracking.vue#L96-L121)