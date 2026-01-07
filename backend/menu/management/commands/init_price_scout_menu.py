"""
初始化报价侠模块菜单的管理命令
"""
from django.core.management.base import BaseCommand
from menu.models import SysMenu


class Command(BaseCommand):
    help = '初始化报价侠模块的菜单'

    def handle(self, *args, **options):
        # 检查报价侠一级菜单是否已存在
        price_scout_menu = SysMenu.objects.filter(name='报价侠').first()
        
        if price_scout_menu:
            self.stdout.write(self.style.WARNING('报价侠菜单已存在，跳过初始化'))
            return
        
        # 创建报价侠一级菜单
        price_scout_parent = SysMenu.objects.create(
            name='报价侠',
            path='/price-scout',
            component='Layout',
            menu_type='M',
            perms='',
            icon='shopping-cart',
            order_num=70,
            remark='报价侠模块 - AI智能询价系统'
        )
        self.stdout.write(self.style.SUCCESS(f'创建报价侠一级菜单: {price_scout_parent.name}'))
        
        # 创建二级菜单
        menus_to_create = [
            {
                'name': '询价管理',
                'path': 'quotation',
                'component': 'price_scout/quotation',
                'menu_type': 'C',
                'perms': 'price_scout:quotation:list',
                'icon': 'document',
                'order_num': 1,
                'parent_id': price_scout_parent.id,
                'remark': '管理询价记录和报价单'
            },
            {
                'name': '历史记录',
                'path': 'history',
                'component': 'price_scout/history',
                'menu_type': 'C',
                'perms': 'price_scout:history:list',
                'icon': 'time',
                'order_num': 2,
                'parent_id': price_scout_parent.id,
                'remark': '查看历史询价记录'
            }
        ]
        
        for menu_data in menus_to_create:
            menu = SysMenu.objects.create(**menu_data)
            self.stdout.write(self.style.SUCCESS(f'  └─ 创建子菜单: {menu.name}'))
        
        self.stdout.write(self.style.SUCCESS('\n报价侠菜单初始化完成！'))
        self.stdout.write('请为需要的角色分配菜单权限')
