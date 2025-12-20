from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = '清理测试数据'

    def handle(self, *args, **options):
        try:
            with connection.cursor() as cursor:
                # 按照外键依赖顺序删除数据
                cursor.execute('DELETE FROM sys_role_menu')
                self.stdout.write('清理角色菜单关联数据')
                
                cursor.execute('DELETE FROM sys_user_role')
                self.stdout.write('清理用户角色关联数据')
                
                cursor.execute('DELETE FROM sys_menu')
                self.stdout.write('清理菜单数据')
                
                cursor.execute('DELETE FROM sys_role')
                self.stdout.write('清理角色数据')
                
                cursor.execute('DELETE FROM sys_user')
                self.stdout.write('清理用户数据')
                    
            self.stdout.write(
                self.style.SUCCESS('测试数据清理完成！')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'清理数据时出错: {str(e)}')
            ) 