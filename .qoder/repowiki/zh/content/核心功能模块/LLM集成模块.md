# LLM集成模块

<cite>
**本文引用的文件**
- [chat_service.py](file://backend/llm/services/chat_service.py)
- [views.py](file://backend/llm/views.py)
- [urls.py](file://backend/llm/urls.py)
- [models.py](file://backend/llm/models.py)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue)
- [request.js](file://frontend/src/util/request.js)
- [settings.py](file://backend/mysite/settings.py)
- [middleware.py](file://backend/user/middleware.py)
- [requirements.txt](file://backend/requirements.txt)
- [.env.example](file://backend/.env.example)
</cite>

## 更新摘要
**变更内容**
- 更新了`chat_service.py`中API密钥、基础URL和默认模型的配置方式，现在通过Django settings从环境变量加载
- 新增了`settings.py`中`QWEN_API_KEY`、`QWEN_BASE_URL`和`QWEN_DEFAULT_MODEL`配置项的说明
- 更新了安全边界控制章节，强调环境变量管理的安全性优势
- 在附录中添加了`.env.example`文件作为配置参考
- **新增了智能聊天界面的欢迎屏、建议提示词功能的说明**
- **新增了前端Markdown渲染与代码高亮功能的实现细节**
- **新增了消息复制、重新生成和停止生成等交互功能的描述**

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考量](#性能考量)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件面向LLM集成模块，围绕后端chat_service.py中基于LangChain调用通义千问（OpenAI兼容模式）的实现，系统梳理API密钥管理、提示词工程、流式响应处理与上下文记忆机制；同时说明后端llm/views.py如何封装聊天接口并处理会话状态，确保与前端ChatBot.vue的SSE/HTTP长轮询通信兼容；最后描述前端组件的UI交互设计与数据链路，并给出超时、限流、模型调用失败等异常处理建议以及安全边界控制策略。

## 项目结构
- 后端模块位于 backend/llm，包含服务层、视图层、URL路由与模型定义。
- 前端模块位于 frontend/src/views/llm，包含ChatBot.vue聊天界面。
- 中间件与设置位于 backend/user 与 backend/mysite，负责JWT认证与CORS配置。

```mermaid
graph TB
subgraph "后端"
A["llm/services/chat_service.py<br/>LangChain服务"]
B["llm/views.py<br/>聊天接口"]
C["llm/urls.py<br/>路由映射"]
D["llm/models.py<br/>对话与消息模型"]
E["mysite/settings.py<br/>CORS/中间件"]
F["user/middleware.py<br/>JWT认证中间件"]
end
subgraph "前端"
G["frontend/src/views/llm/ChatBot.vue<br/>聊天界面"]
H["frontend/src/util/request.js<br/>Axios封装"]
end
G --> |"SSE/HTTP请求"| B
H --> |"统一拦截器"| B
B --> |"调用"| A
B --> |"读写"| D
C --> B
E --> F
F --> B
```

图表来源
- [chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)
- [views.py](file://backend/llm/views.py#L1-L275)
- [urls.py](file://backend/llm/urls.py#L1-L20)
- [models.py](file://backend/llm/models.py#L1-L59)
- [settings.py](file://backend/mysite/settings.py#L1-L191)
- [middleware.py](file://backend/user/middleware.py#L1-L40)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L385)
- [request.js](file://frontend/src/util/request.js#L1-L134)

章节来源
- [urls.py](file://backend/llm/urls.py#L1-L20)
- [settings.py](file://backend/mysite/settings.py#L1-L191)

## 核心组件
- LangChain服务层：封装ChatOpenAI客户端、消息格式转换、同步与流式调用。
- 视图层：提供同步聊天、流式聊天、对话管理接口；处理会话状态与持久化。
- 前端组件：实现消息气泡布局、加载状态、错误提示与清空对话功能；兼容SSE与HTTP回退。
- 认证与CORS：JWT中间件与CORS配置，保障跨域与鉴权。

章节来源
- [chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)
- [views.py](file://backend/llm/views.py#L1-L275)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L385)
- [middleware.py](file://backend/user/middleware.py#L1-L40)
- [settings.py](file://backend/mysite/settings.py#L1-L191)

## 架构总览
后端通过Django视图接收前端请求，按需加载LangChain服务，构建消息历史并调用通义千问模型；同步接口返回完整回复，流式接口以SSE推送增量内容；前端通过SSE实时渲染，失败时回退到HTTP同步请求。对话历史持久化至数据库，支持分页与查询。

```mermaid
sequenceDiagram
participant FE as "前端 ChatBot.vue"
participant AX as "Axios request.js"
participant VW as "后端 views.py"
participant SV as "LangChain chat_service.py"
participant DB as "数据库 models.py"
FE->>AX : "POST /llm/chat/stream/"
AX->>VW : "SSE请求"
VW->>SV : "chat_stream(messages, system_prompt)"
SV-->>VW : "逐块返回内容"
VW-->>AX : "SSE data : {content}"
AX-->>FE : "事件流推送"
FE->>FE : "渲染消息气泡/打字指示器"
FE->>AX : "POST /llm/chat/回退"
AX->>VW : "同步请求"
VW->>SV : "chat(messages, system_prompt)"
SV-->>VW : "完整回复"
VW->>DB : "保存消息可选"
VW-->>AX : "JSON {content}"
AX-->>FE : "渲染最终回复"
```

图表来源
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L113-L176)
- [request.js](file://frontend/src/util/request.js#L1-L134)
- [views.py](file://backend/llm/views.py#L91-L169)
- [chat_service.py](file://backend/llm/services/chat_service.py#L88-L112)
- [models.py](file://backend/llm/models.py#L1-L59)

## 详细组件分析

### LangChain服务层（chat_service.py）
- API密钥管理
  - **已更新**：服务不再硬编码API密钥与基础URL，而是通过Django settings从环境变量加载。`QWEN_API_KEY`、`QWEN_BASE_URL`和`QWEN_DEFAULT_MODEL`在`settings.py`中定义，并通过`decouple.config`从环境变量读取，提升了安全性和部署灵活性。
- 提示词工程
  - 支持传入system_prompt作为系统提示词，自动拼接至消息列表顶部，影响模型行为。
- 流式响应处理
  - 通过ChatOpenAI的stream接口逐块返回内容，前端可实时渲染。
- 上下文记忆机制
  - 服务不维护会话状态，上下文记忆由调用方（views）在请求阶段构建并传递。

```mermaid
classDiagram
class ChatService {
+model : str
+temperature : float
-_client : ChatOpenAI
+client ChatOpenAI
+chat(messages, system_prompt) str
+chat_stream(messages, system_prompt) Generator
-_convert_messages(messages) List
}
class ChatOpenAI {
+invoke(messages) AIMessage
+stream(messages) Generator
}
ChatService --> ChatOpenAI : "使用"
```

图表来源
- [chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)

章节来源
- [chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)

### 后端视图层（llm/views.py）
- 接口职责
  - 同步聊天：接收用户消息与可选conversation_id，加载历史消息，调用ChatService.chat，保存消息并返回完整回复。
  - 流式聊天：使用StreamingHttpResponse与SSE格式推送增量内容，完成后保存助手回复。
  - 对话管理：创建、列出、获取、删除对话。
- 会话状态与持久化
  - 若提供conversation_id，则从数据库加载历史消息并追加当前用户消息；保存用户消息与助手回复。
- 错误处理
  - JSON解析失败、LangChain不可用、通用异常均返回结构化错误码与消息。
- 安全与鉴权
  - JWT中间件对非白名单路径进行校验；前端通过请求拦截器携带AUTHORIZATION头。

```mermaid
flowchart TD
Start(["进入 chat 或 chat_stream"]) --> Parse["解析请求体<br/>message/conversation_id/system_prompt"]
Parse --> Validate{"message为空？"}
Validate -- 是 --> Err400["返回400错误"]
Validate -- 否 --> LoadHist["加载历史消息可选"]
LoadHist --> AppendCur["追加当前用户消息"]
AppendCur --> CheckLC{"LangChain可用？"}
CheckLC -- 否 --> Err503["返回503提示安装依赖"]
CheckLC -- 是 --> CallSvc["调用ChatService.chat/chat_stream"]
CallSvc --> SaveMsg["保存消息可选"]
SaveMsg --> Resp["返回JSON/SSE响应"]
Err400 --> End(["结束"])
Err503 --> End
Resp --> End
```

图表来源
- [views.py](file://backend/llm/views.py#L17-L86)
- [views.py](file://backend/llm/views.py#L89-L169)

章节来源
- [views.py](file://backend/llm/views.py#L1-L275)

### 前端组件（ChatBot.vue）
- UI交互设计
  - 消息气泡：用户与助手分别位于左右两侧，内容区采用不同背景色与边框区分。
  - 加载状态：显示打字指示器，滚动至底部。
  - 错误提示：捕获异常后弹出错误消息。
  - 清空对话：可通过删除会话接口实现（当前组件未直接暴露该操作，但后端提供删除接口）。
- 通信兼容性
  - 优先使用SSE流式接口；若失败则回退到HTTP同步接口。
  - 通过fetch读取ReadableStream并解析SSE事件，逐段更新助手消息。
- 数据链路
  - 用户输入触发sendMessage，构造assistant占位消息，调用streamChat；成功后更新conversationId（若有）。

```mermaid
sequenceDiagram
participant UI as "ChatBot.vue"
participant NET as "浏览器网络"
participant SV as "后端 views.py"
participant Svc as "ChatService"
UI->>UI : "用户输入/按键事件"
UI->>UI : "添加用户消息到列表"
UI->>NET : "POST /llm/chat/stream/SSE"
NET->>SV : "SSE请求"
SV->>Svc : "chat_stream(messages, system_prompt)"
Svc-->>SV : "增量内容"
SV-->>NET : "SSE data : {content}"
NET-->>UI : "事件流推送"
UI->>UI : "追加助手消息/滚动底部"
UI->>NET : "SSE done/full_content"
UI->>UI : "停止加载/更新conversationId"
UI->>NET : "回退POST /llm/chat/同步"
NET->>SV : "同步请求"
SV-->>NET : "JSON {content}"
NET-->>UI : "渲染最终回复"
```

图表来源
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L85-L176)
- [views.py](file://backend/llm/views.py#L91-L169)
- [chat_service.py](file://backend/llm/services/chat_service.py#L88-L112)

章节来源
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L385)
- [request.js](file://frontend/src/util/request.js#L1-L134)

#### 欢迎屏与建议提示词
- **欢迎屏设计**：当消息列表为空时，显示欢迎界面，包含AI头像、欢迎标题和副标题，为用户提供直观的初始体验。
- **建议提示词**：在欢迎界面展示四个示例问题卡片，分别对应代码编写、概念解释、日常对话和建议获取等常见场景。用户点击卡片后，问题文本会自动填充到输入框并触发发送，降低新用户使用门槛。
- **实现细节**：欢迎屏通过`v-if="messages.length === 0"`条件渲染，示例问题在data中定义为`[suggestions](file://frontend/src/views/llm/ChatBot.vue#L171-L176)`数组，包含图标、标题和实际问题文本。

**更新** 新增了欢迎屏与建议提示词功能，提升用户体验和交互引导。

**Section sources**
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L18-L36)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L171-L176)

#### Markdown渲染与代码高亮
- **Markdown解析**：使用`marked`库将AI回复中的Markdown语法转换为HTML，支持加粗、斜体、列表、链接等基本格式。
- **代码高亮**：集成`highlight.js`库，对代码块进行语法高亮。在`marked.setOptions`中配置`highlight`函数，根据代码语言调用`hljs.highlight`进行高亮渲染。
- **样式配置**：引入`github.css`作为代码高亮的主题样式，确保代码块具有良好的可读性。
- **安全处理**：通过`escapeHtml`方法对用户输入进行HTML转义，防止XSS攻击。

**更新** 新增了Markdown渲染与代码高亮功能，提升AI回复的可读性和专业性。

**Section sources**
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L140-L159)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L397-L409)

#### 消息操作功能
- **消息复制**：在AI回复的消息气泡中提供"复制"按钮，用户点击后调用`navigator.clipboard.writeText`将消息内容复制到剪贴板，并显示成功提示。
- **重新生成**：在最后一条AI回复的消息气泡中提供"重新生成"按钮，点击后移除当前回复并使用最后一条用户消息重新发起请求，允许用户获取不同的回答。
- **停止生成**：在AI正在生成回复时，显示"停止生成"按钮，用户点击后调用`AbortController.abort()`中断SSE流，停止内容生成。
- **加载状态**：在AI回复生成过程中，显示"正在思考..."的加载动画，包含三个跳动的圆点和文字提示，提升用户体验。

**更新** 新增了消息复制、重新生成和停止生成等交互功能，增强用户对聊天过程的控制力。

**Section sources**
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L71-L87)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L95-L104)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L246-L267)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L270-L276)

### 数据模型（llm/models.py）
- Conversation：对话会话，关联用户、标题、创建/更新时间、激活状态。
- Message：消息实体，包含角色（user/assistant/system）、内容与元数据，外键关联Conversation。
- 用途：支撑对话历史加载与保存，便于后续扩展RAG与工具调用。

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
json metadata
datetime created_at
}
CONVERSATION ||--o{ MESSAGE : "messages"
```

图表来源
- [models.py](file://backend/llm/models.py#L1-L59)

章节来源
- [models.py](file://backend/llm/models.py#L1-L59)

## 依赖关系分析
- 后端依赖
  - LangChain与OpenAI兼容客户端：用于模型调用与流式输出。
  - Django视图依赖LangChain服务与数据库模型。
  - CORS与JWT中间件保障跨域与鉴权。
- 前端依赖
  - Axios封装统一设置超时与AUTHORIZATION头；ChatBot.vue通过fetch+SSE消费后端流式接口。

```mermaid
graph LR
Req["requirements.txt<br/>langchain/langchain-openai/openai"] --> SVC["chat_service.py"]
SVC --> VIEWS["views.py"]
VIEWS --> MODELS["models.py"]
SETTINGS["settings.py<br/>CORS/JWT中间件"] --> MIDDLE["user/middleware.py"]
MIDDLE --> VIEWS
FRONT["ChatBot.vue"] --> VIEWS
REQJS["request.js"] --> FRONT
```

图表来源
- [requirements.txt](file://backend/requirements.txt#L1-L18)
- [chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)
- [views.py](file://backend/llm/views.py#L1-L275)
- [models.py](file://backend/llm/models.py#L1-L59)
- [settings.py](file://backend/mysite/settings.py#L1-L191)
- [middleware.py](file://backend/user/middleware.py#L1-L40)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L1-L385)
- [request.js](file://frontend/src/util/request.js#L1-L134)

章节来源
- [requirements.txt](file://backend/requirements.txt#L1-L18)
- [settings.py](file://backend/mysite/settings.py#L1-L191)

## 性能考量
- 流式传输
  - SSE逐块推送，前端即时渲染，降低首屏等待时间；注意浏览器对SSE的缓冲与断线重连策略。
- 并发与资源
  - ChatOpenAI客户端按需延迟初始化，避免启动即占用资源；流式调用需关注内存与连接池。
- 超时与重试
  - 前端Axios默认超时较短，建议根据业务场景调整；SSE读取循环需处理中断与恢复。
- 数据库写入
  - 流式完成后才保存助手回复，减少重复写入；可考虑批量写入优化。

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
- LangChain未安装
  - 现象：后端返回503提示安装依赖。
  - 处理：安装requirements.txt中相关依赖。
- JSON解析错误
  - 现象：后端返回400提示无效JSON。
  - 处理：检查前端请求体格式与Content-Type。
- 模型调用失败
  - 现象：SSE事件包含error字段或同步接口返回500。
  - 处理：查看后端异常栈；确认API密钥、基础URL与网络连通性。
- 会话状态异常
  - 现象：历史消息缺失或重复。
  - 处理：确认conversation_id存在且未被删除；检查数据库记录。
- 前端SSE失败回退
  - 现象：流式接口异常，自动切换到同步接口。
  - 处理：观察同步接口响应；检查网络与后端日志。

章节来源
- [views.py](file://backend/llm/views.py#L17-L86)
- [views.py](file://backend/llm/views.py#L89-L169)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L113-L176)
- [request.js](file://frontend/src/util/request.js#L1-L134)

## 结论
本模块以LangChain为桥梁，将通义千问模型接入Django后端，提供同步与流式两种聊天接口，并通过数据库模型实现上下文记忆与对话管理。前端通过SSE实现近实时的交互体验，具备良好的回退机制。建议在生产环境中完善密钥管理、鉴权与限流策略，强化安全边界控制，提升稳定性与可观测性。

[本节为总结性内容，不直接分析具体文件]

## 附录

### API定义与调用规范
- 同步聊天
  - 方法：POST
  - 路径：/llm/chat/
  - 请求体：包含message、conversation_id（可选）、system_prompt（可选）
  - 响应：包含code、message、data（含content与conversation_id）
- 流式聊天
  - 方法：POST
  - 路径：/llm/chat/stream/
  - 请求体：同上
  - 响应：SSE事件流，data字段包含content增量与done/full_content收尾字段
- 对话管理
  - 创建：POST /llm/conversations/create/
  - 列表：GET /llm/conversations/
  - 获取：GET /llm/conversations/{id}/
  - 删除：DELETE /llm/conversations/{id}/delete/

章节来源
- [views.py](file://backend/llm/views.py#L17-L86)
- [views.py](file://backend/llm/views.py#L89-L169)
- [urls.py](file://backend/llm/urls.py#L1-L20)

### 安全边界与提示词注入防护
- 密钥与配置
  - **已更新**：API密钥、基础URL和默认模型现在通过环境变量管理，避免了硬编码带来的安全风险。配置在`settings.py`中通过`decouple.config`从环境变量加载，并在`.env.example`文件中提供了配置模板。这种分离配置的方式提升了部署灵活性和安全性。
- 提示词工程
  - 使用system_prompt限定角色与任务边界，避免越权指令；对用户输入进行最小必要清洗与长度限制。
- 传输与鉴权
  - 前端通过AUTHORIZATION头携带JWT；后端JWT中间件拦截非白名单路径，防止未授权访问。
- CORS与跨域
  - settings中开启CORS并允许凭证，注意生产环境限制来源域名，避免过度放行。

章节来源
- [chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)
- [middleware.py](file://backend/user/middleware.py#L1-L40)
- [settings.py](file://backend/mysite/settings.py#L1-L191)
- [.env.example](file://backend/.env.example)