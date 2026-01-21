# Nginx服务器配置

<cite>
**本文引用的文件**
- [README.md](file://README.md)
- [vue.config.js](file://frontend/vue.config.js)
- [settings.py](file://backend/mysite/settings.py)
- [urls.py](file://backend/mysite/urls.py)
- [wsgi.py](file://backend/mysite/wsgi.py)
- [requirements.txt](file://backend/requirements.txt)
- [middleware.py](file://backend/user/middleware.py)
- [start_django.sh](file://scripts/start_django.sh)
- [start_vue.sh](file://scripts/start_vue.sh)
</cite>

## 目录
1. [引言](#引言)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 引言
本文件面向希望在生产环境中以Nginx作为反向代理与静态资源服务的团队，围绕本仓库的前后端分离架构，系统性地说明如何配置Nginx以实现：
- 反向代理：将前端静态页面与API请求转发至后端服务
- 静态文件服务：托管前端构建产物与Django媒体文件
- WebSocket代理：为实时通信场景提供代理能力
- SSL/TLS与HTTPS重定向：启用Let’s Encrypt证书与安全配置
- 性能优化：gzip压缩、缓存策略、连接数限制、超时设置
- 日志与访问控制：访问日志、错误日志与基础访问控制

本说明严格依据仓库现有配置与部署流程，避免臆造未出现的配置项。

## 项目结构
本项目采用前后端分离架构：
- 前端：Vue 3 应用，开发时通过本地开发服务器提供静态资源与API代理
- 后端：Django 5.2 应用，提供REST API、GraphQL与媒体文件服务
- 部署：后端使用WSGI容器（如Gunicorn）运行，前端构建产物交由Nginx托管

```mermaid
graph TB
subgraph "客户端"
Browser["浏览器"]
end
subgraph "Nginx"
NConf["Nginx配置<br/>反向代理/静态资源/SSL"]
end
subgraph "后端"
DjangoWSGI["Django WSGI应用"]
Gunicorn["WSGI容器(Gunicorn)"]
MySQL["MySQL数据库"]
end
subgraph "前端"
VueDev["Vue开发服务器(开发环境)"]
BuildOut["前端构建产物(dist)"]
end
Browser --> NConf
NConf --> |静态资源| BuildOut
NConf --> |API/GraphQL/媒体| DjangoWSGI
DjangoWSGI --> Gunicorn
Gunicorn --> DjangoWSGI
DjangoWSGI --> MySQL
```

图表来源
- [README.md](file://README.md#L322-L348)
- [vue.config.js](file://frontend/vue.config.js#L14-L52)
- [settings.py](file://backend/mysite/settings.py#L174-L197)
- [urls.py](file://backend/mysite/urls.py#L13-L25)
- [wsgi.py](file://backend/mysite/wsgi.py#L1-L17)

章节来源
- [README.md](file://README.md#L322-L348)
- [vue.config.js](file://frontend/vue.config.js#L14-L52)
- [settings.py](file://backend/mysite/settings.py#L174-L197)
- [urls.py](file://backend/mysite/urls.py#L13-L25)
- [wsgi.py](file://backend/mysite/wsgi.py#L1-L17)

## 核心组件
- 前端静态资源与API代理
  - 开发阶段：Vue开发服务器通过代理将/api、/graphql等请求转发至后端
  - 生产阶段：Nginx直接托管前端构建产物，同时代理API/GraphQL/媒体请求至后端
- 后端服务
  - Django提供REST API、GraphQL、媒体文件服务；通过WSGI容器对外提供服务
- Nginx
  - 作为反向代理与静态资源服务器，负责HTTPS终止、压缩、缓存与上游健康检查

章节来源
- [vue.config.js](file://frontend/vue.config.js#L14-L52)
- [settings.py](file://backend/mysite/settings.py#L174-L197)
- [urls.py](file://backend/mysite/urls.py#L13-L25)
- [wsgi.py](file://backend/mysite/wsgi.py#L1-L17)
- [README.md](file://README.md#L322-L348)

## 架构总览
下图展示生产环境中的典型流量走向：浏览器请求经Nginx，静态资源直接由Nginx返回，API/GraphQL/媒体请求由Nginx反向代理至后端WSGI容器。

```mermaid
sequenceDiagram
participant C as "客户端"
participant N as "Nginx"
participant F as "前端静态资源"
participant D as "Django WSGI"
participant G as "WSGI容器(Gunicorn)"
C->>N : "HTTP/HTTPS 请求"
alt "静态资源"
N->>F : "读取构建产物"
F-->>N : "返回静态文件"
N-->>C : "响应静态资源"
else "API/GraphQL/媒体"
N->>D : "反向代理转发"
D->>G : "WSGI调用"
G-->>D : "响应"
D-->>N : "响应"
N-->>C : "响应"
end
```

图表来源
- [README.md](file://README.md#L322-L348)
- [urls.py](file://backend/mysite/urls.py#L13-L25)
- [wsgi.py](file://backend/mysite/wsgi.py#L1-L17)

## 详细组件分析

### 反向代理与静态资源服务
- 前端静态资源
  - 生产环境应将前端构建产物（dist目录）交由Nginx托管，避免后端处理静态请求
- API与GraphQL代理
  - 将/api、/graphql、/media等路径转发至后端WSGI容器
- 上游配置
  - 建议使用upstream块定义后端地址，便于扩展与负载均衡

章节来源
- [vue.config.js](file://frontend/vue.config.js#L14-L52)
- [urls.py](file://backend/mysite/urls.py#L13-L25)
- [README.md](file://README.md#L322-L348)

### 位置块(location)与路径匹配
- 静态资源
  - 使用location块精确匹配前端构建产物路径，避免与后端路由冲突
- API/GraphQL/媒体
  - 使用location块将/api、/graphql、/media等前缀代理至后端
- 路由优先级
  - 静态资源优先于后端代理，确保静态文件不被误代理

章节来源
- [urls.py](file://backend/mysite/urls.py#L13-L25)
- [settings.py](file://backend/mysite/settings.py#L174-L197)

### WebSocket代理
- WebSocket升级
  - 在location块中设置必要的头部以支持WebSocket升级
- 代理目标
  - 将WebSocket请求转发至后端WSGI容器或专用WebSocket服务

章节来源
- [urls.py](file://backend/mysite/urls.py#L13-L25)

### SSL/TLS与HTTPS重定向
- Let’s Encrypt
  - 使用certbot申请与续期证书，结合Nginx配置启用HTTPS
- 安全配置
  - 启用TLS最小版本、禁用弱加密套件、开启HSTS与安全头部
- 重定向
  - 将HTTP请求重定向至HTTPS，确保全站加密

章节来源
- [README.md](file://README.md#L322-L348)

### gzip压缩与缓存策略
- 压缩
  - 对文本类资源启用gzip压缩，提升传输效率
- 缓存
  - 对静态资源设置长缓存，对动态内容禁用缓存或设置短缓存
- ETag/Last-Modified
  - 合理使用ETag与Last-Modified以减少带宽消耗

章节来源
- [README.md](file://README.md#L322-L348)

### 连接数限制与超时设置
- 连接数
  - 限制单个IP并发连接数，防止滥用
- 超时
  - 合理设置proxy_connect_timeout、proxy_send_timeout、proxy_read_timeout
- 上传限制
  - 限制客户端上传大小，避免资源耗尽

章节来源
- [README.md](file://README.md#L322-L348)

### 日志配置与访问控制
- 访问日志
  - 记录请求路径、状态码、响应时间、客户端IP等
- 错误日志
  - 记录代理错误、上游不可达等异常
- 访问控制
  - 基于IP白名单/黑名单、速率限制等基础防护

章节来源
- [README.md](file://README.md#L322-L348)

## 依赖关系分析
- 前端开发代理
  - Vue开发服务器通过代理将/api、/graphql等请求转发至后端，便于本地联调
- 后端WSGI
  - Django通过WSGI接口对外提供服务，部署时由WSGI容器承载
- 依赖与端口
  - 后端依赖与端口在脚本中体现，前端开发端口与后端端口在文档中给出

```mermaid
graph LR
VueDev["Vue开发服务器"] --> |代理| DjangoLocal["Django本地服务(8000)"]
Nginx["Nginx"] --> |反代| DjangoWSGI["Django WSGI"]
DjangoWSGI --> Gunicorn["WSGI容器"]
Gunicorn --> DjangoWSGI
```

图表来源
- [vue.config.js](file://frontend/vue.config.js#L14-L52)
- [README.md](file://README.md#L126-L149)
- [wsgi.py](file://backend/mysite/wsgi.py#L1-L17)

章节来源
- [vue.config.js](file://frontend/vue.config.js#L14-L52)
- [README.md](file://README.md#L126-L149)
- [wsgi.py](file://backend/mysite/wsgi.py#L1-L17)

## 性能考虑
- 静态资源
  - 将构建产物置于Nginx，减少后端压力
- 压缩与缓存
  - 启用gzip与合理的缓存策略，降低带宽与延迟
- 并发与超时
  - 合理设置worker_connections、keepalive_timeout与代理超时
- 上传与限流
  - 限制上传大小与请求频率，保障稳定性

章节来源
- [README.md](file://README.md#L322-L348)

## 故障排查指南
- CORS与跨域
  - 后端已配置CORS，若仍出现跨域问题，检查Nginx代理是否正确传递Origin与凭证
- 代理路径
  - 确保/api、/graphql、/media等路径代理至后端，避免路径前缀不一致导致404
- 静态资源404
  - 确认Nginx静态资源根目录与构建产物路径一致
- 证书与HTTPS
  - 确认证书链完整、私钥权限正确、HSTS与安全头部生效
- 日志定位
  - 通过Nginx访问日志与错误日志定位问题，关注4xx/5xx状态码与上游错误

章节来源
- [settings.py](file://backend/mysite/settings.py#L71-L93)
- [urls.py](file://backend/mysite/urls.py#L13-L25)
- [README.md](file://README.md#L322-L348)

## 结论
本项目具备清晰的前后端分离架构，生产环境可通过Nginx实现高性能、安全的静态资源服务与API代理。结合Let’s Encrypt证书与合理的性能优化配置，可在保证安全性的同时显著提升用户体验。建议在上线前完成代理路径校验、证书部署与日志监控，确保稳定运行。

## 附录
- 关键端口与路径
  - 前端开发端口：8080
  - 后端开发端口：8000
  - API/GraphQL/媒体路径：/api、/graphql、/media
- 依赖参考
  - 后端依赖：Django、djangorestframework、graphene-django、PyJWT等
- 部署参考
  - 后端收集静态文件与WSGI容器启动流程

章节来源
- [README.md](file://README.md#L126-L149)
- [README.md](file://README.md#L322-L348)
- [requirements.txt](file://backend/requirements.txt#L1-L31)