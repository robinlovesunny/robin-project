"""
初始化 LLM 聊天机器人菜单
"""
from django.core.management.base import BaseCommand
from menu.models import SysMenu, SysRoleMenu
from role.models import SysRole


class Command(BaseCommand):
    help = '初始化 LLM 聊天机器人菜单'

    def handle(self, *args, **options):
        # 创建一级菜单：AI助手
        level1, created = SysMenu.objects.get_or_create(
            name="AI助手",
            defaults={
                "icon": "message",
                "order_num": 4,
                "parent_id": 0,
                "path": "/llm",
                "component": "",
                "menu_type": "M",
                "perms": ""
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS('创建一级菜单: AI助手'))
        else:
            self.stdout.write('一级菜单已存在: AI助手')

        # 确保 parent_id 正确
        if level1.parent_id != 0:
            level1.parent_id = 0
            level1.save(update_fields=["parent_id"])

        # 创建二级菜单：智能对话
        level2, created = SysMenu.objects.get_or_create(
            name="智能对话",
            defaults={
                "icon": "chat-dot-round",
                "order_num": 1,
                "parent_id": level1.id,
                "path": "/llm/chat",
                "component": "llm/ChatBot",
                "menu_type": "C",
                "perms": "llm:chat:view"
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS('创建二级菜单: 智能对话'))
        else:
            self.stdout.write('二级菜单已存在: 智能对话')

        # 确保 parent_id 正确
        if level2.parent_id != level1.id:
            level2.parent_id = level1.id
            level2.save(update_fields=["parent_id"])

        # 为管理员角色分配菜单权限
        try:
            admin_role = SysRole.objects.get(id=1)
            
            SysRoleMenu.objects.get_or_create(role=admin_role, menu=level1)
            SysRoleMenu.objects.get_or_create(role=admin_role, menu=level2)
            
            self.stdout.write(self.style.SUCCESS('已为管理员分配 LLM 菜单权限'))
        except SysRole.DoesNotExist:
            self.stderr.write('管理员角色(id=1)不存在')

        self.stdout.write(self.style.SUCCESS('LLM 菜单初始化完成！'))
