---
trigger: always_on
---
# 项目编码规范

## 1. 技术栈约束

**规则描述**: 本项目采用前后端分离架构，严格遵循以下技术栈选型，不得随意引入未经评估的框架或库。

### 后端技术栈
| 类型 | 技术 | 版本 |
|------|------|------|
| 框架 | Django | 5.2 |
| REST API | Django REST Framework | - |
| GraphQL | graphene-django | - |
| 数据库 | MySQL | 8.0+ |
| 认证 | djangorestframework-simplejwt (JWT) | - |
| AI集成 | LangChain + 通义千问 | 0.3.0+ |
| 配置管理 | python-decouple | - |

### 前端技术栈
| 类型 | 技术 | 版本 |
|------|------|------|
| 框架 | Vue | 3.2+ |
| 路由 | Vue Router | 4.0+ |
| 状态管理 | Vuex | 4.0+ |
| UI组件库 | Element Plus | 2.2+ |
| HTTP客户端 | Axios | 1.7+ |
| 样式预处理 | Sass | - |

**具体示例**:
- 正确: 使用 Element Plus 的表格组件 `<el-table>`
- 错误: 引入 Ant Design Vue 或其他UI库

---

## 2. 命名规范

**规则描述**: 遵循特定语言的命名约定，确保代码一致性和可读性。

### Python (后端)
| 类型 | 规范 | 示例 |
|------|------|------|
| 函数/方法 | snake_case | `def get_user_info():` |
| 变量 | snake_case | `user_message = "..."` |
| 类名 | PascalCase | `class SysUser:` |
| 常量 | UPPER_SNAKE_CASE | `QWEN_API_KEY = "..."` |
| 私有变量 | _snake_case | `_internal_cache = {}` |

### JavaScript (前端)
| 类型 | 规范 | 示例 |
|------|------|------|
| 函数 | camelCase | `function sendMessage() {}` |
| 变量 | camelCase | `const chatHistory = []` |
| 组件名 | PascalCase | `ChatBot.vue` |
| 常量 | UPPER_SNAKE_CASE | `const BASE_URL = "..."` |

### API 路由
| 规范 | 示例 |
|------|------|
| RESTful 风格 | `/api/users`, `/api/roles/{id}` |
| 使用小写和连字符 | `/api/hot-apps`, `/api/user-center` |
| 版本控制(可选) | `/api/v1/users` |

---

## 3. 数据库安全

**规则描述**: 所有数据库操作必须防止 SQL 注入攻击。

### 规则要求
1. **优先使用 Django ORM**，避免直接写 SQL
2. 必须使用原生 SQL 时，**必须使用参数化查询**
3. **严禁字符串拼接 SQL**

**具体示例**:
```python
# ✅ 正确: 使用 Django ORM
user = SysUser.objects.filter(user_id=user_id).first()

# ✅ 正确: 参数化查询
cursor.execute("SELECT * FROM users WHERE user_id = %s", (user_id,))

# ❌ 错误: 字符串拼接
cursor.execute(f"SELECT * FROM users WHERE user_id = '{user_id}'")
```

---

## 4. 依赖管理

**规则描述**: 确保依赖安装的速度和稳定性。

### Python 依赖
```bash
# 使用清华镜像源安装
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/

# 安装单个包
pip install package_name -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

### Node.js 依赖
```bash
# 设置淘宝镜像
npm config set registry https://registry.npmmirror.com

# 安装依赖
npm install
```

### 新增依赖规则
- 新增 Python 依赖后，必须更新 `requirements.txt`
- 新增 Node 依赖后，确保 `package.json` 和 `package-lock.json` 同步提交

---

## 5. 配置安全

**规则描述**: 敏感信息必须通过环境变量管理，禁止硬编码。

### 必须放入 `.env` 的配置
- 数据库连接信息 (密码、主机)
- API 密钥 (QWEN_API_KEY 等)
- JWT 密钥
- 第三方服务凭证

### 配置文件要求
| 文件 | 用途 | Git 管理 |
|------|------|----------|
| `.env` | 存储真实配置 | ❌ 禁止提交 |
| `.env.example` | 配置模板 | ✅ 必须提交 |

**具体示例**:
```python
# ✅ 正确: 从环境变量读取
from decouple import config
db_password = config('DB_PASSWORD')
api_key = config('QWEN_API_KEY', default='')

# ❌ 错误: 硬编码敏感信息
db_password = '123456'
```

---

## 6. 错误处理规范

**规则描述**: 统一的错误处理机制，确保系统健壮性和可调试性。

### 后端错误处理
```python
# 使用 try-except 捕获异常
try:
    result = some_operation()
except SpecificException as e:
    logger.error(f"操作失败: {e}")
    return JsonResponse({'code': 500, 'msg': '操作失败'})
```

### 前端错误处理
```javascript
// 统一处理 API 错误
try {
    const res = await api.getData()
} catch (error) {
    ElMessage.error(error.message || '请求失败')
}
```

---

## 7. API 响应格式规范

**规则描述**: 所有 API 接口必须遵循统一的响应格式。

### 标准响应结构
```json
{
    "code": 200,
    "msg": "操作成功",
    "data": { ... }
}
```

### 状态码定义
| code | 含义 |
|------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未授权/Token 失效 |
| 403 | 权限不足 |
| 500 | 服务器内部错误 |

---

## 8. Git 提交规范

**规则描述**: 规范的提交信息便于追溯和协作。

### 提交格式
```
<type>(<scope>): <subject>

<body>
```

### Type 类型
| 类型 | 描述 |
|------|------|
| feat | 新功能 |
| fix | 修复 bug |
| docs | 文档变更 |
| style | 代码格式 (不影响功能) |
| refactor | 重构 (不是新功能也不是修复) |
| test | 添加测试 |
| chore | 构建/工具变动 |

**具体示例**:
```
feat(user): 添加用户头像上传功能

- 支持 jpg/png 格式
- 限制文件大小 2MB
```

---

## 9. 注释规范

**规则描述**: 关键代码必须有清晰的注释说明。

### Python 文档字符串
```python
def get_user_by_id(user_id: int) -> SysUser:
    """
    根据用户ID获取用户信息
    
    Args:
        user_id: 用户唯一标识
        
    Returns:
        SysUser 对象，不存在返回 None
    """
    return SysUser.objects.filter(id=user_id).first()
```

### JavaScript 注释
```javascript
/**
 * 发送聊天消息
 * @param {string} message - 用户消息内容
 * @returns {Promise<Object>} AI 回复内容
 */
async function sendMessage(message) { ... }
```

---

## 10. 前端代码规范

**规则描述**: 保持 Vue 组件代码的一致性和可维护性。

### 组件结构顺序
```vue
<template>
  <!-- 模板内容 -->
</template>

<script>
// 1. 导入语句
// 2. 组件定义
export default {
  name: 'ComponentName',
  components: {},
  props: {},
  data() {},
  computed: {},
  watch: {},
  created() {},
  mounted() {},
  methods: {}
}
</script>

<style scoped>
/* 样式 */
</style>
```

### 其他规则
- 使用 `scoped` 样式避免污染全局
- Props 必须定义类型和默认值
- 事件名使用 kebab-case: `@update-user`

---

## 检查清单

在提交代码前，请确认：

- [ ] 敏感信息未硬编码
- [ ] 数据库操作使用 ORM 或参数化查询
- [ ] 命名符合规范
- [ ] API 响应格式统一
- [ ] 关键代码有注释
- [ ] 提交信息格式正确
