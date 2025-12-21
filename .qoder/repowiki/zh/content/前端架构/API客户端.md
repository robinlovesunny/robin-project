# API客户端

<cite>
**本文引用的文件**
- [frontend/src/util/request.js](file://frontend/src/util/request.js)
- [frontend/src/util/jsencrypt.js](file://frontend/src/util/jsencrypt.js)
- [frontend/src/views/login.vue](file://frontend/src/views/login.vue)
- [frontend/src/views/sys/user/index.vue](file://frontend/src/views/sys/user/index.vue)
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue)
- [frontend/src/router/index.js](file://frontend/src/router/index.js)
- [frontend/package.json](file://frontend/package.json)
- [backend/user/views.py](file://backend/user/views.py)
- [backend/llm/views.py](file://backend/llm/views.py)
- [backend/llm/urls.py](file://backend/llm/urls.py)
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
本文件面向前端API客户端，聚焦于基于 Axios 封装的 request.js 请求库，系统讲解其基础配置、请求/响应拦截器、JWT 自动注入与 401 未授权处理、以及 jsencrypt.js 前端密码加密传输机制。同时结合用户管理模块与 LLM 聊天机器人功能，给出 GET 查询用户列表与 POST 发送聊天消息的调用方式与最佳实践，覆盖请求封装规范、错误统一处理、接口类型定义建议，并提供拦截器扩展与多实例管理等高级用法指导。

## 项目结构
前端采用 Vue 3 + Element Plus，API 客户端位于 util/request.js；密码加密位于 util/jsencrypt.js；用户管理与聊天机器人分别在 views 下对应组件中调用该客户端。

```mermaid
graph TB
subgraph "前端"
RQ["util/request.js<br/>Axios封装与拦截器"]
JC["util/jsencrypt.js<br/>RSA加解密"]
LG["views/login.vue<br/>登录流程与密码加密"]
UM["views/sys/user/index.vue<br/>用户管理调用"]
CB["views/llm/ChatBot.vue<br/>LLM聊天调用"]
RT["router/index.js<br/>路由配置"]
end
subgraph "后端"
UV["backend/user/views.py<br/>用户相关接口"]
LV["backend/llm/views.py<br/>LLM聊天接口"]
LU["backend/llm/urls.py<br/>LLM路由"]
end
LG --> RQ
UM --> RQ
CB --> RQ
CB --> LV
RT --> UM
RT --> CB
RQ --> UV
RQ --> LV
```

图表来源
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)
- [frontend/src/util/jsencrypt.js](file://frontend/src/util/jsencrypt.js#L1-L29)
- [frontend/src/views/login.vue](file://frontend/src/views/login.vue#L190-L255)
- [frontend/src/views/sys/user/index.vue](file://frontend/src/views/sys/user/index.vue#L143-L171)
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L178-L199)
- [frontend/src/router/index.js](file://frontend/src/router/index.js#L1-L71)
- [backend/user/views.py](file://backend/user/views.py#L680-L724)
- [backend/llm/views.py](file://backend/llm/views.py#L1-L161)
- [backend/llm/urls.py](file://backend/llm/urls.py#L1-L19)

章节来源
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)
- [frontend/src/util/jsencrypt.js](file://frontend/src/util/jsencrypt.js#L1-L29)
- [frontend/src/views/login.vue](file://frontend/src/views/login.vue#L190-L255)
- [frontend/src/views/sys/user/index.vue](file://frontend/src/views/sys/user/index.vue#L143-L171)
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L178-L199)
- [frontend/src/router/index.js](file://frontend/src/router/index.js#L1-L71)
- [backend/user/views.py](file://backend/user/views.py#L680-L724)
- [backend/llm/views.py](file://backend/llm/views.py#L1-L161)
- [backend/llm/urls.py](file://backend/llm/urls.py#L1-L19)

## 核心组件
- request.js：基于 Axios 创建实例，统一配置基础 URL、超时时间，提供 get/post/del/fileUpload 方法，并内置请求/响应拦截器。
- jsencrypt.js：封装 RSA 公钥加密与私钥解密，用于登录时密码的安全传输。
- login.vue：登录流程中使用 request.js 发起登录请求，使用 jsencrypt 对密码进行加密，成功后将 token 存入 sessionStorage。
- user/index.vue：用户管理模块通过 request.js 的 get/post/del 方法调用后端用户接口，实现查询、状态变更、角色分配、重置密码、删除等操作。
- ChatBot.vue：LLM 聊天模块通过 request.js 的 post 方法调用同步聊天接口，或直接使用 fetch + SSE 调用流式聊天接口。

章节来源
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)
- [frontend/src/util/jsencrypt.js](file://frontend/src/util/jsencrypt.js#L1-L29)
- [frontend/src/views/login.vue](file://frontend/src/views/login.vue#L190-L255)
- [frontend/src/views/sys/user/index.vue](file://frontend/src/views/sys/user/index.vue#L143-L171)
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L178-L199)

## 架构总览
前端通过 request.js 统一发起 HTTP 请求，拦截器自动注入 Authorization 头（来自 sessionStorage），后端通过 JWT 验证访问权限。登录阶段使用 jsencrypt.js 对密码进行公钥加密，避免明文传输。

```mermaid
sequenceDiagram
participant V as "组件(如login.vue)"
participant R as "request.js"
participant S as "后端服务(user/views.py)"
V->>R : post("user/login?<params>")
R->>R : 请求拦截器注入AUTHORIZATION头
R->>S : 发送登录请求
S-->>R : 返回{code, token, user, menuList}
R-->>V : Promise.resolve(data)
V->>V : sessionStorage.setItem("token", token)
```

图表来源
- [frontend/src/views/login.vue](file://frontend/src/views/login.vue#L190-L255)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L10-L21)
- [backend/user/views.py](file://backend/user/views.py#L1-L200)

## 详细组件分析

### request.js 请求库
- 基础配置
  - 基础 URL：通过 baseURL 配置，便于切换开发/生产环境。
  - 超时时间：timeout 控制请求超时阈值。
- 请求拦截器
  - 在请求发送前从 sessionStorage 读取 token 并注入到 AUTHORIZATION 头，实现自动携带 JWT。
- 响应拦截器
  - 默认透传响应；可在此处集中处理 401 未授权、统一错误提示、Token 刷新等。
- 请求方法
  - get/post/del/fileUpload：封装常用 HTTP 方法，返回 Promise，便于在组件中 await 使用。
- 服务器地址查询
  - getServerUrl：导出当前 baseURL，供组件拼接静态资源等场景使用。

```mermaid
flowchart TD
Start(["进入请求拦截器"]) --> ReadToken["从 sessionStorage 读取 token"]
ReadToken --> InjectHeader["注入 AUTHORIZATION 头"]
InjectHeader --> SendReq["发送请求"]
SendReq --> Resp["进入响应拦截器"]
Resp --> PassThrough["透传响应/错误"]
PassThrough --> End(["返回 Promise"])
```

图表来源
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L10-L33)

章节来源
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)

### jsencrypt.js 密码加密传输
- 公钥加密：登录时对明文密码使用公钥加密，再提交给后端，避免明文在网络中传输。
- 私钥解密：用于读取 Cookie 中保存的加密密码，以便自动填充登录表单。
- 注意事项：公钥/私钥需与后端一致，且仅用于前端加密/解密，后端仍需进行安全校验。

```mermaid
sequenceDiagram
participant LG as "login.vue"
participant JC as "jsencrypt.js"
participant RQ as "request.js"
participant SV as "后端(user/views.py)"
LG->>JC : encrypt(明文密码)
JC-->>LG : 返回加密后的密码
LG->>RQ : post("user/login?<加密密码>")
RQ->>SV : 发送登录请求(含AUTHORIZATION)
SV-->>RQ : 返回{code, token, user}
RQ-->>LG : Promise.resolve(data)
LG->>LG : sessionStorage.setItem("token", token)
```

图表来源
- [frontend/src/views/login.vue](file://frontend/src/views/login.vue#L190-L255)
- [frontend/src/util/jsencrypt.js](file://frontend/src/util/jsencrypt.js#L1-L29)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L10-L21)
- [backend/user/views.py](file://backend/user/views.py#L1-L200)

章节来源
- [frontend/src/util/jsencrypt.js](file://frontend/src/util/jsencrypt.js#L1-L29)
- [frontend/src/views/login.vue](file://frontend/src/views/login.vue#L190-L255)

### 用户管理模块调用示例
- GET 查询用户列表
  - 组件通过 requestUtil.post("user/search", queryForm) 发起查询，返回 userList 与 total，用于表格渲染与分页。
- POST 状态变更
  - 组件通过 requestUtil.post("user/status", {id, status}) 修改用户状态，根据响应 code 统一提示与刷新。
- POST 角色分配
  - 组件通过 requestUtil.post("role/userGrant", {userId, roleId}) 分配角色，成功后关闭弹窗并刷新列表。
- GET 重置密码
  - 组件通过 requestUtil.get("user/resetPassword?id=" + id) 重置密码，根据响应 code 统一提示与刷新。
- DELETE 批量删除
  - 组件通过 requestUtil.del("user/action", ids) 执行删除，成功后刷新列表。

```mermaid
sequenceDiagram
participant UM as "user/index.vue"
participant RQ as "request.js"
participant SV as "user/views.py"
UM->>RQ : post("user/search", queryForm)
RQ->>SV : POST /user/search
SV-->>RQ : {code, userList, total}
RQ-->>UM : Promise.resolve(data)
UM->>UM : 渲染表格与分页
UM->>RQ : post("user/status", {id, status})
RQ->>SV : POST /user/status
SV-->>RQ : {code, msg}
RQ-->>UM : Promise.resolve(data)
UM->>UM : 成功/失败提示与刷新
```

图表来源
- [frontend/src/views/sys/user/index.vue](file://frontend/src/views/sys/user/index.vue#L143-L171)
- [backend/user/views.py](file://backend/user/views.py#L680-L724)

章节来源
- [frontend/src/views/sys/user/index.vue](file://frontend/src/views/sys/user/index.vue#L143-L171)
- [backend/user/views.py](file://backend/user/views.py#L680-L724)

### LLM 聊天机器人调用示例
- 同步聊天
  - 组件通过 request({ url: "/llm/chat/", method: "post", data }) 调用同步接口，返回 AI 回复内容与可选 conversation_id。
- 流式聊天（SSE）
  - 组件优先尝试 /llm/chat/stream/ 的流式接口，使用 fetch + ReadableStream 逐段接收 data: 块，实时渲染回复；失败则回退到同步接口。
- 会话管理
  - conversation_id 用于延续对话历史，组件在收到响应后更新本地状态。

```mermaid
sequenceDiagram
participant CB as "ChatBot.vue"
participant RQ as "request.js"
participant LV as "llm/views.py"
CB->>CB : streamChat(message)
CB->>LV : POST /llm/chat/stream/ (SSE)
LV-->>CB : data : {content}|done|error
CB->>CB : 追加content并滚动
alt 流式失败
CB->>RQ : post("/llm/chat/", data)
RQ->>LV : POST /llm/chat/
LV-->>RQ : {code, data : {content, conversation_id}}
RQ-->>CB : Promise.resolve(res)
CB->>CB : 更新assistantMessage与conversationId
end
```

图表来源
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L113-L199)
- [backend/llm/views.py](file://backend/llm/views.py#L1-L161)
- [backend/llm/urls.py](file://backend/llm/urls.py#L1-L19)

章节来源
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L113-L199)
- [backend/llm/views.py](file://backend/llm/views.py#L1-L161)
- [backend/llm/urls.py](file://backend/llm/urls.py#L1-L19)

## 依赖关系分析
- request.js 依赖 axios，导出 get/post/del/fileUpload 与 getServerUrl。
- jsencrypt.js 依赖 jsencrypt 库，提供 encrypt/decrypt。
- login.vue 依赖 request.js、jsencrypt.js、js-cookie，负责登录与 token 存储。
- user/index.vue 依赖 request.js，调用用户相关接口。
- ChatBot.vue 依赖 request.js，调用 LLM 接口；同时直接使用 fetch+SSE 实现流式聊天。
- router/index.js 配置路由，引导进入用户管理与聊天页面。

```mermaid
graph LR
AX["axios"] --> RQ["request.js"]
JE["jsencrypt"] --> JC["jsencrypt.js"]
RQ --> LG["login.vue"]
RQ --> UM["user/index.vue"]
RQ --> CB["ChatBot.vue"]
JC --> LG
LG --> CO["js-cookie"]
CB --> LV["llm/views.py"]
RQ --> UV["user/views.py"]
```

图表来源
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)
- [frontend/src/util/jsencrypt.js](file://frontend/src/util/jsencrypt.js#L1-L29)
- [frontend/src/views/login.vue](file://frontend/src/views/login.vue#L190-L255)
- [frontend/src/views/sys/user/index.vue](file://frontend/src/views/sys/user/index.vue#L143-L171)
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L178-L199)
- [frontend/src/router/index.js](file://frontend/src/router/index.js#L1-L71)
- [backend/user/views.py](file://backend/user/views.py#L680-L724)
- [backend/llm/views.py](file://backend/llm/views.py#L1-L161)

章节来源
- [frontend/package.json](file://frontend/package.json#L1-L37)
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L1-L134)
- [frontend/src/util/jsencrypt.js](file://frontend/src/util/jsencrypt.js#L1-L29)
- [frontend/src/views/login.vue](file://frontend/src/views/login.vue#L190-L255)
- [frontend/src/views/sys/user/index.vue](file://frontend/src/views/sys/user/index.vue#L143-L171)
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L178-L199)
- [frontend/src/router/index.js](file://frontend/src/router/index.js#L1-L71)
- [backend/user/views.py](file://backend/user/views.py#L680-L724)
- [backend/llm/views.py](file://backend/llm/views.py#L1-L161)

## 性能考虑
- 请求超时与并发控制：合理设置 timeout，避免长时间阻塞；对高频请求进行节流/防抖。
- 缓存策略：对只读列表数据可引入内存缓存，减少重复请求。
- 响应拦截器优化：在拦截器中统一处理错误与鉴权，避免在各组件重复处理。
- 图片与静态资源：通过 getServerUrl 拼接静态资源路径，避免硬编码。

## 故障排查指南
- 401 未授权
  - 现象：请求被拦截器注入 AUTHORIZATION 头后仍返回 401。
  - 排查：确认 sessionStorage 中 token 是否存在且未过期；检查后端 JWT 验证逻辑。
- 登录失败
  - 现象：登录接口返回错误信息。
  - 排查：确认用户名/密码正确；检查 jsencrypt 加密是否生效；查看后端登录接口返回的 code/info。
- 用户列表为空
  - 现象：查询用户列表返回空数据。
  - 排查：确认 queryForm 参数传递正确；检查后端 SearchView 的分页与过滤逻辑。
- 聊天无响应
  - 现象：流式接口无数据，回退到同步接口。
  - 排查：确认 /llm/chat/stream/ 可用；检查后端 SSE 实现；浏览器跨域与 CSP 配置。

章节来源
- [frontend/src/util/request.js](file://frontend/src/util/request.js#L10-L33)
- [frontend/src/views/login.vue](file://frontend/src/views/login.vue#L190-L255)
- [frontend/src/views/sys/user/index.vue](file://frontend/src/views/sys/user/index.vue#L143-L171)
- [frontend/src/views/llm/ChatBot.vue](file://frontend/src/views/llm/ChatBot.vue#L113-L199)
- [backend/user/views.py](file://backend/user/views.py#L680-L724)
- [backend/llm/views.py](file://backend/llm/views.py#L1-L161)

## 结论
本项目通过 request.js 实现统一的 HTTP 请求封装，借助拦截器自动注入 JWT，配合 jsencrypt.js 实现密码加密传输，保障了登录安全。用户管理与 LLM 聊天模块均通过该客户端完成数据交互，具备良好的可维护性与扩展性。建议后续完善响应拦截器中的统一错误处理与 401 跳转逻辑，并在多路由场景下考虑多实例管理与更细粒度的拦截器配置。

## 附录

### 请求封装规范与接口类型定义建议
- 请求方法
  - get(url, params?)：用于查询类接口，参数通过 params 传递。
  - post(url, data?)：用于新增/修改/提交类接口，数据通过 data 传递。
  - del(url, data?)：用于删除类接口，支持单个或批量删除。
  - fileUpload(url, data?)：用于文件上传，设置 Content-Type 为 multipart/form-data。
- 响应约定
  - 统一返回 { code, message?, data?, info? }，其中 code=200 表示成功，其他值表示业务错误。
- 错误处理
  - 在组件中统一捕获 Promise 错误，使用 Element Plus 的消息提示组件进行反馈。
- 接口类型定义建议
  - 为常见接口定义 TypeScript 类型，如用户列表、角色列表、聊天消息等，提升开发体验与可维护性。

### 拦截器扩展与多实例管理
- 拦截器扩展
  - 在请求拦截器中增加 loading 状态管理、重试机制、埋点上报等。
  - 在响应拦截器中增加 401 统一跳转登录页、Token 刷新、统一错误提示等。
- 多实例管理
  - 对不同域名或不同认证策略的后端，创建多个 Axios 实例，分别配置 baseURL、headers、拦截器，避免相互影响。
  - 对于需要独立超时或特殊处理的接口，单独实例化，提高灵活性。