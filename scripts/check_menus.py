
import os
import sys
import django

# Setup Django environment
sys.path.append(os.path.join(os.path.dirname(__file__), '../backend'))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mysite.settings")
django.setup()


from menu.models import SysMenu
from role.models import SysRole

def list_menus():
    print("--- Menus ---")
    menus = SysMenu.objects.all().order_by('id')
    for m in menus:
        print(f"ID: {m.id}, Name: {m.name}, Parent: {m.parent_id}, Path: {m.path}")

def list_roles():
    print("\n--- Roles ---")
    roles = SysRole.objects.all()
    for r in roles:
         print(f"ID: {r.id}, Name: {r.name}, Code: {r.code}")

if __name__ == "__main__":
    list_menus()
    list_roles()
