from django.core.management.base import BaseCommand
from bsns.models import SysDept, SysPost


class Command(BaseCommand):
    help = '初始化部门和岗位数据'

    def handle(self, *args, **options):
        self.stdout.write('开始初始化部门和岗位数据...')
        
        # 清空现有数据
        SysDept.objects.all().delete()
        SysPost.objects.all().delete()
        
        # ============ 创建部门 ============
        # 顶级部门
        product_dept = SysDept.objects.create(
            name='产品部',
            order_num=1,
            leader='张经理',
            phone='13800001001',
            status='0'
        )
        
        dev_dept = SysDept.objects.create(
            name='研发部',
            order_num=2,
            leader='李经理',
            phone='13800001002',
            status='0'
        )
        
        test_dept = SysDept.objects.create(
            name='测试部',
            order_num=3,
            leader='王经理',
            phone='13800001003',
            status='0'
        )
        
        ops_dept = SysDept.objects.create(
            name='运维部',
            order_num=4,
            leader='赵经理',
            phone='13800001004',
            status='0'
        )
        
        self.stdout.write(self.style.SUCCESS(f'成功创建 4 个部门'))
        
        # ============ 创建岗位 ============
        posts_data = [
            # 产品部岗位
            {'code': 'pm', 'name': '产品经理', 'order_num': 1},
            {'code': 'ra', 'name': '需求分析师', 'order_num': 2},
            # 研发部岗位
            {'code': 'fe', 'name': '前端开发', 'order_num': 3},
            {'code': 'be', 'name': '后端开发', 'order_num': 4},
            {'code': 'arch', 'name': '架构师', 'order_num': 5},
            # 测试部岗位
            {'code': 'qa', 'name': '测试工程师', 'order_num': 6},
            # 运维部岗位
            {'code': 'ops', 'name': '运维工程师', 'order_num': 7},
            {'code': 'dba', 'name': 'DBA', 'order_num': 8},
        ]
        
        for post_data in posts_data:
            SysPost.objects.create(**post_data, status='0')
        
        self.stdout.write(self.style.SUCCESS(f'成功创建 {len(posts_data)} 个岗位'))
        self.stdout.write(self.style.SUCCESS('初始化完成！'))
