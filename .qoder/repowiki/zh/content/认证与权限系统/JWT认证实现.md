# JWT认证实现

<cite>
**本文档引用文件**  
- [settings.py](file://backend/mysite/settings.py)
- [views.py](file://backend/user/views.py#L143-L236)
- [middleware.py](file://backend/user/middleware.py#L12-L40)
- [models.py](file://backend/user/models.py#L5-L27)
- [login.vue](file://frontend/src/views/login.vue#L173-L205)
</cite>

## 目录
1. [项目结构](#项目结构)
2. [核心组件](#核心组件)
3. [用户登录流程](#用户登录流程)
4. [JWT配置分析](#jwt配置分析)
5. [中间件实现机制](#中间件实现机制)
6. [安全性最佳实践](#安全性最佳实践)

## 项目结构

```mermaid
graph TD
backend[后端]
--> user[用户模块]
--> views[视图层]
--> models[数据模型]
--> middleware[中间件]
backend --> mysite[站点配置]
--> settings[设置文件]
frontend[前端]
--> src[源码]
--> views[视图]
--> login[登录页面]
```

**图示来源**  
- [settings.py](file://backend/mysite/settings.py)
- [views.py](file://backend/user/views.py)
- [middleware.py](file://backend/user/middleware.py)

## 核心组件

本系统基于Django框架实现JWT认证机制，主要包含以下核心组件：

- **SysUser模型**：定义用户基本信息和认证凭证
- **LoginView**：处理用户登录请求并生成JWT Token
- **JwtAuthenticationMiddleware**：拦截请求并验证Token有效性
- **前端login.vue**：提供用户登录界面和交互逻辑

**组件来源**  
- [models.py](file://backend/user/models.py#L5-L27)
- [views.py](file://backend/user/views.py#L106-L236)
- [middleware.py](file://backend/user/middleware.py#L6-L40)
- [login.vue](file://frontend/src/views/login.vue)

## 用户登录流程

用户登录流程从接收用户名、密码和验证码开始，经过身份验证后生成JWT Token。整个流程如下：

```mermaid
sequenceDiagram
participant 前端 as 前端(login.vue)
participant 后端 as 后端(LoginView)
participant 模型 as SysUser模型
前端->>后端 : 发送登录请求(用户名、密码、验证码)
后端->>后端 : 验证验证码有效性
后端->>模型 : 查询用户凭证
模型-->>后端 : 返回用户对象
后端->>后端 : 生成JWT payload
后端->>后端 : 编码为Token
后端-->>前端 : 返回Token及用户信息
```

**图示来源**  
- [login.vue](file://frontend/src/views/login.vue#L173-L205)
- [views.py](file://backend/user/views.py#L143-L236)
- [models.py](file://backend/user/models.py#L5-L27)

### 登录验证过程

1. **参数获取**：从请求参数中获取用户名、密码、验证码和验证码ID
2. **验证码校验**：检查验证码是否为空、验证码ID是否存在、验证码是否过期、验证码是否正确
3. **身份验证**：通过SysUser模型查询用户名和密码匹配的用户
4. **Token生成**：使用JWT payload处理器和编码处理器生成Token
5. **权限构建**：查询用户角色关联的菜单权限并构建菜单树

**流程来源**  
- [views.py](file://backend/user/views.py#L161-L236)

## JWT配置分析

系统通过settings.py文件中的配置项控制JWT行为。虽然具体JWT配置未在settings.py中显式定义，但通过INSTALLED_APPS和MIDDLEWARE的配置可以看出系统使用了`rest_framework_jwt`库。

```mermaid
classDiagram
class JWTConfig {
+SECRET_KEY : str
+JWT_ALGORITHM : str
+JWT_EXPIRATION_DELTA : timedelta
+JWT_ALLOW_REFRESH : bool
}
class LoginView {
+post(request) : JsonResponse
}
class JwtAuthenticationMiddleware {
+process_request(request) : HttpResponse or None
}
LoginView --> JWTConfig : "使用"
JwtAuthenticationMiddleware --> JWTConfig : "依赖"
```

**图示来源**  
- [settings.py](file://backend/mysite/settings.py#L24)
- [views.py](file://backend/user/views.py#L201-L206)
- [middleware.py](file://backend/user/middleware.py#L26-L27)

### 配置影响分析

| 配置项 | 影响 | 默认值 |
|-------|------|-------|
| SECRET_KEY | Token签名密钥 | django-insecure-... |
| JWT_ALGORITHM | 加密算法 | HS256 |
| JWT_EXPIRATION_DELTA | Token过期时间 | 5分钟 |
| JWT_ALLOW_REFRESH | 是否允许刷新Token | False |

**配置来源**  
- [settings.py](file://backend/mysite/settings.py#L24)
- [middleware.py](file://backend/user/middleware.py)

## 中间件实现机制

JWT中间件负责拦截请求并验证Token的有效性，确保只有经过认证的请求才能访问受保护的资源。

```mermaid
flowchart TD
Start([请求进入]) --> CheckPath["检查请求路径"]
CheckPath --> IsWhiteList{"路径在白名单中?"}
IsWhiteList --> |是| AllowRequest["允许请求通过"]
IsWhiteList --> |否| ExtractToken["从请求头提取Token"]
ExtractToken --> ValidateToken["验证Token有效性"]
ValidateToken --> IsExpired{"Token是否过期?"}
IsExpired --> |是| Return401["返回401错误"]
IsExpired --> |否| IsValid{"Token是否有效?"}
IsValid --> |否| Return401
IsValid --> |是| AllowRequest
AllowRequest --> End([继续处理请求])
Return401 --> End
```

**图示来源**  
- [middleware.py](file://backend/user/middleware.py#L12-L40)

### 中间件工作流程

1. **路径检查**：判断请求路径是否在白名单中（/user/login, /user/captcha）或以/media开头
2. **Token提取**：从HTTP_AUTHORIZATION请求头中获取Token
3. **Token验证**：使用JWT_DECODE_HANDLER解码并验证Token
4. **异常处理**：
   - ExpiredSignatureError：Token过期，返回"Token过期，请重新登录！"
   - InvalidTokenError：Token无效，返回"Token验证失败！"
   - PyJWTError：其他JWT异常，返回"Token验证异常！"

**流程来源**  
- [middleware.py](file://backend/user/middleware.py#L12-L40)

## 安全性最佳实践

### Token刷新策略建议

1. **短期Token**：设置较短的过期时间（如15-30分钟），减少Token泄露风险
2. **刷新Token**：实现刷新Token机制，允许用户在不重新登录的情况下获取新Token
3. **滑动过期**：用户每次请求时更新Token过期时间，提升用户体验

### 安全性配置建议

1. **HTTPS传输**：强制使用HTTPS协议传输Token，防止中间人攻击
2. **HttpOnly Cookie**：将Token存储在HttpOnly Cookie中，防止XSS攻击
3. **SameSite属性**：设置Cookie的SameSite属性为Strict或Lax，防止CSRF攻击
4. **CORS配置**：严格限制跨域请求来源，避免Token被恶意网站获取

### 防止重放攻击

1. **一次性验证码**：验证码使用后立即失效，防止重复使用
2. **Token黑名单**：实现Token黑名单机制，登出后使Token失效
3. **请求时间戳**：在Token中包含时间戳，拒绝过期的请求
4. **IP绑定**：将Token与用户IP地址绑定，增加安全性

**安全实践来源**  
- [middleware.py](file://backend/user/middleware.py#L14-L15)
- [views.py](file://backend/user/views.py#L193-L194)
- [login.vue](file://frontend/src/views/login.vue#L189-L190)