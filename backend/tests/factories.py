"""
测试数据工厂

使用 factory_boy 生成测试数据,确保数据一致性和可维护性
"""
import factory
from factory.django import DjangoModelFactory
from faker import Faker

from user.models import SysUser, SysUserPost
from role.models import SysRole
from menu.models import SysMenu
from bsns.models import SysDept, SysPost

fake = Faker('zh_CN')


class SysDeptFactory(DjangoModelFactory):
    """部门数据工厂"""
    
    class Meta:
        model = SysDept
        django_get_or_create = ('name',)
    
    name = factory.Sequence(lambda n: f'部门{n}')
    parent = None
    order_num = factory.Sequence(lambda n: n)
    leader = factory.LazyAttribute(lambda obj: fake.name())
    phone = factory.LazyAttribute(lambda obj: fake.phone_number())
    email = factory.LazyAttribute(lambda obj: fake.email())
    status = '0'
    remark = factory.LazyAttribute(lambda obj: fake.sentence())


class SysPostFactory(DjangoModelFactory):
    """岗位数据工厂"""
    
    class Meta:
        model = SysPost
        django_get_or_create = ('code',)
    
    code = factory.Sequence(lambda n: f'post_{n:03d}')
    name = factory.Sequence(lambda n: f'岗位{n}')
    order_num = factory.Sequence(lambda n: n)
    status = '0'
    remark = factory.LazyAttribute(lambda obj: fake.sentence())


class SysUserFactory(DjangoModelFactory):
    """用户数据工厂"""
    
    class Meta:
        model = SysUser
        django_get_or_create = ('username',)
    
    username = factory.Sequence(lambda n: f'testuser{n}')
    password = '123456'
    email = factory.LazyAttribute(lambda obj: f'{obj.username}@example.com')
    phonenumber = factory.LazyAttribute(lambda obj: fake.phone_number())
    avatar = 'default.jpg'
    status = '0'
    create_time = factory.LazyFunction(lambda: fake.date_time_this_year())
    update_time = factory.LazyFunction(lambda: fake.date_time_this_year())
    remark = factory.LazyAttribute(lambda obj: fake.sentence())
    dept = factory.SubFactory(SysDeptFactory)


class SysRoleFactory(DjangoModelFactory):
    """角色数据工厂"""
    
    class Meta:
        model = SysRole
        django_get_or_create = ('code',)
    
    name = factory.Sequence(lambda n: f'角色{n}')
    code = factory.Sequence(lambda n: f'role_{n:03d}')
    create_time = factory.LazyFunction(lambda: fake.date_this_year())
    update_time = factory.LazyFunction(lambda: fake.date_this_year())
    remark = factory.LazyAttribute(lambda obj: fake.sentence())


class SysMenuFactory(DjangoModelFactory):
    """菜单数据工厂"""
    
    class Meta:
        model = SysMenu
        django_get_or_create = ('path',)
    
    name = factory.Sequence(lambda n: f'菜单{n}')
    icon = factory.Sequence(lambda n: f'icon-{n}')
    parent_id = 0
    order_num = factory.Sequence(lambda n: n)
    path = factory.Sequence(lambda n: f'/menu{n}')
    component = factory.Sequence(lambda n: f'views/Menu{n}.vue')
    menu_type = 'C'
    perms = factory.Sequence(lambda n: f'menu:view:{n}')
    create_time = factory.LazyFunction(lambda: fake.date_this_year())
    update_time = factory.LazyFunction(lambda: fake.date_this_year())
    remark = factory.LazyAttribute(lambda obj: fake.sentence())


class SysUserPostFactory(DjangoModelFactory):
    """用户-岗位关联数据工厂"""
    
    class Meta:
        model = SysUserPost
    
    user = factory.SubFactory(SysUserFactory)
    post = factory.SubFactory(SysPostFactory)
