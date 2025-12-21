from django.core.management.base import BaseCommand
from menu.models import SysMenu, SysRoleMenu
from role.models import SysRole

class Command(BaseCommand):
    help = 'Initialize Intelligence Menu'

    def handle(self, *args, **options):
        level1, created = SysMenu.objects.get_or_create(
            name="情报管理",
            defaults={
                "icon": "monitor",
                "order_num": 10,
                "parent_id": 0,
                "path": "/intelligence",
                "menu_type": "M",
                "perms": "intelligence:list"
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS('Created Level 1 Menu: 情报管理'))
        else:
            self.stdout.write('Level 1 Menu already exists')

        if level1.parent_id != 0:
            level1.parent_id = 0
            level1.save(update_fields=["parent_id"])

        level2, created = SysMenu.objects.get_or_create(
            name="热门APP追踪",
            defaults={
                "icon": "chart",
                "order_num": 1,
                "parent_id": level1.id,
                "path": "/intelligence/hot-app",
                "component": "intelligence/HotAppTracking",
                "menu_type": "C",
                "perms": "intelligence:hot-app:list"
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS('Created Level 2 Menu: 热门APP追踪'))
        else:
            self.stdout.write('Level 2 Menu already exists')

        if level2.parent_id != level1.id:
            level2.parent_id = level1.id
            level2.save(update_fields=["parent_id"])

        try:
            admin_role = SysRole.objects.get(id=1)
            
            SysRoleMenu.objects.get_or_create(role=admin_role, menu=level1)
            
            SysRoleMenu.objects.get_or_create(role=admin_role, menu=level2)
            
            self.stdout.write(self.style.SUCCESS('Assigned menus to Admin role'))
        except SysRole.DoesNotExist:
            self.stderr.write('Admin role (id=1) not found')
