from django.core.management.base import BaseCommand
from django.db import connection
import os


class Command(BaseCommand):
    help = '导入测试数据到数据库'

    def handle(self, *args, **options):
        # SQL插入语句
        sql_statements = [
            # 先插入用户数据
            """INSERT INTO `sys_user` (
                `id`, 
                `username`, 
                `password`, 
                `avatar`, 
                `email`, 
                `phonenumber`, 
                `login_date`, 
                `status`, 
                `create_time`, 
                `update_time`, 
                `remark`
            ) VALUES 
            (1, 'admin', 'admin123', NULL, 'admin@example.com', '13800138000', '2024-07-04', '0', '2024-07-04', '2024-07-04', '超级管理员'),
            (2, 'user1', 'user123', NULL, 'user1@example.com', '13800138001', '2024-07-04', '0', '2024-07-04', '2024-07-04', '普通用户1'),
            (3, 'user2', 'user123', NULL, 'user2@example.com', '13800138002', '2024-07-04', '0', '2024-07-04', '2024-07-04', '普通用户2'),
            (4, 'user3', 'user123', NULL, 'user3@example.com', '13800138003', '2024-07-04', '0', '2024-07-04', '2024-07-04', '普通用户3'),
            (5, 'user4', 'user123', NULL, 'user4@example.com', '13800138004', '2024-07-04', '0', '2024-07-04', '2024-07-04', '普通用户4'),
            (20, 'testuser', 'test123', NULL, 'test@example.com', '13800138020', '2024-07-04', '0', '2024-07-04', '2024-07-04', '测试用户')""",
            
            # 系统菜单表数据插入
            """INSERT INTO `sys_menu` (
                `id`, 
                `name`, 
                `icon`, 
                `parent_id`, 
                `order_num`, 
                `path`, 
                `component`, 
                `menu_type`, 
                `perms`, 
                `create_time`, 
                `update_time`, 
                `remark`
            ) VALUES 
            (1, '系统管理', 'system', 0, 1, '/sys', '', 'M', '', '2024-07-04', '2024-07-04', '系统管理目录'),
            (2, '业务管理', 'monitor', 0, 2, '/bsns', '', 'M', '', '2024-07-04', '2024-07-04', '业务管理目录'),
            (3, '用户管理', 'user', 1, 1, '/sys/user', 'sys/user/index', 'C', 'system:user:list', '2024-07-04', '2024-07-04', '用户管理菜单'),
            (4, '角色管理', 'peoples', 1, 2, '/sys/role', 'sys/role/index', 'C', 'system:role:list', '2024-07-04', '2024-07-04', '角色管理菜单'),
            (5, '菜单管理', 'tree-table', 1, 3, '/sys/menu', 'sys/menu/index', 'C', 'system:menu:list', '2024-07-04', '2024-07-04', '菜单管理菜单'),
            (6, '部门管理', 'tree', 2, 1, '/bsns/department', 'bsns/Department', 'C', '', '2024-07-04', '2024-07-04', '部门管理菜单'),
            (7, '岗位管理', 'post', 2, 2, '/bsns/post', 'bsns/Post', 'C', '', '2024-07-04', '2024-07-04', '岗位管理菜单')""",
            
            # 系统角色表数据插入
            """INSERT INTO `sys_role` (
                `id`, 
                `name`, 
                `code`, 
                `create_time`, 
                `update_time`, 
                `remark`
            ) VALUES 
            (1, '超级管理员', 'admin', '2024-07-04', '2024-07-04', '拥有系统最高权限'),
            (2, '普通角色', 'common', '2024-07-04', '2024-07-04', '普通角色'),
            (3, '测试角色', 'test', '2024-07-04', '2024-07-04', '测试角色'),
            (4, '是', NULL, '2024-07-04', '2024-07-04', NULL),
            (5, '3', NULL, '2024-07-04', '2024-07-04', NULL),
            (6, '4', NULL, '2024-07-04', '2024-07-04', NULL),
            (8, '新角色', 'new', '2024-07-04', '2024-07-04', '新增角色'),
            (15, '临时角色', 'temp', '2024-07-04', '2024-07-04', '临时角色'),
            (17, '特殊角色', 'special', '2024-07-04', '2024-07-04', '特殊角色'),
            (19, '测2', 'cc2', '2024-07-04', '2024-07-04', 'eewew2'),
            (20, 'ccc测试', 'test2', '2024-07-04', '2024-07-04', 'xxx'),
            (21, '今天测试角色', 'todytest', '2024-07-04', '2024-07-04', 'ccc'),
            (22, '12', '123', '2024-07-04', '2024-08-29', '12')""",
            
            # 角色菜单关联表数据插入
            """INSERT INTO `sys_role_menu` (
                `id`, 
                `menu_id`, 
                `role_id`
            ) VALUES 
            (102, 2, 2),
            (103, 6, 2),
            (104, 7, 2),
            (106, 1, 1),
            (107, 3, 1),
            (108, 4, 1),
            (109, 5, 1),
            (110, 2, 1),
            (111, 6, 1),
            (112, 7, 1),
            (114, 1, 6),
            (115, 5, 6),
            (116, 2, 6),
            (117, 6, 6),
            (118, 7, 6)""",
            
            # 用户角色关联表数据插入
            """INSERT INTO `sys_user_role` (
                `id`, 
                `user_id`, 
                `role_id`
            ) VALUES 
            (1, 1, 1),
            (2, 2, 1),
            (13, 5, 6),
            (17, 2, 6),
            (18, 3, 6),
            (19, 20, 6),
            (20, 2, 8),
            (21, 20, 8),
            (22, 5, 8),
            (24, 2, 3),
            (25, 3, 3),
            (26, 4, 3)"""
        ]

        try:
            with connection.cursor() as cursor:
                for sql in sql_statements:
                    self.stdout.write(f'执行SQL: {sql[:50]}...')
                    cursor.execute(sql)
                    
            self.stdout.write(
                self.style.SUCCESS('测试数据导入成功！')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'导入数据时出错: {str(e)}')
            ) 