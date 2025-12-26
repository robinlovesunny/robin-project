
import os
import sys
import django

# Setup Django environment
sys.path.append(os.path.join(os.path.dirname(__file__), '../backend'))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mysite.settings")
django.setup()

from menu.models import SysMenu

def update_icon():
    try:
        menu = SysMenu.objects.get(name="编码大模型榜单")
        menu.icon = "trophy"
        menu.save()
        print("Updated menu icon to 'trophy'.")
    except SysMenu.DoesNotExist:
        print("Menu not found!")

if __name__ == "__main__":
    update_icon()
