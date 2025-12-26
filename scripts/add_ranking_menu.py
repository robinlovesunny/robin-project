
import os
import sys
import django
from datetime import datetime

# Setup Django environment
sys.path.append(os.path.join(os.path.dirname(__file__), '../backend'))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mysite.settings")
django.setup()

from menu.models import SysMenu, SysRoleMenu
from role.models import SysRole

def add_menu():
    # Check if exists
    if SysMenu.objects.filter(name="编码大模型榜单").exists():
        print("Menu '编码大模型榜单' already exists.")
        menu = SysMenu.objects.get(name="编码大模型榜单")
    else:
        print("Creating menu '编码大模型榜单'...")
        menu = SysMenu.objects.create(
            name="编码大模型榜单",
            parent_id=8, # 情报管理
            path="/intelligence/ranking-list",
            component="intelligence/RankingList",
            menu_type="C",
            icon="List", # Using a generic icon name, frontend needs to support it or use 'list'
            order_num=2,
            create_time=datetime.now(),
            update_time=datetime.now()
        )
        print(f"Created menu with ID: {menu.id}")

    # Assign to admin role (ID 1)
    admin_role = SysRole.objects.get(id=1)
    if not SysRoleMenu.objects.filter(role=admin_role, menu=menu).exists():
        SysRoleMenu.objects.create(role=admin_role, menu=menu)
        print("Assigned menu to Admin role.")
    else:
        print("Menu already assigned to Admin role.")

if __name__ == "__main__":
    add_menu()
