# 单元测试说明

## 已实现的测试

### 用户模块测试 (test_user_views.py)

覆盖以下功能:

1. **行为验证码测试**
   - 验证通过场景
   - 鼠标移动不足
   - 按键不足  
   - 停留时间不足

2. **图片验证码测试**
   - 生成验证码ID
   - 获取验证码图片
   - 获取不存在的验证码

3. **用户登录测试**
   - 登录成功
   - 密码错误
   - 用户不存在
   - 缺少行为验证token
   - token过期

4. **用户CRUD测试**
   - 创建用户
   - 更新用户
   - 删除用户
   - 搜索用户

5. **密码重置测试**
6. **用户状态测试**
7. **用户模型测试**

## 运行测试

```bash
# 运行所有测试
./scripts/run_tests.sh

# 仅运行用户模块测试
cd backend && pytest tests/unit/test_user_views.py -v

# 运行指定测试类
pytest tests/unit/test_user_views.py::TestUserLogin -v

# 运行指定测试方法
pytest tests/unit/test_user_views.py::TestUserLogin::test_login_success -v
```

## 后续扩展

需要补充的测试模块:
- 角色模块测试 (test_role_views.py)
- 菜单模块测试 (test_menu_views.py)
- LLM模块测试 (test_llm_service.py)
- 组织管理测试 (test_bsns_views.py)
