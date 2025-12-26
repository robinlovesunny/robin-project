"""
模型层单元测试

专注测试各模块的模型层:
- 字段验证
- 关系测试
- 模型方法
"""
import pytest
from datetime import date
from user.models import SysUser, SysUserPost
from role.models import SysRole, SysUserRole
from menu.models import SysMenu, SysRoleMenu
from bsns.models import SysDept, SysPost
from intelligence.models import AppLeaderboard
from tests.factories import (
    SysUserFactory, SysRoleFactory, SysMenuFactory,
    SysDeptFactory, SysPostFactory
)


@pytest.mark.django_db
class TestSysUserModel:
    """系统用户模型测试"""
    
    def test_user_creation(self):
        """测试用户创建"""
        user = SysUserFactory()
        assert user.id is not None
        assert user.username is not None
    
    def test_user_with_dept(self):
        """测试用户部门关系"""
        dept = SysDeptFactory(name='技术部')
        user = SysUserFactory(dept=dept)
        assert user.dept.name == '技术部'
    
    def test_user_status_field(self):
        """测试用户状态字段"""
        user = SysUserFactory(status='0')
        assert user.status == '0'
        
        user.status = '1'
        user.save()
        assert user.status == '1'
    
    def test_user_email_field(self):
        """测试用户邮箱字段"""
        user = SysUserFactory(email='test@example.com')
        assert '@' in user.email


@pytest.mark.django_db
class TestSysRoleModel:
    """系统角色模型测试"""
    
    def test_role_creation(self):
        """测试角色创建"""
        role = SysRoleFactory()
        assert role.id is not None
        assert role.code is not None
    
    def test_role_name_field(self):
        """测试角色名称字段"""
        role = SysRoleFactory(name='测试角色')
        assert role.name == '测试角色'


@pytest.mark.django_db
class TestSysMenuModel:
    """系统菜单模型测试"""
    
    def test_menu_creation(self):
        """测试菜单创建"""
        menu = SysMenuFactory()
        assert menu.id is not None
        assert menu.path is not None
    
    def test_menu_type_field(self):
        """测试菜单类型字段"""
        menu = SysMenuFactory(menu_type='C')
        assert menu.menu_type == 'C'
    
    def test_menu_parent_id(self):
        """测试菜单父ID"""
        parent = SysMenuFactory(parent_id=0)
        child = SysMenuFactory(parent_id=parent.id)
        assert child.parent_id == parent.id


@pytest.mark.django_db
class TestSysDeptModel:
    """部门模型测试"""
    
    def test_dept_creation(self):
        """测试部门创建"""
        dept = SysDeptFactory()
        assert dept.id is not None
        assert dept.name is not None
    
    def test_dept_parent_relation(self):
        """测试部门父子关系"""
        parent = SysDeptFactory(name='总部')
        child = SysDeptFactory(name='分部', parent=parent)
        assert child.parent == parent
    
    def test_dept_status_field(self):
        """测试部门状态"""
        dept = SysDeptFactory(status='0')
        assert dept.status == '0'


@pytest.mark.django_db
class TestSysPostModel:
    """岗位模型测试"""
    
    def test_post_creation(self):
        """测试岗位创建"""
        post = SysPostFactory()
        assert post.id is not None
        assert post.code is not None
    
    def test_post_status_field(self):
        """测试岗位状态"""
        post = SysPostFactory(status='0')
        assert post.status == '0'


@pytest.mark.django_db
class TestUserPostRelation:
    """用户岗位关系测试"""
    
    def test_user_post_creation(self):
        """测试用户岗位关联创建"""
        user = SysUserFactory()
        post = SysPostFactory()
        user_post = SysUserPost.objects.create(user=user, post=post)
        
        assert user_post.user == user
        assert user_post.post == post
    
    def test_user_multiple_posts(self):
        """测试用户多岗位"""
        user = SysUserFactory()
        post1 = SysPostFactory(code='dev')
        post2 = SysPostFactory(code='manager')
        
        SysUserPost.objects.create(user=user, post=post1)
        SysUserPost.objects.create(user=user, post=post2)
        
        user_posts = SysUserPost.objects.filter(user=user)
        assert user_posts.count() == 2


@pytest.mark.django_db
class TestUserRoleRelation:
    """用户角色关系测试"""
    
    def test_user_role_creation(self):
        """测试用户角色关联创建"""
        user = SysUserFactory()
        role = SysRoleFactory()
        user_role = SysUserRole.objects.create(user=user, role=role)
        
        assert user_role.user == user
        assert user_role.role == role


@pytest.mark.django_db
class TestRoleMenuRelation:
    """角色菜单关系测试"""
    
    def test_role_menu_creation(self):
        """测试角色菜单关联创建"""
        role = SysRoleFactory()
        menu = SysMenuFactory()
        role_menu = SysRoleMenu.objects.create(role=role, menu=menu)
        
        assert role_menu.role == role
        assert role_menu.menu == menu


@pytest.mark.django_db
class TestAppLeaderboardModel:
    """应用排行榜模型测试"""
    
    def test_app_creation(self):
        """测试应用创建"""
        app = AppLeaderboard.objects.create(
            rank=1,
            name='测试应用',
            description='测试描述',
            revenue='$10k',
            growth='20%'
        )
        assert app.id is not None
        assert app.name == '测试应用'
    
    def test_app_ranking(self):
        """测试应用排名"""
        app = AppLeaderboard.objects.create(
            rank=5,
            name='热门应用',
            revenue='$50k'
        )
        assert app.rank == 5


@pytest.mark.django_db
class TestModelStr:
    """模型字符串表示测试"""
    
    def test_user_str(self):
        """测试用户字符串表示"""
        user = SysUserFactory(username='testuser')
        assert str(user) == 'testuser'
    
    def test_role_str(self):
        """测试角色字符串表示"""
        role = SysRoleFactory(name='管理员')
        assert str(role) == '管理员'
    
    def test_menu_str(self):
        """测试菜单字符串表示"""
        menu = SysMenuFactory(name='用户管理')
        assert str(menu) == '用户管理'
    
    def test_dept_str(self):
        """测试部门字符串表示"""
        dept = SysDeptFactory(name='技术部')
        assert str(dept) == '技术部'
    
    def test_post_str(self):
        """测试岗位字符串表示"""
        post = SysPostFactory(name='开发工程师')
        assert str(post) == '开发工程师'
