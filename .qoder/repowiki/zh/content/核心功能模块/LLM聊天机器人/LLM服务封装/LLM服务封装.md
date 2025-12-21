# LLM服务封装

<cite>
**本文引用的文件**
- [chat_service.py](file://backend/llm/services/chat_service.py)
- [views.py](file://backend/llm/views.py)
- [urls.py](file://backend/llm/urls.py)
- [models.py](file://backend/llm/models.py)
- [settings.py](file://backend/mysite/settings.py)
- [requirements.txt](file://backend/requirements.txt)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue)
</cite>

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
本文件围绕 ChatService 类展开，系统性说明其技术实现与集成方式，重点覆盖：
- 如何通过 LangChain 的 ChatOpenAI 集成阿里云通义千问 API（含 API_KEY、BASE_URL 等配置项）
- 延迟加载机制（@property client）对资源使用的优化
- _convert_messages 方法如何将前端传入的字典消息列表转换为 LangChain 的 SystemMessage、HumanMessage、AIMessage 对象
- chat 同步方法与 chat_stream 流式方法的实现差异，以及 streaming=True 参数与生成器模式的应用
- DEFAULT_SYSTEM_PROMPT 的默认提示词设计及其可扩展性

## 项目结构
LLM 模块采用“Django 应用 + LangChain 服务”的分层组织：
- 视图层：提供 REST 接口，负责请求解析、历史对话加载、响应封装
- 服务层：封装 ChatService，统一与大模型交互
- 模型层：存储对话与消息历史，支持后续扩展 RAG/工具链
- 前端：通过 SSE 实时接收流式响应，实现近实时的对话体验

```mermaid
graph TB
FE["前端 ChatBot.vue"] --> V1["后端视图 views.chat"]
FE --> V2["后端视图 views.chat_stream"]
V1 --> S["服务 ChatService"]
V2 --> S
S --> LC["LangChain ChatOpenAI"]
LC --> QW["通义千问兼容接口<br/>BASE_URL/API_KEY"]
S --> M["模型 Conversation/Message"]
```

图表来源
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L134-L197)
- [views.py](file://backend/llm/views.py#L17-L87)
- [views.py](file://backend/llm/views.py#L89-L169)
- [chat_service.py](file://backend/llm/services/chat_service.py#L11-L124)
- [models.py](file://backend/llm/models.py#L1-L59)

章节来源
- [urls.py](file://backend/llm/urls.py#L1-L20)
- [settings.py](file://backend/mysite/settings.py#L34-L53)
- [requirements.txt](file://backend/requirements.txt#L14-L19)

## 核心组件
- ChatService：封装与通义千问的交互，负责消息格式转换、同步/流式调用、默认系统提示词注入
- Django 视图：提供 /llm/chat 与 /llm/chat/stream 两个接口，分别对应同步与流式两种模式
- 模型层：Conversation 与 Message 用于持久化对话历史
- 前端组件：ChatBot.vue 通过 SSE 实时展示流式输出，并在失败时回退到同步模式

章节来源
- [chat_service.py](file://backend/llm/services/chat_service.py#L11-L124)
- [views.py](file://backend/llm/views.py#L17-L169)
- [models.py](file://backend/llm/models.py#L1-L59)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L134-L197)

## 架构总览
下图展示了从浏览器到大模型的完整调用链路，以及关键配置项的位置。

```mermaid
sequenceDiagram
participant Browser as "浏览器"
participant View as "Django 视图"
participant Service as "ChatService"
participant LC as "LangChain ChatOpenAI"
participant DashScope as "通义千问兼容接口"
Browser->>View : "POST /llm/chat 或 /llm/chat/stream"
View->>Service : "构造消息列表并调用 chat 或 chat_stream"
Service->>LC : "invoke(stream) 并传入消息对象"
LC->>DashScope : "按 BASE_URL/API_KEY 发起请求"
DashScope-->>LC : "返回响应/流式片段"
LC-->>Service : "返回完整内容或迭代片段"
Service-->>View : "返回结果"
View-->>Browser : "JSON/流式响应"
```

图表来源
- [views.py](file://backend/llm/views.py#L17-L87)
- [views.py](file://backend/llm/views.py#L89-L169)
- [chat_service.py](file://backend/llm/services/chat_service.py#L65-L112)

## 详细组件分析

### ChatService 类详解
- 类职责
  - 统一封装与通义千问的交互，屏蔽底层 LangChain ChatOpenAI 的细节
  - 提供同步与流式两种调用方式，满足不同前端场景
  - 提供默认系统提示词注入能力，便于快速定制角色设定
- 关键配置
  - API_KEY：用于鉴权
  - BASE_URL：通义千问 OpenAI 兼容接口地址
  - DEFAULT_MODEL：默认模型名称
  - temperature：采样温度，控制回复多样性
- 延迟加载机制
  - 通过 @property client 在首次使用时才初始化 ChatOpenAI 实例，避免无用的初始化开销
  - 初始化时设置 streaming=True，确保流式接口可用
- 消息转换
  - _convert_messages 将前端传入的字典消息列表转换为 LangChain 的 SystemMessage、HumanMessage、AIMessage 对象
  - 支持 role 字段映射 system/assistant/user 到对应消息类型
- 同步与流式接口
  - chat：构建消息列表（可选注入 system_prompt），调用 client.invoke 返回完整内容
  - chat_stream：构建消息列表，调用 client.stream 迭代返回内容片段，前端以 SSE 方式消费
- 默认系统提示词
  - DEFAULT_SYSTEM_PROMPT 提供基础角色设定，可在调用 chat/chat_stream 时传入自定义 system_prompt 覆盖

```mermaid
classDiagram
class ChatService {
+string API_KEY
+string BASE_URL
+string DEFAULT_MODEL
+float temperature
-ChatOpenAI _client
+__init__(model, temperature)
+client ChatOpenAI
+_convert_messages(messages) List
+chat(messages, system_prompt) str
+chat_stream(messages, system_prompt) Generator
}
```

图表来源
- [chat_service.py](file://backend/llm/services/chat_service.py#L11-L124)

章节来源
- [chat_service.py](file://backend/llm/services/chat_service.py#L11-L124)

### 配置项与集成要点
- API_KEY 与 BASE_URL
  - 位于 ChatService 类内部常量，用于初始化 ChatOpenAI
  - 该实现将密钥硬编码于源码，建议在生产环境通过环境变量注入，避免泄露
- streaming=True
  - 在延迟加载时启用，确保 chat_stream 能够正常工作
- DEFAULT_MODEL 与 temperature
  - DEFAULT_MODEL 指定默认模型；temperature 控制生成多样性
- DEFAULT_SYSTEM_PROMPT
  - 作为默认系统提示词，可在调用时传入自定义值覆盖

章节来源
- [chat_service.py](file://backend/llm/services/chat_service.py#L14-L29)
- [chat_service.py](file://backend/llm/services/chat_service.py#L31-L42)
- [chat_service.py](file://backend/llm/services/chat_service.py#L65-L112)
- [chat_service.py](file://backend/llm/services/chat_service.py#L114-L124)

### 消息格式转换逻辑
_convert_messages 将前端传入的字典消息列表转换为 LangChain 消息对象，流程如下：

```mermaid
flowchart TD
Start(["开始"]) --> Build["构建消息列表<br/>可选加入 system_prompt"]
Build --> Convert["遍历消息字典"]
Convert --> RoleCheck{"role 是什么？"}
RoleCheck --> |system| ToSys["映射为 SystemMessage"]
RoleCheck --> |assistant| ToAI["映射为 AIMessage"]
RoleCheck --> |其他| ToHuman["映射为 HumanMessage"]
ToSys --> Append["追加到转换后的列表"]
ToAI --> Append
ToHuman --> Append
Append --> Next{"还有消息吗？"}
Next --> |是| Convert
Next --> |否| Return["返回转换后的消息列表"]
```

图表来源
- [chat_service.py](file://backend/llm/services/chat_service.py#L44-L64)

章节来源
- [chat_service.py](file://backend/llm/services/chat_service.py#L44-L64)

### 同步与流式方法对比
- chat（同步）
  - 构建消息列表（可选 system_prompt），调用 client.invoke 获取完整响应
  - 返回值为字符串内容
- chat_stream（流式）
  - 构建消息列表（可选 system_prompt），调用 client.stream 迭代返回内容片段
  - 前端通过 SSE 接收片段，逐步拼接完整内容
  - 适合长文本生成与实时反馈场景

```mermaid
sequenceDiagram
participant FE as "前端"
participant V as "视图 chat_stream"
participant S as "ChatService.chat_stream"
participant C as "ChatOpenAI.stream"
FE->>V : "POST /llm/chat/stream"
V->>S : "传入 messages + system_prompt"
S->>S : "_convert_messages"
S->>C : "迭代返回 chunk"
loop "逐片返回"
C-->>S : "chunk.content"
S-->>V : "yield chunk.content"
V-->>FE : "SSE data : {content}"
end
V-->>FE : "SSE data : {done, full_content}"
```

图表来源
- [views.py](file://backend/llm/views.py#L89-L169)
- [chat_service.py](file://backend/llm/services/chat_service.py#L88-L112)

章节来源
- [views.py](file://backend/llm/views.py#L89-L169)
- [chat_service.py](file://backend/llm/services/chat_service.py#L65-L112)

### 默认系统提示词设计与可扩展性
- 设计目的
  - 为模型提供基础角色设定，提升对话一致性与专业性
- 可扩展性
  - 支持在调用 chat/chat_stream 时传入自定义 system_prompt 覆盖默认值
  - 可结合业务场景动态拼接上下文，实现更灵活的角色扮演

章节来源
- [chat_service.py](file://backend/llm/services/chat_service.py#L114-L124)
- [views.py](file://backend/llm/views.py#L30-L40)
- [views.py](file://backend/llm/views.py#L102-L110)

## 依赖关系分析
- Python 依赖
  - langchain>=0.3.0、langchain-openai>=0.2.0、langchain-community>=0.3.0、openai>=1.0.0
- Django 配置
  - INSTALLED_APPS 中包含 llm 应用，CORS 已开启，便于前后端联调
- 前后端交互
  - 前端通过 fetch + SSE 订阅 /llm/chat/stream，失败时回退到 /llm/chat
  - 后端视图负责历史消息加载、异常处理与响应封装

```mermaid
graph LR
Req["requirements.txt 依赖"] --> LC["langchain 系列"]
Settings["settings.py CORS/APP 配置"] --> App["llm 应用注册"]
FE["ChatBot.vue"] --> URLs["llm/urls.py"]
URLs --> Views["views.py 接口"]
Views --> Service["ChatService"]
Service --> LC
```

图表来源
- [requirements.txt](file://backend/requirements.txt#L14-L19)
- [settings.py](file://backend/mysite/settings.py#L34-L53)
- [urls.py](file://backend/llm/urls.py#L1-L20)
- [views.py](file://backend/llm/views.py#L17-L169)
- [chat_service.py](file://backend/llm/services/chat_service.py#L11-L124)

章节来源
- [requirements.txt](file://backend/requirements.txt#L14-L19)
- [settings.py](file://backend/mysite/settings.py#L34-L53)
- [urls.py](file://backend/llm/urls.py#L1-L20)
- [views.py](file://backend/llm/views.py#L17-L169)
- [chat_service.py](file://backend/llm/services/chat_service.py#L11-L124)

## 性能考量
- 延迟加载（@property client）
  - 首次使用时才创建 ChatOpenAI 实例，减少无谓初始化成本
  - 适合多实例场景，避免全局常驻连接占用资源
- 流式传输
  - streaming=True 与 ChatOpenAI.stream 结合，前端可边接收边渲染，降低首屏等待时间
- 消息转换
  - _convert_messages 为线性遍历，复杂度 O(n)，在典型对话长度下开销可忽略
- 建议
  - 生产环境将 API_KEY 与 BASE_URL 改为环境变量注入，避免硬编码
  - 对于高并发场景，考虑引入连接池与超时策略，避免阻塞

章节来源
- [chat_service.py](file://backend/llm/services/chat_service.py#L31-L42)
- [chat_service.py](file://backend/llm/services/chat_service.py#L88-L112)

## 故障排查指南
- LangChain 未安装
  - 现象：后端返回 503，提示缺少依赖
  - 处理：安装 requirements.txt 中的 langchain 相关包
- 空消息
  - 现象：后端返回 400，提示消息不能为空
  - 处理：前端需保证输入非空再提交
- SSE 连接失败
  - 现象：前端捕获异常并回退到同步接口
  - 处理：检查网络与代理设置，确认 /llm/chat/stream 可达
- 响应异常
  - 现象：后端捕获异常并返回 500
  - 处理：查看后端日志定位具体错误，确认通义千问接口状态

章节来源
- [views.py](file://backend/llm/views.py#L17-L87)
- [views.py](file://backend/llm/views.py#L89-L169)
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L134-L197)

## 结论
ChatService 通过 LangChain ChatOpenAI 与通义千问实现稳定集成，具备以下优势：
- 明确的职责边界：服务层专注消息转换与调用封装
- 双模式支持：同步与流式满足不同交互需求
- 可扩展性：默认系统提示词与可选自定义提示词，便于角色定制
- 资源优化：延迟加载与流式传输有效降低资源占用与等待时间

建议在生产环境中进一步完善安全与稳定性配置，如环境变量注入、连接池与超时策略、错误监控与日志记录等。

## 附录
- 前端调用示例（SSE）
  - /llm/chat/stream：订阅流式响应，逐片接收 content，结束时收到 done 与 full_content
  - 失败时回退到 /llm/chat：一次性返回完整内容
- 后端接口
  - /llm/chat：同步对话
  - /llm/chat/stream：流式对话
  - /llm/conversations/*：对话管理相关接口（创建、查询、删除）

章节来源
- [ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L134-L197)
- [views.py](file://backend/llm/views.py#L17-L169)
- [urls.py](file://backend/llm/urls.py#L1-L20)