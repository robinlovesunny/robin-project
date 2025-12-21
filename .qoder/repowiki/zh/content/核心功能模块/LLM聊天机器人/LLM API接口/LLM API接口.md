# LLM API接口

<cite>
**本文引用的文件**
- [backend/llm/views.py](file://backend/llm/views.py)
- [backend/llm/urls.py](file://backend/llm/urls.py)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py)
- [backend/llm/models.py](file://backend/llm/models.py)
- [backend/mysite/urls.py](file://backend/mysite/urls.py)
- [backend/requirements.txt](file://backend/requirements.txt)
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
本文件面向使用者与开发者，系统梳理后端LLM模块提供的RESTful API接口，重点解析：
- 同步聊天接口 /chat/ 的请求参数处理与错误响应机制
- 流式聊天接口 /chat/stream/ 的实现，包括StreamingHttpResponse与Server-Sent Events (SSE)的使用，以及event_stream生成器的工作原理
- 对话管理接口：create_conversation、list_conversations、get_conversation、delete_conversation，说明其如何通过模型层实现对话历史的持久化存储
- LangChain依赖缺失时的降级方案（LANGCHAIN_AVAILABLE检查）

## 项目结构
LLM模块位于 backend/llm/，包含视图、URL路由、服务层与模型层；全局URL在 mysite/urls.py 中挂载了 llm/ 前缀，使模块内URL自动拼接为 /llm/chat/、/llm/chat/stream/ 等。

```mermaid
graph TB
A["mysite/urls.py<br/>挂载 llm 应用"] --> B["llm/urls.py<br/>定义模块路由"]
B --> C["llm/views.py<br/>HTTP视图函数"]
C --> D["llm/services/chat_service.py<br/>聊天服务封装"]
C --> E["llm/models.py<br/>对话与消息模型"]
D --> F["LangChain 客户端<br/>OpenAI兼容接口"]
```

图表来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L20)
- [backend/llm/urls.py](file://backend/llm/urls.py#L9-L19)
- [backend/llm/views.py](file://backend/llm/views.py#L17-L275)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)

章节来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L20)
- [backend/llm/urls.py](file://backend/llm/urls.py#L9-L19)

## 核心组件
- 视图层：提供 /chat/、/chat/stream/、/conversations/* 等接口，负责请求解析、参数校验、错误处理与响应封装
- 服务层：封装LangChain客户端，统一处理消息格式转换、同步与流式调用
- 模型层：Conversation与Message模型，支撑对话历史的持久化
- URL路由：将模块内的路径映射到对应视图函数

章节来源
- [backend/llm/views.py](file://backend/llm/views.py#L17-L275)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)

## 架构总览
下图展示从HTTP请求到LLM服务调用再到数据库写入的整体流程。

```mermaid
sequenceDiagram
participant Client as "客户端"
participant View as "视图函数<br/>chat()/chat_stream()"
participant Model as "模型层<br/>Conversation/Message"
participant Service as "聊天服务<br/>ChatService"
participant LC as "LangChain 客户端"
Client->>View : "POST /llm/chat/ 或 /llm/chat/stream/"
View->>View : "解析JSON、校验必填字段"
View->>Model : "按需查询/创建对话历史"
View->>Service : "调用 chat()/chat_stream()"
Service->>LC : "构建消息并调用 invoke/stream"
LC-->>Service : "返回完整/分片结果"
Service-->>View : "返回字符串/生成器"
View->>Model : "保存用户/助手消息"
View-->>Client : "JSON响应或SSE流"
```

图表来源
- [backend/llm/views.py](file://backend/llm/views.py#L17-L275)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L65-L112)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)

## 详细组件分析

### 同步聊天接口 /llm/chat/
- 请求体参数
  - message：必填，用户输入文本
  - conversation_id：可选，指定对话上下文
  - system_prompt：可选，系统提示词，默认值来自服务层常量
- 处理逻辑
  - 解析JSON并校验message非空
  - 若提供conversation_id，则加载该对话的历史消息并拼接当前用户消息
  - 检查LANGCHAIN_AVAILABLE，若不可用则返回503及安装指引
  - 调用ChatService.chat获取完整回复
  - 若存在对话，分别保存用户与助手消息
  - 返回标准JSON响应，包含code、message与data（content与conversation_id）
- 错误响应
  - 400：JSON解析失败或message为空
  - 503：LangChain未安装
  - 500：其他异常

```mermaid
flowchart TD
Start(["进入 chat()"]) --> Parse["解析请求体 JSON"]
Parse --> Validate{"message 是否为空？"}
Validate --> |是| Err400["返回 400 错误"]
Validate --> |否| LoadConv{"是否提供 conversation_id？"}
LoadConv --> |是| Fetch["查询对话并加载历史消息"]
LoadConv --> |否| BuildMsg["仅包含当前用户消息"]
Fetch --> BuildMsg
BuildMsg --> CheckLC{"LANGCHAIN_AVAILABLE？"}
CheckLC --> |否| Err503["返回 503 未安装提示"]
CheckLC --> |是| CallSvc["调用 ChatService.chat()"]
CallSvc --> SaveMsg{"是否存在对话？"}
SaveMsg --> |是| Persist["保存用户/助手消息"]
SaveMsg --> |否| SkipPersist["跳过保存"]
Persist --> Done(["返回 200 JSON 响应"])
SkipPersist --> Done
Err400 --> End(["结束"])
Err503 --> End
Done --> End
```

图表来源
- [backend/llm/views.py](file://backend/llm/views.py#L17-L87)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L65-L87)
- [backend/llm/models.py](file://backend/llm/models.py#L30-L59)

章节来源
- [backend/llm/views.py](file://backend/llm/views.py#L17-L87)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L65-L87)
- [backend/llm/models.py](file://backend/llm/models.py#L30-L59)

### 流式聊天接口 /llm/chat/stream/
- 请求体参数
  - message：必填
  - conversation_id：可选
  - system_prompt：可选
- 处理逻辑
  - 解析与校验同上
  - 若提供conversation_id，先保存用户消息
  - 定义event_stream生成器：
    - 调用ChatService.chat_stream逐块返回内容
    - 每次收到chunk，构造SSE数据帧"data: {content: ...}\n\n"
    - 全部完成后发送"data: {done: true, full_content: ...}\n\n"
    - 保存助手完整回复
  - 使用StreamingHttpResponse以text/event-stream返回
  - 设置Cache-Control与X-Accel-Buffering以适配反向代理
- 错误响应
  - 400：JSON解析失败或message为空
  - 500：其他异常

```mermaid
sequenceDiagram
participant Client as "客户端"
participant View as "chat_stream()"
participant Gen as "event_stream 生成器"
participant Svc as "ChatService.chat_stream()"
participant DB as "数据库"
Client->>View : "POST /llm/chat/stream/"
View->>Gen : "创建生成器"
Gen->>Svc : "逐块获取回复"
loop "每次收到 chunk"
Svc-->>Gen : "chunk 内容"
Gen-->>Client : "SSE 数据帧 data : {content : ...}"
end
Gen-->>Client : "SSE 数据帧 data : {done : true, full_content : ...}"
View->>DB : "保存助手消息"
View-->>Client : "结束流"
```

图表来源
- [backend/llm/views.py](file://backend/llm/views.py#L89-L169)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L88-L112)
- [backend/llm/models.py](file://backend/llm/models.py#L30-L59)

章节来源
- [backend/llm/views.py](file://backend/llm/views.py#L89-L169)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L88-L112)
- [backend/llm/models.py](file://backend/llm/models.py#L30-L59)

### 对话管理接口
- create_conversation
  - 功能：创建新对话，可选绑定当前登录用户
  - 响应：返回新建对话的id、title与创建时间
- list_conversations
  - 功能：列出最近激活的对话（最多20条），返回id、title、创建与更新时间
- get_conversation
  - 功能：获取指定对话及其全部消息（含id、role、content、created_at）
  - 响应：当对话不存在时返回404
- delete_conversation
  - 功能：软删除（标记is_active=False），返回成功信息
  - 响应：当对话不存在时返回404

```mermaid
flowchart TD
A["create_conversation"] --> B["创建 Conversation 记录"]
C["list_conversations"] --> D["筛选 is_active=True 并限制数量"]
E["get_conversation"] --> F["读取对话与消息列表"]
G["delete_conversation"] --> H["设置 is_active=False 并保存"]
```

图表来源
- [backend/llm/views.py](file://backend/llm/views.py#L172-L275)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)

章节来源
- [backend/llm/views.py](file://backend/llm/views.py#L172-L275)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)

### LangChain依赖缺失的降级方案
- 在视图层通过延迟导入尝试加载ChatService，并设置LANGCHAIN_AVAILABLE标志
- 当LANGCHAIN_AVAILABLE为False时，chat与chat_stream接口返回503，提示安装langchain与langchain-openai
- requirements.txt中明确列出LangChain相关依赖版本范围

```mermaid
flowchart TD
Start(["启动时尝试导入 ChatService"]) --> TryImport{"导入成功？"}
TryImport --> |是| FlagTrue["LANGCHAIN_AVAILABLE = True"]
TryImport --> |否| FlagFalse["LANGCHAIN_AVAILABLE = False<br/>设置默认 system_prompt"]
FlagTrue --> Use["正常调用 chat()/chat_stream()"]
FlagFalse --> Block["chat/chat_stream 返回 503 提示安装依赖"]
```

图表来源
- [backend/llm/views.py](file://backend/llm/views.py#L6-L13)
- [backend/requirements.txt](file://backend/requirements.txt#L14-L18)

章节来源
- [backend/llm/views.py](file://backend/llm/views.py#L6-L13)
- [backend/requirements.txt](file://backend/requirements.txt#L14-L18)

## 依赖关系分析
- 视图依赖服务层：chat与chat_stream均委托ChatService执行实际推理
- 服务层依赖LangChain：ChatOpenAI客户端、消息类型System/Human/AIMessage
- 视图依赖模型层：对Conversation与Message进行读写
- URL路由依赖视图：将路径映射到具体函数

```mermaid
graph LR
V["views.py"] --> S["services/chat_service.py"]
V --> M["models.py"]
U["llm/urls.py"] --> V
Root["mysite/urls.py"] --> U
S --> LC["LangChain 客户端"]
```

图表来源
- [backend/llm/views.py](file://backend/llm/views.py#L17-L275)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)
- [backend/llm/urls.py](file://backend/llm/urls.py#L9-L19)
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L20)

章节来源
- [backend/llm/views.py](file://backend/llm/views.py#L17-L275)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L1-L124)
- [backend/llm/models.py](file://backend/llm/models.py#L1-L59)
- [backend/llm/urls.py](file://backend/llm/urls.py#L9-L19)
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L20)

## 性能考量
- 流式响应：chat_stream使用StreamingHttpResponse与SSE，前端可边接收边渲染，降低首屏等待时间
- 缓存与反代：视图设置了Cache-Control与X-Accel-Buffering，有助于在Nginx等反向代理下的稳定传输
- 消息历史加载：按需加载指定对话的历史消息，避免全量扫描
- LangChain客户端延迟初始化：仅在首次使用时创建，减少启动开销

章节来源
- [backend/llm/views.py](file://backend/llm/views.py#L133-L164)
- [backend/llm/services/chat_service.py](file://backend/llm/services/chat_service.py#L31-L42)

## 故障排查指南
- 503 LangChain未安装
  - 现象：chat/chat_stream返回503
  - 排查：确认requirements.txt中langchain、langchain-openai等依赖已安装
  - 处理：按提示安装所需依赖后重启服务
- 400 参数错误
  - 现象：message为空或JSON格式不正确
  - 排查：检查请求体格式与必填字段
- 404 对话不存在
  - 现象：get_conversation/delete_conversation返回404
  - 排查：确认conversation_id有效且属于当前用户（如已登录）
- 500 服务器错误
  - 现象：未知异常
  - 排查：查看服务日志，定位具体异常栈

章节来源
- [backend/llm/views.py](file://backend/llm/views.py#L36-L87)
- [backend/llm/views.py](file://backend/llm/views.py#L108-L169)
- [backend/llm/views.py](file://backend/llm/views.py#L230-L275)
- [backend/requirements.txt](file://backend/requirements.txt#L14-L18)

## 结论
LLM模块通过清晰的分层设计实现了稳定的聊天能力：
- 同步与流式接口满足不同场景需求
- 对话管理接口配合模型层实现历史持久化
- LangChain依赖缺失时提供明确的降级提示
- URL路由与全局入口整合良好，便于前端集成

## 附录
- 接口一览
  - POST /llm/chat/：同步聊天
  - POST /llm/chat/stream/：流式聊天
  - POST /llm/conversations/create/：创建对话
  - GET /llm/conversations/：列出对话
  - GET /llm/conversations/{id}/：获取对话详情
  - DELETE /llm/conversations/{id}/delete/：删除对话

章节来源
- [backend/llm/urls.py](file://backend/llm/urls.py#L9-L19)
- [backend/llm/views.py](file://backend/llm/views.py#L17-L275)