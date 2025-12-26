"""
用户模块单元测试

测试用户模块的核心功能,包括:
- 行为验证码
- 图片验证码
- 用户登录
- 用户CRUD
- 头像上传
- 密码重置
"""
import pytest
import json
from django.urls import reverse
from user.models import SysUser
from tests.factories import SysUserFactory, SysDeptFactory


@pytest.mark.django_db
class TestBehaviorCaptcha:
    """行为验证码测试"""
    
    def test_behavior_verification_success(self, client):
        """测试行为验证通过"""
        response = client.post('/user/behavior-captcha', 
            data=json.dumps({
                'mouse_moves': 5,
                'key_presses': 3,
                'time_spent': 1000,
                'mouse_path': [[0, 0], [10, 10]]
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        assert 'token' in data
        assert len(data['token']) == 16
    
    def test_behavior_verification_insufficient_mouse_moves(self, client):
        """测试鼠标移动不足"""
        response = client.post('/user/behavior-captcha',
            data=json.dumps({
                'mouse_moves': 1,
                'key_presses': 3,
                'time_spent': 1000
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 400
        assert '行为验证失败' in data['info']
    
    def test_behavior_verification_insufficient_key_presses(self, client):
        """测试按键不足"""
        response = client.post('/user/behavior-captcha',
            data=json.dumps({
                'mouse_moves': 5,
                'key_presses': 0,
                'time_spent': 1000
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 400
    
    def test_behavior_verification_insufficient_time(self, client):
        """测试停留时间不足"""
        response = client.post('/user/behavior-captcha',
            data=json.dumps({
                'mouse_moves': 5,
                'key_presses': 3,
                'time_spent': 100
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 400


@pytest.mark.django_db
class TestImageCaptcha:
    """图片验证码测试"""
    
    def test_generate_captcha_id(self, client):
        """测试生成验证码ID"""
        response = client.get('/user/captcha?get_id=1')
        
        assert response.status_code == 200
        data = response.json()
        assert 'captcha_id' in data
        assert 'image_url' in data
        assert len(data['captcha_id']) == 8
    
    def test_get_captcha_image(self, client, mock_captcha_id):
        """测试获取验证码图片"""
        response = client.get(f'/user/captcha?id={mock_captcha_id}')
        
        assert response.status_code == 200
        assert response['Content-Type'] == 'image/png'
    
    def test_get_nonexistent_captcha(self, client):
        """测试获取不存在的验证码"""
        response = client.get('/user/captcha?id=nonexistent')
        
        assert response.status_code == 404


@pytest.mark.django_db
class TestUserLogin:
    """用户登录测试"""
    
    def test_login_success(self, client, test_user, mock_behavior_token):
        """测试登录成功"""
        response = client.post('/user/login', {
            'username': test_user.username,
            'password': test_user.password,
            'behavior_token': mock_behavior_token
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        assert 'token' in data
        assert 'user' in data
        assert data['user']['username'] == test_user.username
    
    def test_login_wrong_password(self, client, test_user, mock_behavior_token):
        """测试密码错误"""
        response = client.post('/user/login', {
            'username': test_user.username,
            'password': 'wrongpassword',
            'behavior_token': mock_behavior_token
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 500
        assert '用户名或者密码错误' in data['info']
    
    def test_login_nonexistent_user(self, client, mock_behavior_token):
        """测试用户不存在"""
        response = client.post('/user/login', {
            'username': 'nonexistent',
            'password': '123456',
            'behavior_token': mock_behavior_token
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 500
    
    def test_login_without_behavior_token(self, client, test_user):
        """测试缺少行为验证token"""
        response = client.post('/user/login', {
            'username': test_user.username,
            'password': test_user.password
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 400
        assert '请完成安全验证' in data['info']
    
    def test_login_with_expired_token(self, client, test_user):
        """测试过期的token"""
        response = client.post('/user/login', {
            'username': test_user.username,
            'password': test_user.password,
            'behavior_token': 'expired_token'
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 400


@pytest.mark.django_db
class TestUserCRUD:
    """用户CRUD测试"""
    
    def test_create_user(self, client):
        """测试创建用户"""
        dept = SysDeptFactory()
        
        response = client.post('/user/save',
            data=json.dumps({
                'id': -1,
                'username': 'newuser',
                'password': '123456',
                'email': 'newuser@example.com',
                'phonenumber': '13800138000',
                'dept_id': dept.id
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        assert data['info'] == '用户添加成功！'
        
        # 验证用户已创建
        user = SysUser.objects.get(username='newuser')
        assert user.email == 'newuser@example.com'
    
    def test_update_user(self, client, test_user):
        """测试更新用户"""
        response = client.post('/user/save',
            data=json.dumps({
                'id': test_user.id,
                'email': 'updated@example.com',
                'phonenumber': '13900139000'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        
        # 验证用户信息已更新
        test_user.refresh_from_db()
        assert test_user.email == 'updated@example.com'
    
    def test_delete_user(self, client, test_user):
        """测试删除用户"""
        response = client.delete('/user/delete',
            data=json.dumps({'idList': [test_user.id]}),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        
        # 验证用户已删除
        assert not SysUser.objects.filter(id=test_user.id).exists()
    
    def test_search_users(self, client):
        """测试搜索用户"""
        # 使用 create_batch 创建多个用户
        for i in range(5):
            SysUserFactory(username=f'search_{i}')
        
        response = client.post('/user/search',
            data=json.dumps({
                'pageNum': 1,
                'pageSize': 10,
                'query': 'search'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        assert len(data['userList']) == 5
        assert data['total'] >= 5


@pytest.mark.django_db
class TestPasswordReset:
    """密码重置测试"""
    
    def test_reset_password(self, client, test_user):
        """测试重置密码"""
        response = client.get(f'/user/password?id={test_user.id}')
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        
        # 验证密码已重置为默认值
        test_user.refresh_from_db()
        assert test_user.password == '123456'


@pytest.mark.django_db
class TestUserStatus:
    """用户状态测试"""
    
    def test_update_user_status(self, client, test_user):
        """测试更新用户状态"""
        response = client.post('/user/status',
            data=json.dumps({
                'id': test_user.id,
                'status': '1'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        
        # 验证状态已更新
        test_user.refresh_from_db()
        assert test_user.status == '1'


@pytest.mark.django_db  
class TestUserModel:
    """用户模型测试"""
    
    def test_username_unique_constraint(self):
        """测试用户名唯一性约束"""
        SysUserFactory(username='unique_user')
        
        with pytest.raises(Exception):
            SysUserFactory(username='unique_user')
    
    def test_user_str_representation(self, test_user):
        """测试用户字符串表示"""
        assert str(test_user) == test_user.username
    
    def test_user_dept_relationship(self):
        """测试用户-部门关系"""
        dept = SysDeptFactory(name='技术部')
        user = SysUserFactory(dept=dept)
        
        assert user.dept.name == '技术部'
        assert user in dept.users.all()
