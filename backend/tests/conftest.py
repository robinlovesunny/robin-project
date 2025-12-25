"""
全局 pytest fixture 配置

提供跨测试用例共享的测试工具和数据准备
"""
import pytest
from django.test import Client
from rest_framework.test import APIClient
import responses

from tests.factories import (
    SysUserFactory,
    SysRoleFactory,
    SysMenuFactory,
    SysDeptFactory,
    SysPostFactory
)


@pytest.fixture
def api_client():
    """提供 Django REST framework API 客户端"""
    return APIClient()


@pytest.fixture
def client():
    """提供 Django 测试客户端"""
    return Client()


@pytest.fixture
def test_user(db):
    """创建测试用户"""
    return SysUserFactory(username='testuser', password='123456')


@pytest.fixture
def admin_user(db):
    """创建管理员用户"""
    user = SysUserFactory(username='admin', password='admin123')
    return user


@pytest.fixture
def test_role(db):
    """创建测试角色"""
    return SysRoleFactory(name='测试角色', code='test_role')


@pytest.fixture
def test_menu(db):
    """创建测试菜单"""
    return SysMenuFactory(name='测试菜单', path='/test')


@pytest.fixture
def test_dept(db):
    """创建测试部门"""
    return SysDeptFactory(name='测试部门')


@pytest.fixture
def test_post(db):
    """创建测试岗位"""
    return SysPostFactory(code='test_post', name='测试岗位')


@pytest.fixture
def mock_behavior_token():
    """模拟行为验证token"""
    import hashlib
    import time
    token = hashlib.md5(f"{time.time()}test".encode()).hexdigest()[:16]
    # 将token存入全局缓存
    from user.views import _behavior_tokens
    _behavior_tokens[token] = {
        'expire_time': time.time() + 60,
        'verified': True
    }
    return token


@pytest.fixture
def mock_captcha_id():
    """模拟验证码ID"""
    import hashlib
    import time
    captcha_id = hashlib.md5(f"{time.time()}".encode()).hexdigest()[:8]
    # 将验证码存入全局缓存
    from user.views import _captcha_storage
    _captcha_storage[captcha_id] = {
        'code': 'TEST',
        'expire_time': time.time() + 300,
        'image_data': 'base64encodedimage'
    }
    return captcha_id


@pytest.fixture
def mock_responses():
    """提供 HTTP Mock 工具"""
    with responses.RequestsMock() as rsps:
        yield rsps


@pytest.fixture(autouse=True)
def reset_faker_seed():
    """每个测试用例重置 Faker 随机种子,确保可重现"""
    from faker import Faker
    fake = Faker()
    fake.seed_instance(12345)
    yield
    fake.seed_instance(None)


@pytest.fixture
def authenticated_client(client, test_user):
    """提供已认证的客户端"""
    from rest_framework_jwt.settings import api_settings
    
    jwt_payload_handler = api_settings.JWT_PAYLOAD_HANDLER
    jwt_encode_handler = api_settings.JWT_ENCODE_HANDLER
    
    payload = jwt_payload_handler(test_user)
    token = jwt_encode_handler(payload)
    
    client.defaults['HTTP_AUTHORIZATION'] = f'Bearer {token}'
    return client


@pytest.fixture(scope='session')
def django_db_setup():
    """配置测试数据库"""
    from django.conf import settings
    
    # 使用内存数据库加速测试
    settings.DATABASES['default'] = {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
        'ATOMIC_REQUESTS': False,
        'AUTOCOMMIT': True,
        'CONN_MAX_AGE': 0,
        'OPTIONS': {},
        'TIME_ZONE': None,
        'USER': '',
        'PASSWORD': '',
        'HOST': '',
        'PORT': '',
    }
