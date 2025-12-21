import json
from datetime import date

from django.http import JsonResponse
from django.shortcuts import render
from django.views import View
from django.db.models import Q

from menu.models import SysMenu, SysMenuSerializer, SysMenuSerializer2


# 菜单模块首页视图
def index(request):
    """
    菜单模块首页视图函数
    返回菜单模块的基本信息
    """
    return JsonResponse({
        'code': 200,
        'message': '菜单模块首页',
        'module': 'menu'
    })


# 构造菜单树的工具函数
def buildTreeMenu(sysMenuList):
    resultMenuList = list()
    for menu in sysMenuList:
        # 寻找子节点
        for e in sysMenuList:
            if e.parent_id == menu.id:
                if not hasattr(menu, "children"):
                    menu.children = list()
                menu.children.append(e)
        # 判断父节点，添加到集合
        if menu.parent_id == 0:
            resultMenuList.append(menu)
    return resultMenuList


# 菜单树列表视图
class TreeListView(View):

    def get(self, request):
        # 获取搜索关键字
        query = request.GET.get('query', '')
        
        if query:
            # 有搜索条件时，返回平铺列表
            menuQuerySet = SysMenu.objects.filter(
                Q(name__icontains=query)
            ).order_by("order_num")
            serializerMenuList = [SysMenuSerializer2(m).data for m in menuQuerySet]
            return JsonResponse({'code': 200, 'treeList': serializerMenuList})
        else:
            # 无搜索条件时，返回树形结构
            menuQuerySet = SysMenu.objects.order_by("order_num")
            sysMenuList = buildTreeMenu(menuQuerySet)
            serializerMenuList = [SysMenuSerializer(m).data for m in sysMenuList]
            return JsonResponse({'code': 200, 'treeList': serializerMenuList})


# 获取所有菜单（用于父菜单下拉选择）
class MenuListView(View):
    def get(self, request):
        menuQuerySet = SysMenu.objects.filter(
            Q(menu_type='M') | Q(menu_type='C')
        ).order_by("order_num")
        menuList = [SysMenuSerializer2(m).data for m in menuQuerySet]
        return JsonResponse({'code': 200, 'menuList': menuList})


# 菜单增删改查视图
class MenuActionView(View):
    
    # 获取单个菜单详情
    def get(self, request):
        menu_id = request.GET.get('id')
        if not menu_id:
            return JsonResponse({'code': 400, 'msg': '缺少菜单ID'})
        try:
            menu = SysMenu.objects.get(id=menu_id)
            return JsonResponse({'code': 200, 'menu': SysMenuSerializer2(menu).data})
        except SysMenu.DoesNotExist:
            return JsonResponse({'code': 404, 'msg': '菜单不存在'})
    
    # 新增菜单
    def post(self, request):
        data = json.loads(request.body)
        try:
            menu = SysMenu(
                name=data.get('name'),
                icon=data.get('icon'),
                parent_id=data.get('parent_id', 0),
                order_num=data.get('order_num', 0),
                path=data.get('path'),
                component=data.get('component'),
                menu_type=data.get('menu_type', 'C'),
                perms=data.get('perms'),
                remark=data.get('remark'),
                create_time=date.today(),
                update_time=date.today()
            )
            menu.save()
            return JsonResponse({'code': 200, 'msg': '添加成功'})
        except Exception as e:
            return JsonResponse({'code': 500, 'msg': str(e)})
    
    # 修改菜单
    def put(self, request):
        data = json.loads(request.body)
        menu_id = data.get('id')
        if not menu_id:
            return JsonResponse({'code': 400, 'msg': '缺少菜单ID'})
        try:
            menu = SysMenu.objects.get(id=menu_id)
            menu.name = data.get('name', menu.name)
            menu.icon = data.get('icon', menu.icon)
            menu.parent_id = data.get('parent_id', menu.parent_id)
            menu.order_num = data.get('order_num', menu.order_num)
            menu.path = data.get('path', menu.path)
            menu.component = data.get('component', menu.component)
            menu.menu_type = data.get('menu_type', menu.menu_type)
            menu.perms = data.get('perms', menu.perms)
            menu.remark = data.get('remark', menu.remark)
            menu.update_time = date.today()
            menu.save()
            return JsonResponse({'code': 200, 'msg': '修改成功'})
        except SysMenu.DoesNotExist:
            return JsonResponse({'code': 404, 'msg': '菜单不存在'})
        except Exception as e:
            return JsonResponse({'code': 500, 'msg': str(e)})
    
    # 删除菜单
    def delete(self, request):
        data = json.loads(request.body)
        ids = data if isinstance(data, list) else [data]
        
        # 检查是否有子菜单
        for menu_id in ids:
            if SysMenu.objects.filter(parent_id=menu_id).exists():
                return JsonResponse({'code': 400, 'msg': '存在子菜单，无法删除'})
        
        try:
            SysMenu.objects.filter(id__in=ids).delete()
            return JsonResponse({'code': 200, 'msg': '删除成功'})
        except Exception as e:
            return JsonResponse({'code': 500, 'msg': str(e)})
