# SWE-bench 编码大模型榜单

<cite>
**本文档中引用的文件**   
- [models.py](file://backend/intelligence/models.py)
- [views.py](file://backend/intelligence/views.py)
- [serializers.py](file://backend/intelligence/serializers.py)
- [urls.py](file://backend/intelligence/urls.py)
- [sync_trustmrr.py](file://backend/intelligence/management/commands/sync_trustmrr.py)
- [RankingList.vue](file://frontend/src/views/intelligence/RankingList.vue)
- [init_intelligence_menu.py](file://backend/menu/management/commands/init_intelligence_menu.py)
- [request.js](file://frontend/src/util/request.js)
- [index.js](file://frontend/src/router/index.js)
- [requirements.txt](file://backend/requirements.txt)
- [schema.py](file://backend/mysite/schema.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构概览](#架构概览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)

## 简介
本项目是一个基于Django和Vue.js的现代化前后端分离管理系统，其中包含一个专门用于展示SWE-bench编码大模型榜单的功能模块。该系统实现了用户管理、角色管理、菜单管理等企业级功能，并支持RESTful API与GraphQL双重接口。SWE-bench榜单功能通过爬取外部网站数据，动态更新当前主流AI编码模型的性能排名，包括解决率、成本、是否开源等关键指标。

**Section sources**
- [README.md](file://README.md#L1-L485)

## 项目结构
该项目采用清晰的前后端分离架构，后端使用Django框架提供API服务，前端使用Vue 3构建用户界面。整体结构分为`backend`（后端）、`frontend`（前端）、`docs`（文档）和`scripts`（脚本）四个主要部分。

```mermaid
graph TD
subgraph "根目录"
Backend[backend/]
Frontend[frontend/]
Docs[docs/]
Scripts[scripts/]
end
subgraph "后端 Django"
Backend --> MySite[mysite/]
Backend --> User[user/]
Backend --> Role[role/]
Backend --> Menu[menu/]
Backend --> Intelligence[intelligence/]
Backend --> Bsns[bsns/]
Backend --> Llm[llm/]
end
subgraph "前端 Vue"
Frontend --> Public[public/]
Frontend --> Src[src/]
Frontend --> Package[package.json]
end
subgraph "Src 源码"
Src --> Views[views/]
Src --> Components[components/]
Src --> Router[router/]
Src --> Store[store/]
Src --> Util[util/]
Src --> Layout[layout/]
end
subgraph "智能模块"
Views --> HotApp[HotAppTracking.vue]
Views --> RankingList[RankingList.vue]
end
subgraph "后端智能应用"
Intelligence --> Models[models.py]
Intelligence --> Views[views.py]
Intelligence --> Serializers[serializers.py]
Intelligence --> Urls[urls.py]
Intelligence --> Management[management/commands/]
end
Backend --> Intelligence
Frontend --> Src
Src --> Views
Views --> RankingList
Intelligence --> Management
```

**Diagram sources **
- [README.md](file://README.md#L47-L83)

**Section sources**
- [README.md](file://README.md#L47-L83)

## 核心组件
系统的核心功能围绕SWE-bench编码大模型榜单展开，主要包括后端的数据同步与API接口、前端的可视化展示以及权限控制机制。后端通过自定义管理命令从swebench.com抓取最新榜单数据，存储在数据库中并通过REST API暴露给前端。前端使用Vue组件进行数据渲染，并通过Element Plus实现搜索、刷新等功能。整个流程由Django的权限系统和菜单配置保障安全访问。

**Section sources**
- [models.py](file://backend/intelligence/models.py#L27-L47)
- [views.py](file://backend/intelligence/views.py#L30-L157)
- [RankingList.vue](file://frontend/src/views/intelligence/RankingList.vue#L1-L153)

## 架构概览
系统采用典型的前后端分离架构，前端通过HTTP请求与后端交互，后端通过数据库持久化数据并对外提供API服务。SWE-bench榜单模块作为系统的一个独立功能单元，具有完整的数据采集、处理、存储和展示能力。

```mermaid
graph TD
A[前端 Vue] --> |HTTP请求| B[后端 Django]
B --> C[数据库 MySQL]
B --> D[外部网站 swebench.com]
D --> |数据抓取| B
B --> |API响应| A
E[管理员] --> |初始化菜单| F[init_intelligence_menu.py]
G[定时任务] --> |同步数据| H[sync_trustmrr.py]
subgraph "前端"
A
end
subgraph "后端"
B
C
D
H
end
subgraph "管理工具"
E
F
G
end
```

**Diagram sources **
- [views.py](file://backend/intelligence/views.py#L30-L157)
- [RankingList.vue](file://frontend/src/views/intelligence/RankingList.vue#L98-L136)
- [sync_trustmrr.py](file://backend/intelligence/management/commands/sync_trustmrr.py#L9-L111)

## 详细组件分析

### SWE-bench榜单模型分析
该组件定义了编码大模型榜单的数据结构，包含排名、模型名称、解决率、成本、发布日期、版本、Logo链接和是否开源等字段。数据按解决率降序排列，确保高排名模型优先展示。

```mermaid
classDiagram
class SweBenchLeaderboard {
+id : AutoField
+rank : IntegerField
+name : CharField
+resolved_rate : FloatField
+instance_cost : DecimalField
+date : DateField
+release_version : CharField
+logo_url : CharField
+is_open_source : BooleanField
+updated_at : DateTimeField
+__str__() : str
}
SweBenchLeaderboard : db_table = "swe_bench_leaderboard"
SweBenchLeaderboard : verbose_name = "编码大模型榜单"
SweBenchLeaderboard : ordering = ['-resolved_rate', 'id']
```

**Diagram sources **
- [models.py](file://backend/intelligence/models.py#L27-L47)

**Section sources**
- [models.py](file://backend/intelligence/models.py#L27-L47)

### 榜单数据同步与API分析
该组件实现了从swebench.com抓取榜单数据的核心逻辑。通过发送HTTP请求获取网页内容，使用BeautifulSoup解析HTML中的JavaScript数据块，提取JSON格式的模型性能数据，并计算解决率。数据经过处理后，按解决率排序并重新分配排名，最后批量写入数据库。

```mermaid
sequenceDiagram
participant Frontend as 前端
participant View as SweBenchListView
participant Requests as requests
participant BS4 as BeautifulSoup
participant DB as 数据库
Frontend->>View : GET /intelligence/coding-ranking/
View->>Requests : GET https : //www.swebench.com/
Requests-->>View : HTML响应
View->>BS4 : 解析HTML
BS4-->>View : 找到JSON数据
View->>View : 提取bash-only结果
View->>View : 计算解决率
View->>View : 按解决率排序
View->>DB : 删除旧数据
View->>DB : 批量创建新数据
DB-->>View : 操作完成
View-->>Frontend : 返回序列化数据
```

**Diagram sources **
- [views.py](file://backend/intelligence/views.py#L30-L157)
- [sync_trustmrr.py](file://backend/intelligence/management/commands/sync_trustmrr.py#L9-L111)

**Section sources**
- [views.py](file://backend/intelligence/views.py#L30-L157)

### 前端展示组件分析
该组件负责在前端展示SWE-bench编码大模型榜单，提供搜索、刷新、排序等功能。页面采用Element Plus的卡片和表格组件，支持按模型名称搜索，并在刷新失败时显示缓存数据的友好提示。

```mermaid
flowchart TD
Start([页面加载]) --> Mounted["onMounted()"]
Mounted --> Fetch["fetchData()"]
Fetch --> Request["request.get('intelligence/coding-ranking/')"]
Request --> Check["检查响应结构"]
Check --> |成功| Update["更新allData"]
Check --> |失败| Error["显示错误消息"]
Update --> Filter["计算filteredData"]
Filter --> Display["渲染表格"]
Search["搜索框输入"] --> Filter
Refresh["点击刷新按钮"] --> Fetch
Display --> End([页面展示])
```

**Diagram sources **
- [RankingList.vue](file://frontend/src/views/intelligence/RankingList.vue#L79-L136)

**Section sources**
- [RankingList.vue](file://frontend/src/views/intelligence/RankingList.vue#L1-L153)

## 依赖分析
系统依赖关系清晰，前端依赖Vue生态（Vue 3、Element Plus、Vue Router），后端依赖Django生态（Django REST Framework、Graphene-Django）。数据采集功能依赖requests和beautifulsoup4库。权限系统通过用户、角色、菜单三者之间的关联实现细粒度控制。

```mermaid
graph TD
Django[Django 5.2] --> DRF[Django REST Framework]
Django --> Graphene[Graphene-Django]
Django --> Cors[django-cors-headers]
Django --> JWT[djangorestframework-simplejwt]
DRF --> Views[views.py]
Views --> Models[models.py]
Models --> MySQL[mysqlclient]
Vue[Vue 3] --> Router[Vue Router]
Vue --> Store[Vuex]
Vue --> Element[Element Plus]
Vue --> Axios[axios]
Axios --> Request[request.js]
Request --> Backend[http://localhost:8000/]
Python[Python] --> Requests[requests]
Python --> BS4[beautifulsoup4]
Views --> Commands[management/commands/]
Commands --> Requests
Commands --> BS4
Menu[menu/models.py] --> Role[role/models.py]
Menu --> SysRoleMenu[SysRoleMenu]
style Django fill:#f9f,stroke:#333
style Vue fill:#bbf,stroke:#333
style Python fill:#ffcc00,stroke:#333
```

**Diagram sources **
- [requirements.txt](file://backend/requirements.txt#L1-L31)
- [request.js](file://frontend/src/util/request.js#L1-L134)
- [menu/models.py](file://backend/menu/models.py#L54-L61)

**Section sources**
- [requirements.txt](file://backend/requirements.txt#L1-L31)

## 性能考虑
系统在数据同步和API响应方面进行了优化。数据同步采用原子事务和批量创建操作，确保数据一致性并提高写入效率。前端使用计算属性实现搜索过滤，避免重复计算。API响应包含同步状态信息，使前端能够根据实际情况显示成功或警告消息。建议在生产环境中设置定时任务定期同步数据，避免每次请求都实时抓取。

## 故障排除指南
当SWE-bench榜单无法正常显示时，可按以下步骤排查：

1. **检查后端服务是否运行**：确保Django开发服务器正在运行（`python manage.py runserver`）
2. **验证API端点**：直接访问`http://127.0.0.1:8000/intelligence/coding-ranking/`查看API响应
3. **检查网络连接**：确认服务器可以访问外部网站`https://www.swebench.com/`
4. **查看日志输出**：检查Django控制台日志，寻找数据抓取失败的具体原因
5. **验证数据库**：确认`swe_bench_leaderboard`表是否存在且有数据
6. **检查前端请求**：使用浏览器开发者工具查看网络请求是否成功

**Section sources**
- [views.py](file://backend/intelligence/views.py#L145-L151)
- [RankingList.vue](file://frontend/src/views/intelligence/RankingList.vue#L126-L128)

## 结论
SWE-bench编码大模型榜单模块是一个功能完整、架构清晰的数据展示系统。它成功整合了Web爬虫、数据处理、API服务和前端可视化等多个技术环节，为用户提供了一个实时、动态的AI模型性能参考。系统设计合理，代码结构清晰，具备良好的可维护性和扩展性。未来可考虑增加更多数据源、支持更多排序方式或添加历史数据对比功能。