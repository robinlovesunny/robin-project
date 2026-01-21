# LLM聊天助手

<cite>
**本文引用的文件**
- [chat_service.py](file://backend/llm/services/chat_service.py)
- [views.py](file://backend/llm/views.py)
- [models.py](file://backend/llm/models.py)
- [urls.py](file://backend/llm/urls.py)
- [settings.py](file://backend/mysite/settings.py)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue)
- [PriceScout.vue](file://frontend/src/views/llm/PriceScout.vue)
- [ModelSelect.vue](file://frontend/src/views/llm/components/ModelSelect.vue)
- [ModelConfig.vue](file://frontend/src/views/llm/components/ModelConfig.vue)
- [PriceList.vue](file://frontend/src/views/llm/components/PriceList.vue)
- [request.js](file://frontend/src/util/request.js)
- [.env.example](file://backend/.env.example)
- [router/index.js](file://frontend/src/router/index.js)
- [views.py](file://backend/price_scout/views.py)
- [urls.py](file://backend/price_scout/urls.py)
- [models.py](file://backend/price_scout/models.py)
- [quotation_service.py](file://backend/price_scout/services/quotation_service.py)
- [scraper_service.py](file://backend/price_scout/services/scraper_service.py)
- [export_service.py](file://backend/price_scout/services/export_service.py)
- [init_price_scout_menu.py](file://backend/menu/management/commands/init_price_scout_menu.py)
- [requirements.txt](file://backend/requirements.txt)
</cite>

## 更新摘要
**变更内容**
- 新增PriceScout价格比较和报价管理功能模块
- 集成阿里云大模型定价数据抓取与缓存
- 实现报价单创建、编辑、导出的完整工作流程
- 新增三个前端子组件：模型选择、配置管理和价格清单
- 扩展后端服务：报价单管理、Excel导出、查询历史记录
- 完善菜单权限系统和路由配置
- 集成JWT认证配置和权限控制

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [PriceScout价格比较模块](#pricescout价格比较模块)
7. [依赖关系分析](#依赖关系分析)
8. [性能考虑](#性能考虑)
9. [故障排查指南](#故障排查指南)
10. [结论](#结论)
11. [附录](#附录)

## 简介
本文件面向LLM聊天助手模块，系统性阐述其设计架构与实现细节，重点覆盖：
- ChatService服务与通义千问API的集成方式、请求处理流程与响应解析
- 流式对话的实现机制（Server-Sent Events）、实时消息传输与回退策略
- 系统提示词的配置与管理（提示模板、参数注入、上下文管理）
- 聊天历史的存储与检索（历史记录管理、会话清理、数据持久化）
- 前端聊天界面的功能说明（消息输入、Markdown渲染、复制、重新生成、停止生成）
- **新增：PriceScout价格比较和报价管理功能集成**
- 安全与质量控制（鉴权、跨域、LangChain可用性检查、错误处理）
- 性能优化与并发处理建议

## 项目结构
LLM聊天助手模块位于后端的llm子应用中，前端位于frontend/src/views/llm/ChatBot.vue，前后端通过REST接口通信，后端提供同步与流式聊天接口，并对对话历史进行持久化。**新增的PriceScout模块提供价格比较和报价管理功能**。

```mermaid
graph TB
subgraph "前端"
FE["ChatBot.vue<br/>流式读取SSE/同步回退"]
PS["PriceScout.vue<br/>报价管理主界面"]
MS["ModelSelect.vue<br/>模型选择组件"]
MC["ModelConfig.vue<br/>配置管理组件"]
PL["PriceList.vue<br/>价格清单组件"]
REQ["request.js<br/>Axios封装与拦截器"]
ROUTER["router/index.js<br/>路由到ChatBot.vue/PriceScout.vue"]
end
subgraph "后端"
VIEWS["llm/views.py<br/>chat/chat_stream/list_conversations/create_conversation/get_conversation/delete_conversation"]
PSVIEWS["price_scout/views.py<br/>sync_pricing/get_models/create_or_update_quotation/get_quotation_detail/export_quotation/get_quotations"]
SERVICE["chat_service.py<br/>ChatService与通义千问集成"]
PSSERVICE["quotation_service.py<br/>报价单业务逻辑"]
SCRAPERSERVICE["scraper_service.py<br/>定价数据抓取"]
EXPORTSERVICE["export_service.py<br/>Excel导出服务"]
MODELS["llm/models.py<br/>Conversation/Message模型"]
PSMODELS["price_scout/models.py<br/>PricingCache/Quotation/QuotationItem/QueryHistory"]
URLS["llm/urls.py & price_scout/urls.py<br/>路由映射"]
SETTINGS["settings.py<br/>QWEN_*配置"]
end
ROUTER --> FE
ROUTER --> PS
FE --> REQ
PS --> MS
PS --> MC
PS --> PL
REQ --> VIEWS
REQ --> PSVIEWS
VIEWS --> SERVICE
PSVIEWS --> PSSERVICE
PSSERVICE --> SCRAPERSERVICE
PSSERVICE --> EXPORTSERVICE
VIEWS --> MODELS
PSVIEWS --> PSMODELS
URLS --> VIEWS
URLS --> PSVIEWS
SETTINGS --> SERVICE
```

**图表来源**
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L120)
- [PriceScout.vue](file://frontend/src/views/llm/PriceScout.vue#L1-L193)
- [ModelSelect.vue](file://frontend/src/views/llm/components/ModelSelect.vue#L1-L144)
- [ModelConfig.vue](file://frontend/src/views/llm/components/ModelConfig.vue#L1-L117)
- [PriceList.vue](file://frontend/src/views/llm/components/PriceList.vue#L1-L221)
- [router/index.js](file://frontend/src/router/index.js#L58-L82)
- [views.py](file://backend/llm/views.py#L17-L170)
- [views.py](file://backend/price_scout/views.py#L17-L260)
- [chat_service.py](file://backend/llm/services/chat_service.py#L12-L38)
- [quotation_service.py](file://backend/price_scout/services/quotation_service.py#L10-L93)
- [scraper_service.py](file://backend/price_scout/services/scraper_service.py#L9-L75)
- [export_service.py](file://backend/price_scout/services/export_service.py#L10-L109)
- [models.py](file://backend/llm/models.py#L5-L59)
- [models.py](file://backend/price_scout/models.py#L5-L117)
- [urls.py](file://backend/llm/urls.py#L9-L19)
- [urls.py](file://backend/price_scout/urls.py#L4-L11)
- [settings.py](file://backend/mysite/settings.py#L192-L196)

**章节来源**
- [urls.py](file://backend/llm/urls.py#L9-L19)
- [urls.py](file://backend/price_scout/urls.py#L4-L11)
- [views.py](file://backend/llm/views.py#L17-L170)
- [views.py](file://backend/price_scout/views.py#L17-L260)
- [chat_service.py](file://backend/llm/services/chat_service.py#L12-L38)
- [quotation_service.py](file://backend/price_scout/services/quotation_service.py#L10-L93)
- [scraper_service.py](file://backend/price_scout/services/scraper_service.py#L9-L75)
- [export_service.py](file://backend/price_scout/services/export_service.py#L10-L109)
- [models.py](file://backend/llm/models.py#L5-L59)
- [models.py](file://backend/price_scout/models.py#L5-L117)
- [settings.py](file://backend/mysite/settings.py#L192-L196)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L120)
- [PriceScout.vue](file://frontend/src/views/llm/PriceScout.vue#L1-L193)
- [ModelSelect.vue](file://frontend/src/views/llm/components/ModelSelect.vue#L1-L144)
- [ModelConfig.vue](file://frontend/src/views/llm/components/ModelConfig.vue#L1-L117)
- [PriceList.vue](file://frontend/src/views/llm/components/PriceList.vue#L1-L221)
- [request.js](file://frontend/src/util/request.js#L1-L40)
- [router/index.js](file://frontend/src/router/index.js#L58-L82)

## 核心组件
- ChatService：封装LangChain ChatOpenAI客户端，负责消息格式转换、同步与流式调用通义千问。
- Django视图层：提供同步聊天、流式聊天、会话管理等接口；负责历史消息加载、消息持久化与错误处理。
- **新增：PriceScout视图层**：提供定价数据同步、模型查询、报价单创建与管理、Excel导出等接口。
- 数据模型：Conversation与Message，支持角色分类、时间排序与扩展元数据。
- **新增：PriceScout数据模型**：PricingCache、Quotation、QuotationItem、QueryHistory，支持定价缓存、报价单管理、查询历史记录。
- 前端组件：ChatBot.vue，负责输入、Markdown渲染、SSE流式接收、复制与重新生成等。
- **新增：PriceScout前端组件**：ModelSelect、ModelConfig、PriceList，提供完整的报价管理界面。

**章节来源**
- [chat_service.py](file://backend/llm/services/chat_service.py#L12-L120)
- [views.py](file://backend/llm/views.py#L17-L275)
- [views.py](file://backend/price_scout/views.py#L17-L260)
- [models.py](file://backend/llm/models.py#L5-L59)
- [models.py](file://backend/price_scout/models.py#L5-L117)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L120)
- [PriceScout.vue](file://frontend/src/views/llm/PriceScout.vue#L1-L193)
- [ModelSelect.vue](file://frontend/src/views/llm/components/ModelSelect.vue#L1-L144)
- [ModelConfig.vue](file://frontend/src/views/llm/components/ModelConfig.vue#L1-L117)
- [PriceList.vue](file://frontend/src/views/llm/components/PriceList.vue#L1-L221)

## 架构总览
后端以Django应用形式提供REST接口，前端通过fetch读取SSE或回退到同步请求，后端通过ChatService调用通义千问API，同时将对话历史持久化至数据库。**新增的PriceScout模块通过定时任务抓取阿里云定价数据，提供报价单管理功能**。

```mermaid
sequenceDiagram
participant FE as "前端 ChatBot.vue/PriceScout.vue"
participant AX as "request.js/Axios"
participant VW as "llm/views.py/price_scout/views.py 接口"
participant SV as "chat_service.py/quotation_service.py 业务逻辑"
participant QW as "通义千问API"
participant PS as "scraper_service.py 定价数据抓取"
participant DB as "数据库模型"
FE->>AX : POST /llm/chat/stream/ 或 /price-scout/quotation
AX->>VW : 请求转发
alt 流式接口
VW->>SV : chat_stream(messages, system_prompt)
SV->>QW : 流式调用
loop 逐块返回
QW-->>SV : 内容片段
SV-->>VW : 片段
VW-->>FE : data : {content}
end
VW-->>FE : data : {done, full_content}
VW->>DB : 保存assistant消息
else 报价单创建
VW->>SV : create_quotation(data)
SV->>PS : 抓取/更新定价数据
PS-->>SV : 定价数据
SV->>DB : 创建/更新报价单
SV-->>VW : 报价单详情
VW-->>FE : {code, data}
end
```

**图表来源**
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L279-L371)
- [PriceScout.vue](file://frontend/src/views/llm/PriceScout.vue#L109-L131)
- [views.py](file://backend/llm/views.py#L91-L170)
- [views.py](file://backend/price_scout/views.py#L135-L161)
- [chat_service.py](file://backend/llm/services/chat_service.py#L84-L108)
- [quotation_service.py](file://backend/price_scout/services/quotation_service.py#L10-L53)
- [scraper_service.py](file://backend/price_scout/services/scraper_service.py#L16-L55)
- [models.py](file://backend/llm/models.py#L30-L59)

## 详细组件分析

### ChatService服务与通义千问集成
- 初始化与延迟加载：通过配置项设置模型、温度、OpenAI兼容模式的API Key与Base URL，首次使用时构建ChatOpenAI客户端。
- 消息格式转换：将外部传入的字典消息列表转换为LangChain的SystemMessage/HumanMessage/AIMessage对象序列。
- 同步聊天：将系统提示词与历史消息合并后调用invoke，返回完整内容。
- 流式聊天：将系统提示词与历史消息合并后调用stream，逐块产出内容片段。

```mermaid
classDiagram
class ChatService {
+model : str
+temperature : float
-_client : ChatOpenAI
+client() ChatOpenAI
+chat(messages, system_prompt) str
+chat_stream(messages, system_prompt) Generator
-_convert_messages(messages) List
}
```

**图表来源**
- [chat_service.py](file://backend/llm/services/chat_service.py#L12-L120)

**章节来源**
- [chat_service.py](file://backend/llm/services/chat_service.py#L12-L38)
- [chat_service.py](file://backend/llm/services/chat_service.py#L40-L59)
- [chat_service.py](file://backend/llm/services/chat_service.py#L61-L83)
- [chat_service.py](file://backend/llm/services/chat_service.py#L84-L108)

### Django视图层与接口设计
- 同步聊天接口：校验消息、加载历史、调用ChatService.chat、保存消息、返回JSON。
- 流式聊天接口：使用SSE，逐块推送content，结束时推送done与full_content，保存assistant消息。
- 会话管理接口：创建会话、列出最近会话、按ID获取会话与消息、删除会话（软删除）。
- **新增：PriceScout视图层接口**：定价数据同步、模型查询、报价单创建与更新、报价单详情获取、Excel导出、报价单列表获取。
- 错误处理：JSON解析失败、LangChain不可用、通用异常均返回标准化错误响应。

```mermaid
flowchart TD
Start(["进入视图"]) --> Parse["解析请求体<br/>校验消息非空"]
Parse --> LoadConv{"是否提供conversation_id?"}
LoadConv -- 是 --> LoadMsgs["加载历史消息"]
LoadConv -- 否 --> AddUser["追加当前用户消息"]
LoadMsgs --> AddUser
AddUser --> LangChain{"LangChain可用?"}
LangChain -- 否 --> Err503["返回503提示安装依赖"]
LangChain -- 是 --> Mode{"选择模式"}
Mode -- 同步 --> SyncCall["ChatService.chat()"]
Mode -- 流式 --> StreamCall["ChatService.chat_stream()"]
Mode -- 报价单 --> QuotationCall["QuotationService.create_quotation()"]
SyncCall --> SaveSync["保存assistant消息"]
StreamCall --> SSE["StreamingHttpResponse(text/event-stream)"]
QuotationCall --> SaveQuotation["保存报价单"]
SaveSync --> Done(["返回JSON"])
SSE --> Done
SaveQuotation --> Done
```

**图表来源**
- [views.py](file://backend/llm/views.py#L17-L87)
- [views.py](file://backend/llm/views.py#L91-L170)
- [views.py](file://backend/llm/views.py#L172-L275)
- [views.py](file://backend/price_scout/views.py#L135-L161)

**章节来源**
- [views.py](file://backend/llm/views.py#L17-L87)
- [views.py](file://backend/llm/views.py#L91-L170)
- [views.py](file://backend/llm/views.py#L172-L275)
- [views.py](file://backend/price_scout/views.py#L17-L260)

### 数据模型与历史存储
- Conversation：用户外键、标题、创建/更新时间、激活状态。
- Message：角色枚举（user/assistant/system）、内容、创建时间、扩展元数据。
- 排序与索引：会话按更新时间倒序，消息按创建时间正序，便于展示最新对话与顺序消息。
- **新增：PricingCache**：定价数据缓存，包含数据源、分类、模型名称、定价详情、缓存时间。
- **新增：Quotation**：报价单，包含客户信息、报价日期、有效期、折扣、合计金额、状态等。
- **新增：QuotationItem**：报价单明细，关联定价缓存、配置参数、单价、小计金额。
- **新增：QueryHistory**：查询历史，记录查询类型、参数、结果数、状态、错误信息、耗时等。

```mermaid
erDiagram
CONVERSATION {
int id PK
int user_id FK
string title
datetime created_at
datetime updated_at
boolean is_active
}
MESSAGE {
int id PK
int conversation_id FK
string role
text content
datetime created_at
json metadata
}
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
string status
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
string status
text error_message
datetime created_at
int duration_ms
}
CONVERSATION ||--o{ MESSAGE : "messages"
QUOTATION ||--o{ QUOTATION_ITEM : "items"
PRICING_CACHE ||--o{ QUOTATION_ITEM : "items"
```

**图表来源**
- [models.py](file://backend/llm/models.py#L5-L59)
- [models.py](file://backend/price_scout/models.py#L5-L117)

**章节来源**
- [models.py](file://backend/llm/models.py#L5-L59)
- [models.py](file://backend/price_scout/models.py#L5-L117)

### 前端聊天界面功能
- 输入与快捷键：支持Enter发送、Shift+Enter换行；禁用状态下阻止发送。
- 流式SSE：使用fetch + ReadableStream读取SSE，按行解析data: JSON，增量更新assistant消息，滚动到底部。
- 回退策略：若SSE读取异常，自动回退到同步接口。
- Markdown渲染：使用marked解析，高亮代码块，提供复制代码块功能。
- 操作按钮：复制消息、重新生成（移除最后一条AI回复后再次请求）、停止生成（AbortController）。
- 时间戳与欢迎界面：显示消息时间，空对话展示示例问题卡片。

```mermaid
sequenceDiagram
participant UI as "ChatBot.vue"
participant NET as "fetch/readableStream"
participant API as "views.chat_stream"
participant SVC as "chat_service.chat_stream"
UI->>NET : POST /llm/chat/stream/ (带AUTHORIZATION)
NET->>API : 建立SSE连接
API->>SVC : 逐块调用
loop 逐块
SVC-->>API : 内容片段
API-->>NET : data : {content}
NET-->>UI : 更新assistant.content
end
API-->>NET : data : {done, full_content}
NET-->>UI : 结束，滚动到底部
UI->>UI : 若异常则回退到同步接口
```

**图表来源**
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L279-L371)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L373-L394)
- [views.py](file://backend/llm/views.py#L91-L170)
- [chat_service.py](file://backend/llm/services/chat_service.py#L84-L108)

**章节来源**
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L120)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L187-L244)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L279-L371)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L373-L394)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L396-L423)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L433-L440)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L442-L457)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L800-L882)

### 系统提示词配置与管理
- 默认系统提示词：模块内提供默认值，可在请求中覆盖。
- 提示词注入：在构建消息列表时，若提供system_prompt，则插入role为system的消息。
- 上下文管理：历史消息按顺序拼接，确保上下文连续性；支持按conversation_id加载已有历史。

**章节来源**
- [chat_service.py](file://backend/llm/services/chat_service.py#L110-L114)
- [views.py](file://backend/llm/views.py#L30-L38)
- [views.py](file://backend/llm/views.py#L102-L109)

### 聊天历史存储与检索
- 创建会话：支持匿名或登录用户关联，返回会话ID与时间。
- 列表与详情：最近会话列表（限定数量），按ID获取会话及全部消息。
- 删除会话：软删除（is_active=false），不影响消息数据。
- 持久化：流式接口在SSE完成后保存assistant消息；同步接口在返回后保存assistant消息。

**章节来源**
- [views.py](file://backend/llm/views.py#L172-L202)
- [views.py](file://backend/llm/views.py#L204-L226)
- [views.py](file://backend/llm/views.py#L228-L255)
- [views.py](file://backend/llm/views.py#L257-L275)
- [models.py](file://backend/llm/models.py#L5-L28)
- [models.py](file://backend/llm/models.py#L30-L59)

### WebSocket与实时传输
- 当前实现采用Server-Sent Events（SSE）进行流式传输，前端使用ReadableStream逐块解析。
- 未实现WebSocket长连接；如需WebSocket，可在现有接口基础上扩展，保持消息格式与错误处理一致。

**章节来源**
- [views.py](file://backend/llm/views.py#L91-L170)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L279-L371)

### 断线重连与回退策略
- 前端在SSE读取异常时，自动回退到同步接口，保证可用性。
- 停止生成：通过AbortController中断SSE读取，避免长时间占用。

**章节来源**
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L271-L277)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L364-L371)

### 安全与质量控制
- 鉴权：前端统一通过请求拦截器附加AUTHORIZATION头；后端JWT中间件参与认证（由settings启用）。
- 跨域：CORS允许所有来源与凭证，暴露自定义响应头。
- LangChain可用性：在导入失败时返回明确提示，避免未知错误。
- 错误处理：JSON解析失败、通用异常均有标准化响应。

**章节来源**
- [request.js](file://frontend/src/util/request.js#L1-L21)
- [settings.py](file://backend/mysite/settings.py#L58-L71)
- [settings.py](file://backend/mysite/settings.py#L71-L87)
- [views.py](file://backend/llm/views.py#L6-L13)
- [views.py](file://backend/llm/views.py#L83-L87)

## PriceScout价格比较模块

### 模块概述
PriceScout模块是一个完整的报价管理系统，集成了阿里云大模型定价数据的自动抓取、缓存、报价单创建与管理、Excel导出等功能。该模块通过三步向导式界面为用户提供便捷的报价管理体验。

### 核心功能架构
```mermaid
graph TB
subgraph "前端界面"
PS["PriceScout.vue<br/>三步向导主界面"]
MS["ModelSelect.vue<br/>模型选择"]
MC["ModelConfig.vue<br/>配置管理"]
PL["PriceList.vue<br/>价格清单"]
end
subgraph "后端服务"
VW["views.py<br/>API接口"]
QS["quotation_service.py<br/>报价单业务逻辑"]
SS["scraper_service.py<br/>数据抓取服务"]
ES["export_service.py<br/>Excel导出服务"]
end
subgraph "数据存储"
PC["PricingCache<br/>定价缓存"]
Q["Quotation<br/>报价单"]
QI["QuotationItem<br/>报价单明细"]
QH["QueryHistory<br/>查询历史"]
end
PS --> MS
PS --> MC
PS --> PL
MS --> VW
MC --> VW
PL --> VW
VW --> QS
QS --> SS
QS --> ES
QS --> PC
QS --> Q
QS --> QI
QS --> QH
```

**图表来源**
- [PriceScout.vue](file://frontend/src/views/llm/PriceScout.vue#L1-L193)
- [ModelSelect.vue](file://frontend/src/views/llm/components/ModelSelect.vue#L1-L144)
- [ModelConfig.vue](file://frontend/src/views/llm/components/ModelConfig.vue#L1-L117)
- [PriceList.vue](file://frontend/src/views/llm/components/PriceList.vue#L1-L221)
- [views.py](file://backend/price_scout/views.py#L17-L260)
- [quotation_service.py](file://backend/price_scout/services/quotation_service.py#L10-L93)
- [scraper_service.py](file://backend/price_scout/services/scraper_service.py#L9-L75)
- [export_service.py](file://backend/price_scout/services/export_service.py#L10-L109)
- [models.py](file://backend/price_scout/models.py#L5-L117)

### 三步向导工作流程
1. **模型选择阶段**：用户可以通过多种筛选条件（地域、品牌、能力）查找合适的AI模型，支持手动搜索和一键同步最新定价数据。
2. **配置管理阶段**：为选中的模型设置运行配置，包括并发数量、协议类型、内存管理、输出方式等参数。
3. **价格清单阶段**：填写客户信息、报价日期、有效期、折扣等基本信息，计算总价和折后价，支持Excel导出。

### 定价数据抓取与缓存
- **数据源**：自动从阿里云官方文档抓取大模型定价信息
- **数据解析**：解析HTML表格，提取模型名称、分类、输入/输出单价等关键信息
- **数据缓存**：将解析后的定价数据存储到PricingCache表，支持快速查询和历史版本管理
- **品牌识别**：自动识别通义千问、通义万相、通义百聆等品牌
- **能力分类**：根据分类信息自动归类为文本、语音、视觉等能力类型

### 报价单管理功能
- **报价单创建**：支持新建和编辑报价单，自动计算小计金额
- **批量操作**：支持多模型组合报价，自动汇总总价和折扣
- **Excel导出**：生成专业的报价单Excel文件，包含详细的报价信息和统计
- **状态管理**：报价单支持草稿和完成状态，便于工作流程管理
- **权限控制**：基于用户身份的报价单访问和管理权限

### 前端组件详解

#### ModelSelect组件
- **搜索功能**：支持按模型名称模糊搜索，实时过滤结果
- **筛选条件**：支持地域、品牌、能力的多维度筛选
- **数据同步**：提供一键同步最新定价数据的功能
- **选择管理**：支持多模型选择，便于批量报价

#### ModelConfig组件
- **配置面板**：为每个选中的模型提供独立的配置面板
- **并发设置**：支持10、50、100并发等预设选项
- **协议选择**：支持HTTP、gRPC、WebSocket等协议类型
- **内存管理**：提供标准和高级内存管理模式
- **输出方式**：支持流式输出和批量输出两种模式

#### PriceList组件
- **报价信息**：收集客户名称、报价日期、有效期、折扣等基本信息
- **价格计算**：实时计算小计金额、合计金额、折后金额
- **表格管理**：动态生成报价表格，支持小计金额的实时调整
- **统计汇总**：提供合计和折后价的自动计算和显示

**章节来源**
- [PriceScout.vue](file://frontend/src/views/llm/PriceScout.vue#L1-L193)
- [ModelSelect.vue](file://frontend/src/views/llm/components/ModelSelect.vue#L1-L144)
- [ModelConfig.vue](file://frontend/src/views/llm/components/ModelConfig.vue#L1-L117)
- [PriceList.vue](file://frontend/src/views/llm/components/PriceList.vue#L1-L221)
- [views.py](file://backend/price_scout/views.py#L17-L260)
- [quotation_service.py](file://backend/price_scout/services/quotation_service.py#L10-L93)
- [scraper_service.py](file://backend/price_scout/services/scraper_service.py#L9-L75)
- [export_service.py](file://backend/price_scout/services/export_service.py#L10-L109)
- [models.py](file://backend/price_scout/models.py#L5-L117)

## 依赖关系分析
- 后端依赖：Django、LangChain（OpenAI兼容）、MySQL（settings配置）、CORS、JWT中间件、BeautifulSoup、openpyxl。
- 前端依赖：Element Plus、marked、highlight.js、Axios、Vue 3 Composition API。
- **新增依赖**：requests用于网页抓取，lxml用于HTML解析，openpyxl用于Excel文件生成。

```mermaid
graph LR
FE["ChatBot.vue/PriceScout.vue"] --> AX["request.js"]
AX --> DJ["Django LLM/PriceScout视图"]
DJ --> CS["ChatService"]
CS --> QW["通义千问API"]
DJ --> DB["Conversation/Message"]
DJ --> PSV["PriceScout视图层"]
PSV --> QS["QuotationService"]
QS --> SS["ScraperService"]
QS --> ES["ExportService"]
QS --> DB2["PricingCache/Quotation/QuotationItem/QueryHistory"]
FE --> RT["router/index.js"]
```

**图表来源**
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L120)
- [PriceScout.vue](file://frontend/src/views/llm/PriceScout.vue#L1-L193)
- [request.js](file://frontend/src/util/request.js#L1-L40)
- [router/index.js](file://frontend/src/router/index.js#L58-L82)
- [views.py](file://backend/llm/views.py#L17-L170)
- [views.py](file://backend/price_scout/views.py#L17-L260)
- [chat_service.py](file://backend/llm/services/chat_service.py#L12-L38)
- [quotation_service.py](file://backend/price_scout/services/quotation_service.py#L10-L93)
- [models.py](file://backend/llm/models.py#L5-L59)
- [models.py](file://backend/price_scout/models.py#L5-L117)
- [settings.py](file://backend/mysite/settings.py#L192-L196)

**章节来源**
- [settings.py](file://backend/mysite/settings.py#L35-L56)
- [settings.py](file://backend/mysite/settings.py#L192-L196)
- [urls.py](file://backend/llm/urls.py#L9-L19)
- [urls.py](file://backend/price_scout/urls.py#L4-L11)
- [views.py](file://backend/llm/views.py#L17-L170)
- [views.py](file://backend/price_scout/views.py#L17-L260)
- [chat_service.py](file://backend/llm/services/chat_service.py#L12-L38)
- [quotation_service.py](file://backend/price_scout/services/quotation_service.py#L10-L93)
- [models.py](file://backend/llm/models.py#L5-L59)
- [models.py](file://backend/price_scout/models.py#L5-L117)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L120)
- [PriceScout.vue](file://frontend/src/views/llm/PriceScout.vue#L1-L193)
- [request.js](file://frontend/src/util/request.js#L1-L40)
- [router/index.js](file://frontend/src/router/index.js#L58-L82)

## 性能考虑
- 流式传输：SSE逐块推送，前端即时渲染，降低首屏等待时间。
- 延迟加载：ChatService客户端按需初始化，减少启动开销。
- 并发处理：当前接口未显式引入并发锁；建议在高并发场景下：
  - 对会话读写加锁或使用数据库事务，避免竞态。
  - 对LangChain调用增加超时与重试策略。
  - 对SSE连接进行心跳与断线检测，必要时实现指数退避重连。
  - 对Markdown渲染与代码高亮进行节流，避免频繁重排。
  - **新增：PriceScout模块的Excel导出操作应异步处理，避免阻塞主线程**。
  - **新增：定价数据抓取应设置合理的缓存策略，避免频繁网络请求**。
- 数据库：历史消息较多时，建议对conversation_id与created_at建立索引，优化查询。
- **新增：PriceScout模块的查询历史表应建立适当的索引，优化查询性能**。

## 故障排查指南
- 无法连接通义千问API
  - 检查环境变量QWEN_API_KEY、QWEN_BASE_URL、QWEN_DEFAULT_MODEL是否正确。
  - 确认网络可达DashScope兼容模式地址。
- LangChain未安装
  - 后端导入失败时会返回503，按提示安装langchain与langchain-openai。
- SSE读取异常
  - 前端捕获异常后自动回退到同步接口；检查后端SSE响应头与流式输出。
- 跨域问题
  - 确认CORS配置允许来源与凭证；前端Axios已附加AUTHORIZATION头。
- 会话历史缺失
  - 确认conversation_id有效；检查Message是否成功保存。
- **新增：PriceScout模块常见问题**
  - 定价数据同步失败：检查网络连接和阿里云官网可访问性
  - Excel导出异常：确认openpyxl库已安装，磁盘空间充足
  - 报价单保存失败：检查数据库连接和权限设置
  - 模型查询无结果：确认定价缓存是否有效，搜索条件是否合理

**章节来源**
- [.env.example](file://backend/.env.example#L5-L10)
- [settings.py](file://backend/mysite/settings.py#L192-L196)
- [views.py](file://backend/llm/views.py#L58-L64)
- [views.py](file://backend/llm/views.py#L158-L164)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L364-L371)
- [views.py](file://backend/price_scout/views.py#L17-L260)

## 结论
该模块以清晰的职责分离实现了与通义千问的集成：后端通过ChatService抽象模型调用与消息格式转换，提供同步与流式两种接口；前端以SSE实现实时交互并具备回退策略；数据模型支撑会话与消息的持久化。**新增的PriceScout模块进一步扩展了系统功能，提供了完整的报价管理解决方案，包括定价数据抓取、缓存管理、报价单创建与导出等功能**。整体架构简洁、可扩展性强，适合进一步引入RAG、工具调用与更丰富的安全过滤机制。

## 附录
- 配置项参考
  - QWEN_API_KEY：通义千问API密钥
  - QWEN_BASE_URL：DashScope兼容模式基础URL
  - QWEN_DEFAULT_MODEL：默认模型名称
- 前端路由
  - /llm/chat 映射到ChatBot.vue
  - **新增：/llm/price-scout 映射到PriceScout.vue**
  - **新增：/quotation 映射到PriceScout.vue**
  - **新增：/history 映射到PriceScout.vue**
- **新增：PriceScout API接口**
  - POST /price-scout/sync-pricing：同步定价数据
  - GET /price-scout/models：获取模型列表
  - POST /price-scout/quotation：创建或更新报价单
  - GET /price-scout/quotation/{id}：获取报价单详情
  - GET /price-scout/quotation/{id}/export：导出报价单Excel
  - GET /price-scout/quotations：获取报价单列表
- **新增：JWT认证配置**
  - SIMPLE_JWT：配置访问令牌和刷新令牌的生命周期
  - AUTH_HEADER_TYPES：设置认证头部类型为Bearer
- **新增：菜单权限系统**
  - 报价侠一级菜单：包含询价管理和历史记录两个二级菜单
  - 权限标识：price_scout:quotation:list 和 price_scout:history:list
  - 菜单图标：shopping-cart 和 time

**章节来源**
- [.env.example](file://backend/.env.example#L5-L10)
- [settings.py](file://backend/mysite/settings.py#L192-L196)
- [router/index.js](file://frontend/src/router/index.js#L58-L82)
- [urls.py](file://backend/price_scout/urls.py#L4-L11)
- [views.py](file://backend/price_scout/views.py#L17-L260)
- [init_price_scout_menu.py](file://backend/menu/management/commands/init_price_scout_menu.py#L1-L64)
- [requirements.txt](file://backend/requirements.txt#L1-L33)