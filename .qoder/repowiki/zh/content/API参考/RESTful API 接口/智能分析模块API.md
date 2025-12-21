# 智能分析模块API

<cite>
**本文引用的文件**
- [backend/mysite/urls.py](file://backend/mysite/urls.py)
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py)
- [backend/intelligence/views.py](file://backend/intelligence/views.py)
- [backend/intelligence/serializers.py](file://backend/intelligence/serializers.py)
- [backend/intelligence/models.py](file://backend/intelligence/models.py)
- [backend/intelligence/management/commands/sync_trustmrr.py](file://backend/intelligence/management/commands/sync_trustmrr.py)
- [frontend/src/views/intelligence/HotAppTracking.vue](file://frontend/src/views/intelligence/HotAppTracking.vue)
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
本文件面向智能分析模块的RESTful API文档，聚焦于/api/intelligence/路径下的接口，重点覆盖“热门APP追踪（HotAppTracking）”功能。该功能通过Django REST Framework提供的ModelViewSet自动生成标准CRUD接口，并额外暴露一个自定义动作用于触发从外部站点抓取并同步榜单数据。前端通过Vue组件与后端交互，实现榜单数据的查询、分页与手动同步。

## 项目结构
智能分析模块位于后端子应用backend/intelligence中，采用DRF的标准目录组织：视图、序列化器、模型、路由、管理命令等。前端热点追踪页面位于frontend/src/views/intelligence/HotAppTracking.vue，负责调用后端接口并展示结果。

```mermaid
graph TB
subgraph "后端"
A["mysite/urls.py<br/>挂载intelligence/路由"]
B["intelligence/urls.py<br/>注册DefaultRouter"]
C["intelligence/views.py<br/>AppLeaderboardViewSet"]
D["intelligence/serializers.py<br/>AppLeaderboardSerializer"]
E["intelligence/models.py<br/>AppLeaderboard模型"]
F["management/commands/sync_trustmrr.py<br/>同步命令"]
end
subgraph "前端"
G["HotAppTracking.vue<br/>查询/分页/同步"]
end
A --> B
B --> C
C --> D
C --> E
C --> F
G --> A
```

图表来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L20)
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L10)
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L19)
- [backend/intelligence/serializers.py](file://backend/intelligence/serializers.py#L1-L8)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L24)
- [backend/intelligence/management/commands/sync_trustmrr.py](file://backend/intelligence/management/commands/sync_trustmrr.py#L1-L111)
- [frontend/src/views/intelligence/HotAppTracking.vue](file://frontend/src/views/intelligence/HotAppTracking.vue#L1-L186)

章节来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L20)
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L10)

## 核心组件
- 视图集：AppLeaderboardViewSet，基于ModelViewSet自动生成列表、检索、创建、更新、删除等接口，并新增POST动作用于触发同步。
- 序列化器：AppLeaderboardSerializer，将模型实例序列化为JSON。
- 模型：AppLeaderboard，存储榜单记录（排名、名称、描述、营收/MRR、增长率、创始人、状态、官网链接、创建/更新时间）。
- 同步命令：sync_trustmrr，从外部站点抓取表格并写入数据库，同时清理未在新数据中出现的旧记录。
- 前端组件：HotAppTracking.vue，负责搜索、分页、调用后端接口以及触发同步。

章节来源
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L19)
- [backend/intelligence/serializers.py](file://backend/intelligence/serializers.py#L1-L8)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L24)
- [backend/intelligence/management/commands/sync_trustmrr.py](file://backend/intelligence/management/commands/sync_trustmrr.py#L1-L111)
- [frontend/src/views/intelligence/HotAppTracking.vue](file://frontend/src/views/intelligence/HotAppTracking.vue#L1-L186)

## 架构总览
后端通过DRF的DefaultRouter自动注册视图集路由，形成标准REST接口；前端通过HTTP请求访问这些接口，实现数据查询与同步。

```mermaid
sequenceDiagram
participant FE as "前端组件<br/>HotAppTracking.vue"
participant URL as "mysite/urls.py<br/>路由入口"
participant R as "intelligence/urls.py<br/>Router"
participant V as "AppLeaderboardViewSet"
participant S as "AppLeaderboardSerializer"
participant M as "AppLeaderboard模型"
participant CMD as "sync_trustmrr命令"
FE->>URL : GET /intelligence/leaderboard/
URL->>R : include(router.urls)
R->>V : 路由到视图集
V->>S : 序列化查询结果
S->>M : 查询数据库
M-->>S : 返回记录
S-->>V : JSON响应
V-->>FE : 列表/分页数据
FE->>URL : POST /intelligence/leaderboard/sync/
URL->>R : 匹配自定义动作
R->>V : 触发sync动作
V->>CMD : 调用call_command('sync_trustmrr')
CMD->>CMD : 抓取/解析/写入数据库
CMD-->>V : 完成
V-->>FE : {status,message}
```

图表来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L20)
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L10)
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L19)
- [backend/intelligence/serializers.py](file://backend/intelligence/serializers.py#L1-L8)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L24)
- [backend/intelligence/management/commands/sync_trustmrr.py](file://backend/intelligence/management/commands/sync_trustmrr.py#L1-L111)
- [frontend/src/views/intelligence/HotAppTracking.vue](file://frontend/src/views/intelligence/HotAppTracking.vue#L1-L186)

## 详细组件分析

### 数据模型设计：AppLeaderboard
- 字段概览（非完整字段列表，仅列出关键字段）
  - 排名：整数，用于排序
  - 名称：字符串，应用名称
  - 描述：文本，可为空
  - 营收/MRR：字符串，表示营收或月经常性收入
  - 增长率：字符串，去除空格后的数值
  - 创始人：字符串，可为空
  - 状态：字符串，如“运营中”等
  - 官网链接：字符串，完整URL
  - 创建时间/更新时间：时间戳
- 关系与约束
  - 主键：自增ID
  - 排序：按排名升序
  - 表名：app_leaderboard
- 复杂度与性能
  - 默认查询按排名排序，适合小规模榜单数据
  - 若需高频查询，建议在排名字段上建立索引

章节来源
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L24)

### 视图集与序列化：AppLeaderboardViewSet 与 AppLeaderboardSerializer
- 视图集行为
  - 自动生成CRUD接口（列表、检索、创建、更新、删除）
  - 自定义动作：POST /intelligence/leaderboard/sync/，用于触发同步命令
- 序列化器
  - ModelSerializer，字段为模型所有字段
- 性能与扩展
  - 当前未启用分页与过滤，若数据量增大，建议增加分页与搜索过滤

章节来源
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L19)
- [backend/intelligence/serializers.py](file://backend/intelligence/serializers.py#L1-L8)

### 路由与URL映射
- 入口路由：mysite/urls.py 将 /intelligence/ 前缀挂载至 intelligence/urls.py
- 视图集路由：DefaultRouter 注册 leaderboard 资源，生成标准REST路径
- 自定义动作：/intelligence/leaderboard/sync/

章节来源
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L20)
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L10)

### 同步命令：sync_trustmrr
- 功能概述
  - 从外部站点抓取表格，解析排名、名称、描述、营收/MRR、增长率、创始人、状态、官网链接
  - 使用 update_or_create 按排名写入或更新记录
  - 清理不在本次抓取中的旧记录
- 错误处理
  - 页面获取失败、无表格、未找到目标表格时输出错误信息并返回
  - 异常捕获并输出错误日志
- 性能与可靠性
  - 设置超时，避免长时间阻塞
  - 仅保留前50条有效记录，减少冗余

章节来源
- [backend/intelligence/management/commands/sync_trustmrr.py](file://backend/intelligence/management/commands/sync_trustmrr.py#L1-L111)

### 前端对接：HotAppTracking.vue
- 查询与分页
  - GET /intelligence/leaderboard/ 支持查询参数 search（模糊匹配名称）
  - 前端本地分页（每页大小可选10/20/50/100），不依赖后端分页
- 同步
  - POST /intelligence/leaderboard/sync/ 触发后端同步命令
  - 成功后重新拉取数据并刷新分页
- 展示
  - 排名徽章（前三名金牌/银牌/铜牌）
  - 可点击的官网链接
  - 更新时间格式化显示

章节来源
- [frontend/src/views/intelligence/HotAppTracking.vue](file://frontend/src/views/intelligence/HotAppTracking.vue#L1-L186)

## 依赖关系分析
- 组件耦合
  - 视图集依赖序列化器与模型
  - 自定义动作依赖管理命令
  - 前端依赖后端REST接口
- 外部依赖
  - 同步命令依赖 requests、BeautifulSoup 进行网页抓取与解析
- 可能的循环依赖
  - 当前模块内无循环导入

```mermaid
graph LR
V["views.py<br/>AppLeaderboardViewSet"] --> S["serializers.py<br/>AppLeaderboardSerializer"]
V --> M["models.py<br/>AppLeaderboard"]
V --> CMD["management/commands/sync_trustmrr.py"]
FE["HotAppTracking.vue"] --> URL["mysite/urls.py"]
URL --> R["intelligence/urls.py"]
R --> V
```

图表来源
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L19)
- [backend/intelligence/serializers.py](file://backend/intelligence/serializers.py#L1-L8)
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L24)
- [backend/intelligence/management/commands/sync_trustmrr.py](file://backend/intelligence/management/commands/sync_trustmrr.py#L1-L111)
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L20)
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L10)
- [frontend/src/views/intelligence/HotAppTracking.vue](file://frontend/src/views/intelligence/HotAppTracking.vue#L1-L186)

## 性能考虑
- 分页策略
  - 当前前端本地分页，适合中小规模数据；若数据量增长，建议后端开启分页与过滤，减少传输与渲染压力
- 查询优化
  - 在模型层面可考虑对常用查询字段添加索引（如名称、排名）
- 同步频率
  - 同步命令为一次性触发，建议结合定时任务定期执行，避免频繁抓取导致外部站点压力
- 前端渲染
  - 大列表时建议虚拟滚动或服务端分页，降低DOM节点数量

## 故障排查指南
- 同步失败
  - 检查外部站点是否可达、返回状态码是否为200
  - 查看命令输出的错误信息（如未找到表格、解析异常）
- 接口返回异常
  - 确认URL前缀 /intelligence/ 是否正确挂载
  - 确认DefaultRouter已注册 leaderboard 资源
- 前端无法加载数据
  - 检查GET /intelligence/leaderboard/ 的查询参数是否正确传递
  - 确认前端分页逻辑与后端返回结构一致

章节来源
- [backend/intelligence/management/commands/sync_trustmrr.py](file://backend/intelligence/management/commands/sync_trustmrr.py#L1-L111)
- [backend/mysite/urls.py](file://backend/mysite/urls.py#L13-L20)
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L10)
- [frontend/src/views/intelligence/HotAppTracking.vue](file://frontend/src/views/intelligence/HotAppTracking.vue#L1-L186)

## 结论
本模块通过DRF视图集快速实现了榜单数据的CRUD能力，并通过自定义动作与管理命令完成外部数据的抓取与同步。前端组件负责查询、分页与触发同步，整体结构清晰、职责明确。后续可在后端引入分页与过滤、在模型层增加索引、在前端引入服务端分页与虚拟滚动，以进一步提升性能与用户体验。

## 附录

### API定义与调用示例

- 基础路径
  - /intelligence/leaderboard/（资源路径）

- 列表与检索接口
  - 方法与路径
    - GET /intelligence/leaderboard/
    - GET /intelligence/leaderboard/{id}/
  - 请求参数
    - search：字符串，用于按名称模糊过滤
    - 说明：当前未实现服务端分页，前端本地分页
  - 响应数据
    - 列表：数组，元素为榜单记录对象
    - 记录字段（节选）：rank、name、description、revenue、growth、founder、status、website_url、created_at、updated_at
  - 状态码
    - 200：成功
    - 404：资源不存在（检索单个记录时）

- 自定义同步接口
  - 方法与路径
    - POST /intelligence/leaderboard/sync/
  - 请求体
    - 无
  - 响应数据
    - { status: "success" | "error", message: string }
  - 状态码
    - 200：成功
    - 500：同步过程中发生异常

- 实际调用示例（不含具体代码）
  - 客户端上报应用使用数据
    - 说明：当前模块未提供专门的“上报”接口；榜单数据来源于同步命令抓取外部站点
  - 管理员查询热门应用排行榜
    - GET /intelligence/leaderboard/?search=xxx
    - 响应为数组或包含results字段的对象，前端组件会根据结构选择使用
  - 手动触发同步
    - POST /intelligence/leaderboard/sync/
    - 成功后建议再次调用列表接口刷新数据

章节来源
- [backend/intelligence/views.py](file://backend/intelligence/views.py#L1-L19)
- [backend/intelligence/urls.py](file://backend/intelligence/urls.py#L1-L10)
- [frontend/src/views/intelligence/HotAppTracking.vue](file://frontend/src/views/intelligence/HotAppTracking.vue#L1-L186)

### 数据模型类图
```mermaid
classDiagram
class AppLeaderboard {
+整型 : rank
+字符串 : name
+文本 : description
+字符串 : revenue
+字符串 : growth
+字符串 : founder
+字符串 : status
+字符串 : website_url
+时间 : created_at
+时间 : updated_at
}
```

图表来源
- [backend/intelligence/models.py](file://backend/intelligence/models.py#L1-L24)

### 同步流程图
```mermaid
flowchart TD
Start(["开始"]) --> Fetch["请求外部站点页面"]
Fetch --> Status{"状态码200?"}
Status -- 否 --> LogErr["记录错误并返回"]
Status -- 是 --> Parse["解析HTML表格"]
Parse --> Found{"找到目标表格?"}
Found -- 否 --> LogErr
Found -- 是 --> Loop["遍历表格行"]
Loop --> RowOK{"行数据有效?"}
RowOK -- 否 --> Loop
RowOK -- 是 --> Upsert["update_or_create写入记录"]
Upsert --> Loop
Loop --> Done{"遍历结束"}
Done --> Clean["清理不在新数据中的旧记录"]
Clean --> Success["输出成功统计"]
LogErr --> End(["结束"])
Success --> End
```

图表来源
- [backend/intelligence/management/commands/sync_trustmrr.py](file://backend/intelligence/management/commands/sync_trustmrr.py#L1-L111)