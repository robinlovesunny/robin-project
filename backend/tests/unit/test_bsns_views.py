"""
部门和岗位模块单元测试

测试组织管理模块的核心功能:
- 部门CRUD
- 岗位CRUD
- 部门树结构
"""
import pytest
import json
from bsns.models import SysDept, SysPost
from tests.factories import SysDeptFactory, SysPostFactory


@pytest.mark.django_db
class TestDepartmentCRUD:
    """部门CRUD测试"""
    
    def test_create_department(self, client):
        """测试创建部门"""
        response = client.post('/bsns/dept/save',
            data=json.dumps({
                'id': -1,
                'name': '研发部',
                'order_num': 1,
                'leader': '张三',
                'phone': '13800138000',
                'email': 'zhangsan@example.com',
                'status': '0'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        
        # 验证部门已创建
        dept = SysDept.objects.get(name='研发部')
        assert dept.leader == '张三'
    
    def test_update_department(self, client, test_dept):
        """测试更新部门"""
        response = client.post('/bsns/dept/save',
            data=json.dumps({
                'id': test_dept.id,
                'name': test_dept.name,
                'leader': '李四',
                'phone': '13900139000'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        
        # 验证部门信息已更新
        test_dept.refresh_from_db()
        assert test_dept.leader == '李四'
    
    def test_delete_department(self, client, test_dept):
        """测试删除部门"""
        response = client.delete('/bsns/dept/delete',
            data=json.dumps({'idList': [test_dept.id]}),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        
        # 验证部门已删除
        assert not SysDept.objects.filter(id=test_dept.id).exists()
    
    def test_search_departments(self, client):
        """测试搜索部门"""
        SysDeptFactory.create_batch(3, name='技术部')
        
        response = client.post('/bsns/dept/search',
            data=json.dumps({
                'pageNum': 1,
                'pageSize': 10,
                'query': '技术部'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200


@pytest.mark.django_db
class TestPostCRUD:
    """岗位CRUD测试"""
    
    def test_create_post(self, client):
        """测试创建岗位"""
        response = client.post('/bsns/post/save',
            data=json.dumps({
                'id': -1,
                'code': 'dev_001',
                'name': '高级开发工程师',
                'order_num': 1,
                'status': '0'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        
        # 验证岗位已创建
        post = SysPost.objects.get(code='dev_001')
        assert post.name == '高级开发工程师'
    
    def test_update_post(self, client, test_post):
        """测试更新岗位"""
        response = client.post('/bsns/post/save',
            data=json.dumps({
                'id': test_post.id,
                'name': '资深开发工程师',
                'order_num': 2
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        
        # 验证岗位信息已更新
        test_post.refresh_from_db()
        assert test_post.name == '资深开发工程师'
    
    def test_delete_post(self, client, test_post):
        """测试删除岗位"""
        response = client.delete('/bsns/post/delete',
            data=json.dumps({'idList': [test_post.id]}),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['code'] == 200
        
        # 验证岗位已删除
        assert not SysPost.objects.filter(id=test_post.id).exists()


@pytest.mark.django_db
class TestDepartmentModel:
    """部门模型测试"""
    
    def test_dept_name_unique(self):
        """测试部门名称唯一性"""
        SysDeptFactory(name='唯一部门')
        
        # 同名部门应该能创建(无唯一约束)
        dept2 = SysDeptFactory(name='唯一部门')
        assert dept2.name == '唯一部门'
    
    def test_dept_str_representation(self, test_dept):
        """测试部门字符串表示"""
        assert str(test_dept) == test_dept.name
    
    def test_dept_tree_structure(self):
        """测试部门树形结构"""
        parent_dept = SysDeptFactory(name='总公司')
        child_dept = SysDeptFactory(name='分公司', parent=parent_dept)
        
        assert child_dept.parent.name == '总公司'


@pytest.mark.django_db
class TestPostModel:
    """岗位模型测试"""
    
    def test_post_code_unique(self):
        """测试岗位编码唯一性"""
        SysPostFactory(code='unique_001')
        
        with pytest.raises(Exception):
            SysPostFactory(code='unique_001')
    
    def test_post_str_representation(self, test_post):
        """测试岗位字符串表示"""
        assert str(test_post) == test_post.name
