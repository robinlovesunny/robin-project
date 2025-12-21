from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator
from datetime import datetime
import json

from .models import SysDept, SysPost, SysDeptSerializer, SysPostSerializer


# ==================== 部门管理接口 ====================

@require_http_methods(["GET"])
def dept_list(request):
    """获取部门列表（树形结构）"""
    try:
        # 只获取顶级部门，子部门通过序列化器递归获取
        depts = SysDept.objects.filter(parent__isnull=True)
        serializer = SysDeptSerializer(depts, many=True)
        return JsonResponse({
            'code': 200, 
            'msg': '获取成功',
            'deptList': serializer.data
        })
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})


@require_http_methods(["GET"])
def dept_all(request):
    """获取所有部门（扁平结构，用于下拉选择）"""
    try:
        depts = SysDept.objects.all()
        dept_list = []
        for dept in depts:
            dept_list.append({
                'id': dept.id,
                'name': dept.name,
                'parent_id': dept.parent_id
            })
        return JsonResponse({
            'code': 200,
            'msg': '获取成功',
            'deptList': dept_list
        })
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})


@require_http_methods(["POST"])
def dept_search(request):
    """搜索部门"""
    try:
        data = json.loads(request.body)
        query = data.get('query', '')
        page_num = data.get('pageNum', 1)
        page_size = data.get('pageSize', 10)
        
        depts = SysDept.objects.all()
        if query:
            depts = depts.filter(name__icontains=query)
        
        paginator = Paginator(depts, page_size)
        page_obj = paginator.get_page(page_num)
        
        serializer = SysDeptSerializer(page_obj.object_list, many=True)
        return JsonResponse({
            'code': 200,
            'msg': '获取成功',
            'deptList': serializer.data,
            'total': paginator.count
        })
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})


@require_http_methods(["GET"])
def dept_detail(request):
    """获取部门详情"""
    try:
        dept_id = request.GET.get('id')
        dept = SysDept.objects.get(id=dept_id)
        serializer = SysDeptSerializer(dept)
        return JsonResponse({
            'code': 200,
            'msg': '获取成功',
            'dept': serializer.data
        })
    except SysDept.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '部门不存在'})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})


@require_http_methods(["POST", "PUT", "DELETE"])
def dept_action(request):
    """部门增删改"""
    try:
        if request.method == 'DELETE':
            # 删除
            ids = json.loads(request.body)
            # 检查是否有子部门
            for dept_id in ids:
                if SysDept.objects.filter(parent_id=dept_id).exists():
                    return JsonResponse({'code': 400, 'msg': '存在子部门，无法删除'})
            SysDept.objects.filter(id__in=ids).delete()
            return JsonResponse({'code': 200, 'msg': '删除成功'})
        
        data = json.loads(request.body)
        
        if request.method == 'POST':
            # 新增
            dept = SysDept(
                name=data.get('name'),
                parent_id=data.get('parent_id') or None,
                order_num=data.get('order_num', 0),
                leader=data.get('leader'),
                phone=data.get('phone'),
                email=data.get('email'),
                status=data.get('status', '0'),
                remark=data.get('remark')
            )
            dept.save()
            return JsonResponse({'code': 200, 'msg': '添加成功'})
        
        elif request.method == 'PUT':
            # 修改
            dept_id = data.get('id')
            dept = SysDept.objects.get(id=dept_id)
            dept.name = data.get('name', dept.name)
            dept.parent_id = data.get('parent_id') or None
            dept.order_num = data.get('order_num', dept.order_num)
            dept.leader = data.get('leader', dept.leader)
            dept.phone = data.get('phone', dept.phone)
            dept.email = data.get('email', dept.email)
            dept.status = data.get('status', dept.status)
            dept.remark = data.get('remark', dept.remark)
            dept.save()
            return JsonResponse({'code': 200, 'msg': '修改成功'})
            
    except SysDept.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '部门不存在'})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})


