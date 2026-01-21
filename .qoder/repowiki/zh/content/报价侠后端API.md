# 报价侠后端API

<cite>
**本文引用的文件**
- [backend/mysite/settings.py](file://backend/mysite/settings.py)
- [backend/mysite/urls.py](file://backend/mysite/urls.py)
- [backend/manage.py](file://backend/manage.py)
- [backend/requirements.txt](file://backend/requirements.txt)
- [README.md](file://README.md)
- [backend/user/models.py](file://backend/user/models.py)
- [backend/user/views.py](file://backend/user/views.py)
- [backend/user/urls.py](file://backend/user/urls.py)
- [backend/price_scout/models.py](file://backend/price_scout/models.py)
- [backend/price_scout/views.py](file://backend/price_scout/views.py)
- [backend/price_scout/urls.py](file://backend/price_scout/urls.py)
- [backend/bsns/models.py](file://backend/bsns/models.py)
- [backend/role/models.py](file://backend/role/models.py)
- [backend/menu/models.py](file://backend/menu/models.py)
- [backend/price_scout/services/quotation_service.py](file://backend/price_scout/services/quotation_service.py)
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
10. [附录](#附录)

## 引言
本文件面向“报价侠后端API”的使用者与维护者，系统梳理报价侠模块的后端实现，包括应用结构、数据模型、接口能力、调用流程与安全策略。报价侠模块提供“定价数据同步”“模型查询”“报价单创建/更新/导出/列表查询”等能力，配合用户、角色、菜单、组织（部门/岗位）等基础能力，形成一套完整的权限与数据治理闭环。

## 项目结构
后端基于 Django 5.2，采用多应用分层组织，报价侠模块位于 price_scout 应用，同时依赖 user、role、menu、bsns 等应用提供的用户、权限与组织能力。主路由在 mysite/urls.py 中聚合各应用子路由；settings.py 配置数据库、JWT、CORS、GraphQL 等运行参数；requirements.txt 明确依赖项。

```mermaid
graph TB
A["mysite/settings.py<br/>运行配置"] --> B["mysite/urls.py<br/>主路由"]
B --> U["user/urls.py<br/>用户认证/资料"]
B --> R["role/urls.py<br/>角色管理"]
B --> M["menu/urls.py<br/>菜单管理"]
B --> BS["bsns/urls.py<br/>组织管理"]
B --> PS["price_scout/urls.py<br/>报价侠API"]
PS --> V["price_scout/views.py<br/>报价侠视图"]
V --> S["price_scout/services/quotation_service.py<br/>报价单服务"]
U --> UV["user/views.py<br/>用户视图"]
R --> RM["role/models.py<br/>角色模型"]
M --> MM["menu/models.py<br/>菜单模型"]
BS --> BM["bsns/models.py<br/>部门/岗位模型"]
UV --> UM["user/models.py<br/>用户模型"]
```

图表来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L1-L27)
- [backend/user/urls.py](file://backend/user/urls.py#L1-L20)
- [backend/price_scout/urls.py](file://backend/price_scout/urls.py#L1-L11)

章节来源
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L1-L205)
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L1-L27)
- [backend/requirements.txt](file://backend/requirements.txt#L1-L33)

## 核心组件
- 报价侠数据模型
  - 定价缓存：记录来自抓取源的有效定价条目，支持按分类、品牌、能力等过滤。
  - 报价单与明细：报价单包含客户、日期、折扣、有效期、合计与折后金额；明细关联定价缓存并记录配置参数与小计。
  - 查询历史：记录同步/查询任务的发起用户、状态、耗时与错误信息。
- 报价侠视图
  - 同步定价：拉取并解析定价数据，写入定价缓存，记录查询历史。
  - 获取模型：按区域/品牌/能力/关键词筛选有效定价模型。
  - 创建/更新报价单：事务性保存报价单与明细，计算合计与折后金额。
  - 获取报价单详情/列表：支持按当前登录用户过滤。
  - 导出报价单：生成 Excel 并以附件形式返回。
- 报价单服务
  - 事务性保存报价单与明细，计算总价与折后价。
  - 加载报价单详情并序列化返回。

章节来源
- [backend/price_scout/models.py](file://backend/price_scout/models.py#L1-L117)
- [backend/price_scout/views.py](file://backend/price_scout/views.py#L1-L260)
- [backend/price_scout/services/quotation_service.py](file://backend/price_scout/services/quotation_service.py#L1-L93)

## 架构总览
报价侠后端API采用 Django + DRF + JWT + GraphQL 的混合架构，支持 REST 与 GraphQL 双通道。用户认证采用 JWT，权限通过角色-菜单映射实现 RBAC。报价侠模块通过服务层封装业务逻辑，视图层负责请求处理与响应格式统一。

```mermaid
graph TB
subgraph "认证与权限"
JWT["JWT 认证<br/>simplejwt"] --> MW["JWT 中间件"]
MW --> RBAC["RBAC 权限<br/>角色-菜单"]
end
subgraph "报价侠服务"
SVC["QuotationService<br/>事务性保存/计算"]
SCR["ScraperService<br/>抓取与解析"]
EXP["ExportService<br/>Excel 导出"]
end
subgraph "数据层"
PC["PricingCache"]
Q["Quotation"]
QI["QuotationItem"]
QH["QueryHistory"]
end
MW --> VIEWS["views.py<br/>REST 接口"]
VIEWS --> SVC
VIEWS --> SCR
VIEWS --> EXP
SVC --> Q
SVC --> QI
SCR --> PC
QH --> VIEWS
```

图表来源
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L192-L205)
- [backend/price_scout/views.py](file://backend/price_scout/views.py#L1-L260)
- [backend/price_scout/services/quotation_service.py](file://backend/price_scout/services/quotation_service.py#L1-L93)
- [backend/price_scout/models.py](file://backend/price_scout/models.py#L1-L117)

## 详细组件分析

### 报价侠数据模型与关系
```mermaid
erDiagram
SYS_USER ||--o{ QUOTATION : "创建"
PRICING_CACHE ||--o{ QUOTATION_ITEM : "被引用"
QUOTATION ||--o{ QUOTATION_ITEM : "包含"
PRICING_CACHE {
int id PK
string source
string category
string model_name
json pricing_data
datetime cache_time
boolean is_valid
}
QUOTATION {
int id PK
int user_id FK
string customer_name
date quote_date
int valid_days
decimal discount
decimal total_price
decimal final_price
enum status
datetime created_at
datetime updated_at
}
QUOTATION_ITEM {
int id PK
int quotation_id FK
int pricing_id FK
string model_name
string category
json config_data
string input_price
string output_price
decimal subtotal
}
QUERY_HISTORY {
int id PK
int user_id FK
string query_type
json query_params
int result_count
enum status
text error_message
datetime created_at
int duration_ms
}
```

图表来源
- [backend/price_scout/models.py](file://backend/price_scout/models.py#L1-L117)

章节来源
- [backend/price_scout/models.py](file://backend/price_scout/models.py#L1-L117)

### 报价单服务（事务性保存与计算）
```mermaid
classDiagram
class QuotationService {
+create_quotation(data) Quotation
+calculate_total(quotation) Dict
+get_quotation_detail(quotation_id) Dict
}
class Quotation {
+id
+customer_name
+quote_date
+valid_days
+discount
+total_price
+final_price
+status
}
class QuotationItem {
+id
+quotation
+pricing
+model_name
+category
+config_data
+input_price
+output_price
+subtotal
}
QuotationService --> Quotation : "创建/更新"
QuotationService --> QuotationItem : "批量写入"
QuotationService --> PricingCache : "读取定价"
```

图表来源
- [backend/price_scout/services/quotation_service.py](file://backend/price_scout/services/quotation_service.py#L1-L93)
- [backend/price_scout/models.py](file://backend/price_scout/models.py#L1-L117)

章节来源
- [backend/price_scout/services/quotation_service.py](file://backend/price_scout/services/quotation_service.py#L1-L93)

### 报价侠接口序列（创建报价单）
```mermaid
sequenceDiagram
participant Client as "客户端"
participant Views as "views.py"
participant Service as "QuotationService"
participant DB as "数据库"
Client->>Views : "POST /price-scout/quotation"
Views->>Service : "create_quotation(data)"
Service->>DB : "开启事务/写入Quotation"
Service->>DB : "批量写入QuotationItem"
Service->>Service : "calculate_total()"
Service->>DB : "更新合计/折后金额"
Service-->>Views : "返回报价单ID与金额"
Views-->>Client : "JSON响应"
```

图表来源
- [backend/price_scout/views.py](file://backend/price_scout/views.py#L133-L161)
- [backend/price_scout/services/quotation_service.py](file://backend/price_scout/services/quotation_service.py#L10-L53)

章节来源
- [backend/price_scout/views.py](file://backend/price_scout/views.py#L133-L161)
- [backend/price_scout/services/quotation_service.py](file://backend/price_scout/services/quotation_service.py#L10-L53)

### 报价侠接口序列（同步定价）
```mermaid
sequenceDiagram
participant Client as "客户端"
participant Views as "views.py"
participant Scraper as "ScraperService"
participant DB as "数据库"
Client->>Views : "POST /price-scout/sync-pricing"
Views->>DB : "创建QueryHistory(processing)"
Views->>Scraper : "fetch_and_parse_pricing()"
Scraper-->>Views : "返回定价列表"
Views->>DB : "is_valid=False批量失效旧缓存"
loop 写入新定价
Views->>DB : "创建PricingCache"
end
Views->>DB : "更新QueryHistory(completed)"
Views-->>Client : "JSON响应(总数/分类/时间)"
```

图表来源
- [backend/price_scout/views.py](file://backend/price_scout/views.py#L17-L75)

章节来源
- [backend/price_scout/views.py](file://backend/price_scout/views.py#L17-L75)

### 报价单导出流程（Excel）
```mermaid
flowchart TD
Start(["开始"]) --> GetDetail["获取报价单详情"]
GetDetail --> BuildExcel["生成Excel文件流"]
BuildExcel --> SetHeaders["设置Content-Disposition与MIME"]
SetHeaders --> ReturnFile["返回FileResponse"]
ReturnFile --> End(["结束"])
```

图表来源
- [backend/price_scout/views.py](file://backend/price_scout/views.py#L190-L218)

章节来源
- [backend/price_scout/views.py](file://backend/price_scout/views.py#L190-L218)

### 用户认证与权限（与报价侠的关系）
- 认证：用户登录成功后返回 JWT Access Token；报价侠接口通过中间件校验 Token。
- 权限：菜单-角色-用户三级映射，报价侠模块的菜单需授权给目标角色，方可访问对应接口。
- 组织：用户可归属部门与多个岗位，序列化时可返回部门名称与岗位列表，便于前端展示。

章节来源
- [backend/user/views.py](file://backend/user/views.py#L200-L320)
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)
- [backend/bsns/models.py](file://backend/bsns/models.py#L1-L82)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L192-L205)

## 依赖分析
- 运行时依赖
  - Django 5.2、djangorestframework、django-cors-headers、graphene-django、PyJWT、djangorestframework-simplejwt、mysqlclient、requests、langchain/openai 等。
- 应用间耦合
  - 报价侠依赖用户模型（创建用户）、定价缓存（只读）、查询历史（只写）。
  - 用户模块依赖角色、菜单、组织模型，用于构建登录后的菜单树与权限集合。
- 外部集成
  - 通义千问 API 配置项在 settings 中声明，供 LLM 模块使用。

```mermaid
graph LR
REQ["requirements.txt"] --> DJ["Django"]
REQ --> DRF["DRF"]
REQ --> JWT["djangorestframework-simplejwt"]
REQ --> CORS["django-cors-headers"]
REQ --> GRAPH["graphene-django"]
REQ --> MYSQL["mysqlclient"]
REQ --> LANG["langchain/openai"]
PS["price_scout"] --> UM["user.models.SysUser"]
PS --> PC["price_scout.models.PricingCache"]
PS --> QH["price_scout.models.QueryHistory"]
UV["user.views"] --> UM
UV --> RM["role.models.SysRole"]
UV --> MM["menu.models.SysMenu"]
UV --> BM["bsns.models.SysDept/SysPost"]
```

图表来源
- [backend/requirements.txt](file://backend/requirements.txt#L1-L33)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L1-L205)
- [backend/price_scout/models.py](file://backend/price_scout/models.py#L1-L117)
- [backend/user/models.py](file://backend/user/models.py#L1-L62)
- [backend/menu/models.py](file://backend/menu/models.py#L1-L67)
- [backend/bsns/models.py](file://backend/bsns/models.py#L1-L82)
- [backend/role/models.py](file://backend/role/models.py#L1-L45)

章节来源
- [backend/requirements.txt](file://backend/requirements.txt#L1-L33)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L1-L205)

## 性能考虑
- 数据库
  - 定价缓存按分类/品牌/能力建立索引，查询时可利用 JSON 字段与模糊匹配，建议结合实际查询维度增加复合索引。
  - 报价单明细批量写入，建议在高并发场景下评估数据库连接池与事务粒度。
- 缓存与抓取
  - 定价数据同步后批量失效旧缓存，避免脏读；建议在定时任务中执行，减少高峰时段压力。
- 接口
  - 报价单导出返回文件流，注意内存占用与超时设置；建议限制导出范围与并发数。
- 认证与跨域
  - CORS 允许凭据与全方法，注意生产环境的安全边界；JWT 过期时间可在 settings 中调整。

## 故障排查指南
- 登录与权限
  - 若登录后无法访问报价侠接口，检查 JWT 中间件是否生效、用户角色是否绑定报价侠菜单。
- 数据一致性
  - 报价单保存失败时查看事务回滚日志；确认定价缓存是否存在且 is_valid=True。
- 导出失败
  - 检查报价单是否存在、Excel 生成是否异常、响应头设置是否正确。
- 同步失败
  - 查看查询历史记录的状态与错误信息，确认抓取服务可用性与网络连通性。

章节来源
- [backend/user/views.py](file://backend/user/views.py#L200-L320)
- [backend/price_scout/views.py](file://backend/price_scout/views.py#L17-L75)
- [backend/price_scout/views.py](file://backend/price_scout/views.py#L190-L218)

## 结论
报价侠后端API围绕“定价缓存—报价单—导出”形成闭环，配合用户/角色/菜单/组织的权限体系，满足企业级报价管理需求。通过服务层抽象与事务性写入，保证数据一致性；通过统一的响应格式与错误处理，提升接口稳定性与可观测性。建议在生产环境优化数据库索引、限制导出规模、强化安全配置与监控告警。

## 附录
- 快速开始与默认账号
  - 参考项目说明中的环境准备、数据库初始化、默认管理员账号与访问入口。
- API 端点概览（报价侠）
  - 同步定价：POST /price-scout/sync-pricing
  - 获取模型：GET /price-scout/models
  - 创建/更新报价单：POST /price-scout/quotation
  - 获取报价单详情：GET /price-scout/quotation/{id}
  - 导出报价单：GET /price-scout/quotation/{id}/export
  - 获取报价单列表：GET /price-scout/quotations

章节来源
- [README.md](file://README.md#L388-L444)
- [backend/price_scout/urls.py](file://backend/price_scout/urls.py#L1-L11)