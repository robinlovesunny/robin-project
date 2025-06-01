from django.shortcuts import render
from django.http import JsonResponse
from django.views import View
from django.core.paginator import Paginator
import json
from datetime import datetime

from .models import SysRole, SysRoleSerializer


# 角色模块首页视图
def index(request):
    """
    角色模块首页视图函数
    返回角色模块的基本信息
    """
    return JsonResponse({
        'code': 200,
        'message': '角色模块首页',
        'module': 'role'
    })


class RoleSearchView(View):
    """
    角色搜索视图类
    处理角色的分页查询和搜索功能
    """
    
    def post(self, request):
        """
        处理角色搜索请求
        支持分页和关键词搜索
        """
        try:
            # 解析请求参数
            data = json.loads(request.body)
            query = data.get('query', '')
            page_num = data.get('pageNum', 1)
            page_size = data.get('pageSize', 10)
            
            # 构建查询条件
            if query:
                # 如果有搜索关键词，按角色名称搜索
                roles = SysRole.objects.filter(name__icontains=query).order_by('-id')
            else:
                # 获取所有角色，按ID倒序
                roles = SysRole.objects.all().order_by('-id')
            
            # 分页处理
            paginator = Paginator(roles, page_size)
            page = paginator.get_page(page_num)
            
            # 序列化数据
            role_list = []
            for role in page:
                serializer = SysRoleSerializer(role)
                role_list.append(serializer.data)
            
            return JsonResponse({
                'code': 200,
                'roleList': role_list,
                'total': paginator.count,
                'message': '查询成功'
            })
            
        except Exception as e:
            return JsonResponse({
                'code': 500,
                'message': f'查询失败: {str(e)}'
            })


class RoleActionView(View):
    """
    角色操作视图类
    处理角色的增删改操作
    """
    
    def post(self, request):
        """
        添加新角色
        """
        try:
            data = json.loads(request.body)
            
            # 创建新角色
            role = SysRole.objects.create(
                name=data.get('name'),
                code=data.get('code'),
                remark=data.get('remark', ''),
                create_time=datetime.now().date(),
                update_time=datetime.now().date()
            )
            
            return JsonResponse({
                'code': 200,
                'message': '角色添加成功',
                'id': role.id
            })
            
        except Exception as e:
            return JsonResponse({
                'code': 500,
                'message': f'添加失败: {str(e)}'
            })
    
    def put(self, request):
        """
        更新角色信息
        """
        try:
            data = json.loads(request.body)
            role_id = data.get('id')
            
            # 查找角色
            role = SysRole.objects.get(id=role_id)
            
            # 更新角色信息
            role.name = data.get('name', role.name)
            role.code = data.get('code', role.code)
            role.remark = data.get('remark', role.remark)
            role.update_time = datetime.now().date()
            role.save()
            
            return JsonResponse({
                'code': 200,
                'message': '角色更新成功'
            })
            
        except SysRole.DoesNotExist:
            return JsonResponse({
                'code': 404,
                'message': '角色不存在'
            })
        except Exception as e:
            return JsonResponse({
                'code': 500,
                'message': f'更新失败: {str(e)}'
            })
    
    def delete(self, request):
        """
        删除角色（批量删除）
        """
        try:
            # 解析请求体中的ID列表
            ids = json.loads(request.body)
            
            if not isinstance(ids, list):
                return JsonResponse({
                    'code': 400,
                    'message': '请求参数格式错误'
                })
            
            # 批量删除角色
            deleted_count = SysRole.objects.filter(id__in=ids).delete()[0]
            
            return JsonResponse({
                'code': 200,
                'message': f'成功删除 {deleted_count} 个角色'
            })
            
        except Exception as e:
            return JsonResponse({
                'code': 500,
                'message': f'删除失败: {str(e)}'
            })


class RoleDetailView(View):
    """
    角色详情视图类
    获取单个角色的详细信息
    """
    
    def get(self, request, role_id):
        """
        获取角色详情
        """
        try:
            role = SysRole.objects.get(id=role_id)
            serializer = SysRoleSerializer(role)
            
            return JsonResponse({
                'code': 200,
                'role': serializer.data,
                'message': '获取成功'
            })
            
        except SysRole.DoesNotExist:
            return JsonResponse({
                'code': 404,
                'message': '角色不存在'
            })
        except Exception as e:
            return JsonResponse({
                'code': 500,
                'message': f'获取失败: {str(e)}'
            })


class RoleMenuView(View):
    """
    角色菜单权限视图类
    处理角色菜单权限的查询功能
    """
    
    def get(self, request):
        """
        获取角色已分配的菜单权限
        """
        try:
            role_id = request.GET.get('id')
            if not role_id:
                return JsonResponse({
                    'code': 400,
                    'message': '缺少角色ID参数'
                })
            
            # 检查角色是否存在
            try:
                role = SysRole.objects.get(id=role_id)
            except SysRole.DoesNotExist:
                return JsonResponse({
                    'code': 404,
                    'message': '角色不存在'
                })
            
            # 这里需要根据实际的角色菜单关联表来查询
            # 暂时返回空列表，您可以根据实际的数据库表结构来实现
            menu_id_list = []
            
            # TODO: 实现角色菜单权限查询逻辑
            # 例如：SysRoleMenu.objects.filter(role_id=role_id).values_list('menu_id', flat=True)
            
            return JsonResponse({
                'code': 200,
                'menuIdList': list(menu_id_list),
                'message': '获取成功'
            })
            
        except Exception as e:
            return JsonResponse({
                'code': 500,
                'message': f'获取失败: {str(e)}'
            })


class RoleGrantView(View):
    """
    角色权限分配视图类
    处理角色菜单权限的分配功能
    """
    
    def post(self, request):
        """
        分配角色菜单权限
        """
        try:
            data = json.loads(request.body)
            role_id = data.get('id')
            menu_ids = data.get('menuIds', [])
            
            if not role_id:
                return JsonResponse({
                    'code': 400,
                    'message': '缺少角色ID参数'
                })
            
            # 检查角色是否存在
            try:
                role = SysRole.objects.get(id=role_id)
            except SysRole.DoesNotExist:
                return JsonResponse({
                    'code': 404,
                    'message': '角色不存在'
                })
            
            # TODO: 实现角色菜单权限分配逻辑
            # 1. 删除角色原有的菜单权限
            # SysRoleMenu.objects.filter(role_id=role_id).delete()
            # 
            # 2. 添加新的菜单权限
            # for menu_id in menu_ids:
            #     SysRoleMenu.objects.create(role_id=role_id, menu_id=menu_id)
            
            return JsonResponse({
                'code': 200,
                'message': '权限分配成功'
            })
            
        except Exception as e:
            return JsonResponse({
                'code': 500,
                'message': f'权限分配失败: {str(e)}'
            })