@require_http_methods(["POST"])
def dept_status(request):
    """修改部门状态"""
    try:
        data = json.loads(request.body)
        dept_id = data.get('id')
        status = data.get('status')
        
        dept = SysDept.objects.get(id=dept_id)
        dept.status = str(status)
        dept.save()
        
        return JsonResponse({'code': 200, 'msg': '状态修改成功'})
    except SysDept.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '部门不存在'})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})


# ==================== 岗位管理接口 ====================

@require_http_methods(["POST"])
def post_search(request):
    """搜索岗位"""
    try:
        data = json.loads(request.body)
        query = data.get('query', '')
        page_num = data.get('pageNum', 1)
        page_size = data.get('pageSize', 10)
        
        posts = SysPost.objects.all()
        if query:
            posts = posts.filter(name__icontains=query)
        
        paginator = Paginator(posts, page_size)
        page_obj = paginator.get_page(page_num)
        
        serializer = SysPostSerializer(page_obj.object_list, many=True)
        return JsonResponse({
            'code': 200,
            'msg': '获取成功',
            'postList': serializer.data,
            'total': paginator.count
        })
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})


@require_http_methods(["GET"])
def post_all(request):
    """获取所有岗位（用于下拉选择）"""
    try:
        posts = SysPost.objects.filter(status='0')
        post_list = []
        for post in posts:
            post_list.append({
                'id': post.id,
                'code': post.code,
                'name': post.name
            })
        return JsonResponse({
            'code': 200,
            'msg': '获取成功',
            'postList': post_list
        })
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})


@require_http_methods(["GET"])
def post_detail(request):
    """获取岗位详情"""
    try:
        post_id = request.GET.get('id')
        post = SysPost.objects.get(id=post_id)
        serializer = SysPostSerializer(post)
        return JsonResponse({
            'code': 200,
            'msg': '获取成功',
            'post': serializer.data
        })
    except SysPost.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '岗位不存在'})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})


@require_http_methods(["POST", "PUT", "DELETE"])
def post_action(request):
    """岗位增删改"""
    try:
        if request.method == 'DELETE':
            # 删除
            ids = json.loads(request.body)
            SysPost.objects.filter(id__in=ids).delete()
            return JsonResponse({'code': 200, 'msg': '删除成功'})
        
        data = json.loads(request.body)
        
        if request.method == 'POST':
            # 检查编码是否重复
            if SysPost.objects.filter(code=data.get('code')).exists():
                return JsonResponse({'code': 400, 'msg': '岗位编码已存在'})
            
            # 新增
            post = SysPost(
                code=data.get('code'),
                name=data.get('name'),
                order_num=data.get('order_num', 0),
                status=data.get('status', '0'),
                remark=data.get('remark')
            )
            post.save()
            return JsonResponse({'code': 200, 'msg': '添加成功'})
        
        elif request.method == 'PUT':
            # 修改
            post_id = data.get('id')
            post = SysPost.objects.get(id=post_id)
            
            # 检查编码是否重复（排除自己）
            new_code = data.get('code', post.code)
            if SysPost.objects.filter(code=new_code).exclude(id=post_id).exists():
                return JsonResponse({'code': 400, 'msg': '岗位编码已存在'})
            
            post.code = new_code
            post.name = data.get('name', post.name)
            post.order_num = data.get('order_num', post.order_num)
            post.status = data.get('status', post.status)
            post.remark = data.get('remark', post.remark)
            post.save()
            return JsonResponse({'code': 200, 'msg': '修改成功'})
            
    except SysPost.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '岗位不存在'})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})


@require_http_methods(["POST"])
def post_status(request):
    """修改岗位状态"""
    try:
        data = json.loads(request.body)
        post_id = data.get('id')
        status = data.get('status')
        
        post = SysPost.objects.get(id=post_id)
        post.status = str(status)
        post.save()
        
        return JsonResponse({'code': 200, 'msg': '状态修改成功'})
    except SysPost.DoesNotExist:
        return JsonResponse({'code': 404, 'msg': '岗位不存在'})
    except Exception as e:
        return JsonResponse({'code': 500, 'msg': str(e)})
