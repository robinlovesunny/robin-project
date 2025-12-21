# LLM聊天机器人API

<cite>
**本文引用的文件**
- [backend/llm/views.py](file://backend/llm/views.py)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py)
- [backend/llm/models.py](file://backend/llm/models.py)
- [backend/llm/urls.py](file://backend/llm/urls.py)
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue)
- [frontend/src/util/request.js](file://frontend/src/util/request.js)
- [backend/user/middleware.py](file://backend/user/middleware.py)
- [backend/user/views.py](file://backend/user/views.py)
- [backend/mysite/settings.py](file://backend/mysite/settings.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件面向LLM聊天机器人模块的RESTful API，聚焦于/api/llm/路径下的接口，包括消息发送、对话历史查询、会话管理等能力。文档将结合后端ChatBotView与chat_service.py服务层，解释请求如何被转发至LLM引擎、对话上下文管理机制、异常处理流程（如模型超时、token限制），并提供与前端llm/ChatBot.vue组件的通信协议说明。同时给出curl调用示例，说明认证要求（JWT Token）与响应格式，最后提出性能瓶颈与优化建议。

## 项目结构
LLM模块位于Django应用backend/llm下，包含视图、服务、模型与URL路由；前端位于frontend/src/views/llm/ChatBot.vue，通过request.js统一发起HTTP请求；JWT认证由user中间件负责拦截校验。

```mermaid
graph TB
subgraph "后端"
V["views.py<br/>聊天与会话接口"]
S["services/chat_service.py<br/>LLM服务封装"]
M["models.py<br/>对话与消息模型"]
U["urls.py<br/>URL路由"]
MW["user/middleware.py<br/>JWT认证中间件"]
SET["mysite/settings.py<br/>Django设置"]
end
subgraph "前端"
F["ChatBot.vue<br/>聊天界面与SSE流式接收"]
REQ["request.js<br/>Axios封装与AUTH头注入"]
end
F --> REQ
REQ --> U
U --> V
V --> S
V --> M
SET --> MW
MW --> V
```

图表来源
- [backend/llm/views.py](file://backend/llm/views.py#L1-L275)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)
- [backend/llm/urls.py](file://backend/llm/urls.py#L1-L20)
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L414)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L1-L190)

章节来源
- [backend/llm/views.py](file://backend/llm/views.py#L1-L275)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)
- [backend/llm/urls.py](file://backend/llm/urls.py#L1-L20)
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L414)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L1-L190)

## 核心组件
- 视图层（views.py）：提供同步聊天、流式聊天、创建会话、列出会话、获取会话详情、删除会话等接口。
- 服务层（chat_service.py）：封装LangChain与通义千问（Qwen）交互，支持同步与流式输出。
- 模型层（models.py）：Conversation与Message模型，支撑会话与消息持久化。
- 前端组件（ChatBot.vue）：负责UI渲染、消息拼接、SSE流式接收与回退到同步请求。
- 认证中间件（user/middleware.py）：对非白名单路径进行JWT校验。
- Axios封装（request.js）：自动注入AUTHORIZATION头，统一请求/响应处理。

章节来源
- [backend/llm/views.py](file://backend/llm/views.py#L1-L275)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L414)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)

## 架构总览
后端通过Django URL路由映射到LLM视图函数，视图函数调用ChatService与LLM引擎交互；对话上下文通过数据库模型进行持久化；前端通过SSE流式接收AI回复，失败时回退到同步JSON响应；JWT中间件对除白名单外的请求进行认证拦截。

```mermaid
sequenceDiagram
participant FE as "前端 ChatBot.vue"
participant AX as "request.js"
participant DJ as "Django路由 llm/urls.py"
participant VW as "视图 views.py"
participant SV as "服务 chat_service.py"
participant DB as "模型 models.py"
participant LLM as "通义千问引擎"
FE->>AX : 发起POST /llm/chat/stream/ 或 /llm/chat/
AX->>DJ : 自动注入AUTHORIZATION头
DJ->>VW : 路由到chat或chat_stream
VW->>DB : 加载历史消息可选
VW->>SV : chat 或 chat_stream
SV->>LLM : invoke/ stream
LLM-->>SV : 文本片段或完整回复
SV-->>VW : 返回内容
VW->>DB : 保存用户与助手消息可选
alt 流式
VW-->>FE : text/event-stream
else 同步
VW-->>FE : JSON {code,message,data}
end
```

图表来源
- [backend/llm/urls.py](file://backend/llm/urls.py#L1-L20)
- [backend/llm/views.py](file://backend/llm/views.py#L1-L275)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L414)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)

## 详细组件分析

### 接口定义与请求/响应规范
- 基础路径：/llm
- 认证要求：除白名单外，均需在请求头中携带AUTHORIZATION（JWT Token）

1) 同步聊天
- 方法与路径：POST /llm/chat/
- 请求体字段
  - message: 字符串，必填，用户消息
  - conversation_id: 整数，可选，对话ID
  - system_prompt: 字符串，可选，系统提示词
- 成功响应
  - code: 200
  - message: "success"
  - data.content: 字符串，AI完整回复
  - data.conversation_id: 整数或null，会话ID（若创建了会话）
- 失败响应
  - 400：消息为空、JSON无效
  - 500：服务器错误
  - 503：LangChain未安装

2) 流式聊天（SSE）
- 方法与路径：POST /llm/chat/stream/
- 请求体字段同上
- 成功响应
  - Content-Type: text/event-stream
  - data: {content: 字符串片段}
  - data: {done: true, full_content: 完整回复}
  - data: {error: 错误信息}
- 失败响应
  - 400：消息为空、JSON无效
  - 500：服务器错误

3) 会话管理
- 创建会话：POST /llm/conversations/create/
  - 请求体：title: 字符串，可选
  - 响应：id、title、created_at
- 列出会话：GET /llm/conversations/
  - 响应：最多20条活动会话
- 获取会话详情：GET /llm/conversations/{id}/
  - 响应：id、title、messages[]
- 删除会话：DELETE /llm/conversations/{id}/delete/
  - 响应：删除成功

章节来源
- [backend/llm/views.py](file://backend/llm/views.py#L1-L275)
- [backend/llm/urls.py](file://backend/llm/urls.py#L1-L20)

### 请求转发与上下文管理
- 上下文加载：当提供conversation_id时，从Conversation与Message模型加载历史消息，按时间顺序拼接为messages_history。
- 系统提示词：可选传入system_prompt，作为system角色消息加入消息序列。
- 同步与流式：chat()返回完整回复；chat_stream()逐块返回回复片段。
- 保存消息：同步接口在保存后返回conversation_id；流式接口在完成后保存助手回复。

```mermaid
flowchart TD
Start(["进入视图"]) --> Parse["解析请求体<br/>message, conversation_id, system_prompt"]
Parse --> HasConv{"是否提供conversation_id?"}
HasConv --> |是| Load["查询Conversation与Message历史"]
HasConv --> |否| NewMsg["仅包含当前用户消息"]
Load --> Append["追加当前用户消息"]
NewMsg --> Append
Append --> CallSvc["调用ChatService.chat 或 chat_stream"]
CallSvc --> Save{"是否保存消息?"}
Save --> |是| Persist["写入Message记录"]
Save --> |否| Skip["跳过保存"]
Persist --> Resp["返回JSON或SSE"]
Skip --> Resp
Resp --> End(["结束"])
```

图表来源
- [backend/llm/views.py](file://backend/llm/views.py#L1-L275)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)

章节来源
- [backend/llm/views.py](file://backend/llm/views.py#L1-L275)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)

### 异常处理流程
- JSON解析错误：返回400
- LangChain不可用：返回503
- 通用异常：返回500
- SSE异常：向前端发送data: {error: ...}

```mermaid
flowchart TD
Enter(["进入视图"]) --> TryParse["尝试解析JSON"]
TryParse --> ParseOK{"解析成功?"}
ParseOK --> |否| Err400["返回400"]
ParseOK --> |是| CheckLC{"LangChain可用?"}
CheckLC --> |否| Err503["返回503"]
CheckLC --> |是| TryCall["调用服务层"]
TryCall --> CallOK{"调用成功?"}
CallOK --> |否| Err500["返回500"]
CallOK --> |是| Done["返回结果"]
```

图表来源
- [backend/llm/views.py](file://backend/llm/views.py#L1-L275)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)

章节来源
- [backend/llm/views.py](file://backend/llm/views.py#L1-L275)

### 前端通信协议
- SSE流式接收：前端使用fetch读取ReadableStream，逐行解析data: JSON，增量更新assistant消息；收到done时停止加载。
- 回退机制：流式失败时回退到同步接口，使用request.js封装的POST /llm/chat/。
- 认证头：request.js在请求前自动注入AUTHORIZATION头，ChatBot.vue也显式附加AUTHORIZATION。

```mermaid
sequenceDiagram
participant FE as "ChatBot.vue"
participant AX as "request.js"
participant SV as "views.py(chat_stream)"
participant CL as "浏览器SSE Reader"
FE->>AX : fetch('/llm/chat/stream/', {headers : AUTHORIZATION})
AX->>SV : POST /llm/chat/stream/
SV-->>CL : text/event-stream
loop 读取data行
CL->>FE : {content} 累积显示
CL->>FE : {done} 结束加载
CL->>FE : {error} 显示错误
end
note over FE : 若SSE失败，回退到 /llm/chat/ 同步接口
```

图表来源
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L414)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)
- [backend/llm/views.py](file://backend/llm/views.py#L1-L275)

章节来源
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L414)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)

### curl调用示例
- 同步接口
  - curl -X POST http://localhost:8000/llm/chat/ -H "Content-Type: application/json" -H "AUTHORIZATION: <你的JWT Token>" -d '{"message":"你好","conversation_id":1}'
- 流式接口
  - curl -N -X POST http://localhost:8000/llm/chat/stream/ -H "Content-Type: application/json" -H "AUTHORIZATION: <你的JWT Token>" -d '{"message":"你好","conversation_id":1}'
- 创建会话
  - curl -X POST http://localhost:8000/llm/conversations/create/ -H "Content-Type: application/json" -H "AUTHORIZATION: <你的JWT Token>" -d '{"title":"新对话"}'
- 列出会话
  - curl http://localhost:8000/llm/conversations/ -H "AUTHORIZATION: <你的JWT Token>"
- 获取会话详情
  - curl http://localhost:8000/llm/conversations/1/ -H "AUTHORIZATION: <你的JWT Token>"
- 删除会话
  - curl -X DELETE http://localhost:8000/llm/conversations/1/delete/ -H "AUTHORIZATION: <你的JWT Token>"

章节来源
- [backend/llm/urls.py](file://backend/llm/urls.py#L1-L20)
- [backend/llm/views.py](file://backend/llm/views.py#L1-L275)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)

## 依赖关系分析
- 视图依赖服务层与模型层，服务层依赖LangChain与通义千问SDK。
- URL路由将/api/llm/*映射到对应视图函数。
- 认证中间件对非白名单路径进行JWT校验，白名单包含/user/login与/user/captcha等。
- 前端通过request.js统一注入AUTHORIZATION头，ChatBot.vue同时显式附加AUTHORIZATION。

```mermaid
graph LR
FE["ChatBot.vue"] --> REQ["request.js"]
REQ --> URLS["llm/urls.py"]
URLS --> VIEWS["views.py"]
VIEWS --> SVC["chat_service.py"]
VIEWS --> MODELS["models.py"]
SET["settings.py"] --> MW["JwtAuthenticationMiddleware"]
MW --> VIEWS
```

图表来源
- [backend/llm/urls.py](file://backend/llm/urls.py#L1-L20)
- [backend/llm/views.py](file://backend/llm/views.py#L1-L275)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L414)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L1-L190)

章节来源
- [backend/llm/urls.py](file://backend/llm/urls.py#L1-L20)
- [backend/llm/views.py](file://backend/llm/views.py#L1-L275)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L414)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/mysite/settings.py](file://backend/mysite/settings.py#L1-L190)

## 性能考虑
- 消息压缩与上下文裁剪
  - 建议对历史消息进行长度限制与摘要策略，避免上下文过长导致延迟与成本上升。
- 缓存策略
  - 对热点会话的系统提示词与常用模板进行缓存；对LLM响应进行短期缓存（需注意内容时效性）。
- SSE与网络优化
  - 使用浏览器SSE可实现低延迟增量展示；建议在高并发场景下配合反向代理（如Nginx）开启缓冲与keep-alive优化。
- 数据库写入
  - 流式接口在完成后才写入助手消息，减少重复写入；可考虑批量写入或异步任务队列。
- 模型参数
  - 通过服务层构造ChatService时可调整温度等参数以平衡稳定性与创造性。
- 前端渲染
  - ChatBot.vue采用增量更新，避免全量重绘；可进一步使用虚拟滚动处理长对话。

[本节为通用性能建议，不直接分析具体文件]

## 故障排查指南
- 认证失败
  - 现象：返回401或中间件拦截提示
  - 排查：确认AUTHORIZATION头是否正确注入；检查JWT是否过期或无效
- LangChain未安装
  - 现象：返回503，提示安装langchain与langchain-openai
  - 排查：安装依赖后重启服务
- JSON格式错误
  - 现象：返回400
  - 排查：检查请求体是否为合法JSON
- SSE异常
  - 现象：前端收到data: {error}
  - 排查：查看后端异常栈与网络连接状态
- 会话不存在
  - 现象：获取会话或删除会话返回404
  - 排查：确认conversation_id是否正确

章节来源
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [backend/llm/views.py](file://backend/llm/views.py#L1-L275)

## 结论
本LLM聊天机器人API通过清晰的视图与服务分层、完善的会话与消息模型、以及前后端一致的SSE/Sync协议，实现了稳定的消息发送与对话管理能力。JWT认证中间件保障了接口安全性；前端具备良好的回退与错误提示机制。后续可在上下文裁剪、缓存与异步写入等方面持续优化，以提升整体性能与用户体验。

[本节为总结性内容，不直接分析具体文件]

## 附录

### 认证与白名单
- 白名单路径：/user/login、/user/captcha
- 中间件：JwtAuthenticationMiddleware对除白名单外路径进行JWT校验
- 前端：request.js与ChatBot.vue均注入AUTHORIZATION头

章节来源
- [backend/user/middleware.py](file://backend/user/middleware.py#L1-L40)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L414)

### 数据模型概览
```mermaid
erDiagram
CONVERSATION {
int id PK
varchar title
datetime created_at
datetime updated_at
boolean is_active
}
MESSAGE {
int id PK
int conversation_id FK
enum role
text content
datetime created_at
json metadata
}
CONVERSATION ||--o{ MESSAGE : "包含"
```

图表来源
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)