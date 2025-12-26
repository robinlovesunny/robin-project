"""
菜单和角色模块单元测试

测试系统菜单和角色管理功能:
- 菜单CRUD
- 角色CRUD
- 菜单树结构
"""
import pytest
import json
from menu.models import SysMenu
from role.models import SysRole
from tests.factories import SysMenuFactory, SysRoleFactory


@pytest.mark.django_db
class TestMenuCRUD:
    """菜单CRUD测试"""
    
    def test_create_menu(self, client):
        """测试创建菜单"""
        response = client.post('/menu/save',
            data=json.dumps({
                'id': -1,
                'name': '用户管理',
                'path': '/system/user',
                'component': 'views/system/User.vue',
                'menu_type': 'C',
                'icon': 'user',
                'order_num': 1,
                'parent_id': 0
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        
        # 验证菜单已创建
        menu = SysMenu.objects.get(name='用户管理')
        assert menu.path == '/system/user'
    
    def test_update_menu(self, client, test_menu):
        """测试更新菜单"""
        response = client.post('/menu/save',
            data=json.dumps({
                'id': test_menu.id,
                'name': '用户管理V2',
                'order_num': 5
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        
        # 验证菜单信息已更新
        test_menu.refresh_from_db()
        assert test_menu.name == '用户管理V2'
    
    def test_delete_menu(self, client, test_menu):
        """测试删除菜单"""
        response = client.delete('/menu/delete',
            data=json.dumps({'idList': [test_menu.id]}),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        
        # 验证菜单已删除
        assert not SysMenu.objects.filter(id=test_menu.id).exists()


@pytest.mark.django_db
class TestRoleCRUD:
    """角色CRUD测试"""
    
    def test_create_role(self, client):
        """测试创建角色"""
        response = client.post('/role/save',
            data=json.dumps({
                'id': -1,
                'name': '管理员',
                'code': 'admin',
                'remark': '系统管理员'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        
        # 验证角色已创建
        role = SysRole.objects.get(code='admin')
        assert role.name == '管理员'
    
    def test_update_role(self, client, test_role):
        """测试更新角色"""
        response = client.post('/role/save',
            data=json.dumps({
                'id': test_role.id,
                'name': '超级管理员',
                'remark': '拥有所有权限'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        
        # 验证角色信息已更新
        test_role.refresh_from_db()
        assert test_role.name == '超级管理员'
    
    def test_delete_role(self, client, test_role):
        """测试删除角色"""
        response = client.delete('/role/delete',
            data=json.dumps({'idList': [test_role.id]}),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        
        # 验证角色已删除
        assert not SysRole.objects.filter(id=test_role.id).exists()


@pytest.mark.django_db
class TestMenuModel:
    """菜单模型测试"""
    
    def test_menu_ordering(self):
        """测试菜单排序"""
        menu1 = SysMenuFactory(order_num=2)
        menu2 = SysMenuFactory(order_num=1)
        
        menus = list(SysMenu.objects.all().order_by('order_num'))
        assert menus[0] == menu2
        assert menus[1] == menu1
    
    def test_menu_str_representation(self, test_menu):
        """测试菜单字符串表示"""
        assert str(test_menu) == test_menu.name
    
    def test_menu_tree_structure(self):
        """测试菜单树形结构"""
        parent_menu = SysMenuFactory(name='系统管理', parent_id=0)
        child_menu = SysMenuFactory(name='用户管理', parent_id=parent_menu.id)
        
        assert child_menu.parent_id == parent_menu.id


@pytest.mark.django_db
class TestRoleModel:
    """角色模型测试"""
    
    def test_role_code_unique(self):
        """测试角色编码唯一性"""
        SysRoleFactory(code='unique_role')
        
        with pytest.raises(Exception):
            SysRoleFactory(code='unique_role')
    
    def test_role_str_representation(self, test_role):
        """测试角色字符串表示"""
        assert str(test_role) == test_role.name
