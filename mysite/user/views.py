import json  # 添加json导入
import os  # 添加os导入
from datetime import datetime  # 添加datetime导入
from django.http import JsonResponse
from django.shortcuts import render
from django.views import View
from django.core.paginator import Paginator  # 导入分页器
from rest_framework_jwt.settings import api_settings

from menu.models import SysMenu, SysMenuSerializer
from role.models import SysRole
from user.models import SysUser, SysUserSerializer
from django.conf import settings


class LoginView(View):

    def buildTreeMenu(self, sysMenuList):
        resultMenuList: list[SysMenu] = list()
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

    def post(self, request):
        # 修复：从URL查询参数获取用户名和密码（前端使用qs.stringify发送到URL参数中）
        username = request.GET.get("username")
        password = request.GET.get("password")
        print(f"登录尝试 - 用户名: {username}, 密码: {password}")  # 添加调试日志
        
        try:
            user = SysUser.objects.get(username=username, password=password)
            print(f"找到用户: {user.username}")  # 添加调试日志
            
            jwt_payload_handler = api_settings.JWT_PAYLOAD_HANDLER
            jwt_encode_handler = api_settings.JWT_ENCODE_HANDLER
            # 将用户对象传递进去，获取到该对象的属性值
            payload = jwt_payload_handler(user)
            # 将属性值编码成jwt格式的字符串
            token = jwt_encode_handler(payload)

            roleList = SysRole.objects.raw(
                "SELECT id ,NAME FROM sys_role WHERE id IN (SELECT role_id FROM sys_user_role WHERE user_id=" + str(
                    user.id) + ")")
            print(roleList)
            menuSet: set[SysMenu] = set()
            for row in roleList:
                print(row.id, row.name)
                menuList = SysMenu.objects.raw(
                    "SELECT * FROM sys_menu WHERE id IN (SELECT menu_id FROM sys_role_menu WHERE role_id=" + str(
                        row.id) + ")")
                for row2 in menuList:
                    print(row2.id, row2.name)
                    menuSet.add(row2)
            print(menuSet)
            menuList: list[SysMenu] = list(menuSet)  # set转list
            sorted_menuList = sorted(menuList)  # 根据order_num排序
            print(sorted_menuList)
            # 构造菜单树
            sysMenuList: list[SysMenu] = self.buildTreeMenu(sorted_menuList)
            print(sysMenuList)
            serializerMenuList = list()
            for sysMenu in sysMenuList:
                serializerMenuList.append(SysMenuSerializer(sysMenu).data)

        except Exception as e:
            print(f"登录失败，错误信息: {e}")  # 增强错误日志
            return JsonResponse({'code': 500, 'info': '用户名或者密码错误！'})
        return JsonResponse({'code': 200, 'token': token, 'user': SysUserSerializer(user).data, 'info': '登录成功',
                             'menuList': serializerMenuList})


# Create your views here.
class TestView(View):

    def get(self, request):
        token = request.META.get('HTTP_AUTHORIZATION')
        if token != None and token != '':
            userList_obj = SysUser.objects.all()
            print(userList_obj, type(userList_obj))
            userList_dict = userList_obj.values()  # 转存字典
            print(userList_dict, type(userList_dict))
            userList = list(userList_dict)  # 把外层的容器转存List
            print(userList, type(userList))
            return JsonResponse({'code': 200, 'info': '测试！', 'data': userList})
        else:
            return JsonResponse({'code': 401, 'info': '没有访问权限！'})


class JwtTestView(View):

    def get(self, request):
        user = SysUser.objects.get(username='python222', password='123456')
        jwt_payload_handler = api_settings.JWT_PAYLOAD_HANDLER
        jwt_encode_handler = api_settings.JWT_ENCODE_HANDLER
        # 将用户对象传递进去，获取到该对象的属性值
        payload = jwt_payload_handler(user)
        # 将属性值编码成jwt格式的字符串
        token = jwt_encode_handler(payload)
        return JsonResponse({'code': 200, 'token': token})

class SaveView(View):
    """
    用户信息保存视图
    处理用户基本资料的添加和修改
    """

    def post(self, request):
        try:
            # 解析请求数据
            data = json.loads(request.body.decode("utf-8"))
            print("接收到的用户数据:", data)
            
            if data.get('id') == -1:  # 添加新用户
                # 创建新用户的逻辑（如果需要的话）
                new_user = SysUser(
                    username=data.get('username'),
                    password=data.get('password'),
                    email=data.get('email'),
                    phonenumber=data.get('phonenumber'),
                    avatar=data.get('avatar'),
                    status=data.get('status', '0'),  # 默认状态为正常
                    create_time=datetime.now(),
                    update_time=datetime.now(),
                    remark=data.get('remark')
                )
                new_user.save()
                return JsonResponse({'code': 200, 'info': '用户添加成功！'})
            else:  # 修改现有用户
                # 获取现有用户对象
                user_id = data.get('id')
                try:
                    user = SysUser.objects.get(id=user_id)
                    
                    # 只更新前端传递的字段
                    if 'email' in data:
                        user.email = data['email']
                    if 'phonenumber' in data:
                        user.phonenumber = data['phonenumber']
                    if 'avatar' in data:
                        user.avatar = data['avatar']
                    if 'remark' in data:
                        user.remark = data['remark']
                    
                    # 更新修改时间
                    user.update_time = datetime.now()
                    user.save()
                    
                    print(f"用户 {user.username} 的信息已更新")
                    return JsonResponse({'code': 200, 'info': '用户信息修改成功！'})
                    
                except SysUser.DoesNotExist:
                    return JsonResponse({'code': 404, 'info': '用户不存在！'})
                    
        except json.JSONDecodeError:
            return JsonResponse({'code': 400, 'info': '请求数据格式错误！'})
        except Exception as e:
            print(f"保存用户信息时发生错误: {e}")
            return JsonResponse({'code': 500, 'info': '服务器内部错误！'})

class PwdView(View):

    def post(self, request):
        data = json.loads(request.body.decode("utf-8"))
        id = data['id']
        oldPassword = data['oldPassword']
        newPassword = data['newPassword']
        obj_user = SysUser.objects.get(id=id)
        if obj_user.password == oldPassword:
            obj_user.password = newPassword
            obj_user.update_time = datetime.now().date()
            obj_user.save()
            return JsonResponse({'code': 200})
        else:
            return JsonResponse({'code': 500, 'errorInfo': '原密码错误！'})

class ImageView(View):
    """
    头像上传视图
    处理用户头像文件的上传和保存
    """

    def post(self, request):
        file = request.FILES.get('avatar')
        print("接收到的文件:", file)
        
        if file:
            file_name = file.name
            suffixName = file_name[file_name.rfind("."):]
            new_file_name = datetime.now().strftime('%Y%m%d%H%M%S') + suffixName
            
            # 使用os.path.join确保跨平台路径兼容性
            user_avatar_dir = os.path.join(settings.MEDIA_ROOT, 'userAvatar')
            
            # 确保目录存在
            if not os.path.exists(user_avatar_dir):
                os.makedirs(user_avatar_dir)
            
            file_path = os.path.join(user_avatar_dir, new_file_name)
            print("文件保存路径:", file_path)
            
            try:
                with open(file_path, 'wb') as f:
                    for chunk in file.chunks():
                        f.write(chunk)
                print(f"文件上传成功: {new_file_name}")
                
                # 返回完整的访问URL路径
                avatar_url = f"media/userAvatar/{new_file_name}"
                return JsonResponse({
                    'code': 200, 
                    'title': new_file_name,
                    'url': avatar_url,
                    'info': '头像上传成功'
                })
            except Exception as e:
                print(f"文件上传失败: {e}")
                return JsonResponse({'code': 500, 'errorInfo': '上传头像失败'})
        else:
            return JsonResponse({'code': 400, 'errorInfo': '未接收到文件'})


class AvatarView(View):

    def post(self, request):
        data = json.loads(request.body.decode("utf-8"))
        id = data['id']
        avatar = data['avatar']
        obj_user = SysUser.objects.get(id=id)
        obj_user.avatar = avatar
        obj_user.save()
        return JsonResponse({'code': 200})

class SearchView(View):

    def post(self, request):
        data = json.loads(request.body.decode("utf-8"))
        pageNum = data['pageNum']  # 当前页
        pageSize = data['pageSize']  # 每页大小
        query = data['query']  # 查询参数
        print(pageSize, pageNum)
        userListPage = Paginator(SysUser.objects.filter(username__icontains=query), pageSize).page(pageNum)
        print(userListPage)
        obj_users = userListPage.object_list.values()  # 转成字典
        users = list(obj_users)  # 把外层的容器转成List
        for user in users:
            userId = user['id']
            # 转换status字段为整数类型，确保前端开关组件正常工作
            user['status'] = int(user['status']) if user['status'] is not None else 0
            
            roleList = SysRole.objects.raw(
                "SELECT id,NAME FROM sys_role WHERE id IN (SELECT role_id FROM sys_user_role WHERE user_id=" + str(
                    userId) + ")")
            roleListDict = []
            for role in roleList:
                roleDict = {}
                roleDict["id"] = role.id
                roleDict["name"] = role.name
                roleListDict.append(roleDict)
            user['roleList'] = roleListDict
        total = SysUser.objects.filter(username__icontains=query).count()
        print("返回的用户数据:", users)  # 添加调试日志
        return JsonResponse({'code': 200, 'userList': users, 'total': total})

class UpdateStatusView(View):
    """
    用户状态更新视图
    处理用户启用/禁用状态的切换
    注意：1表示启用(正常)，0表示禁用(停用)
    """
    
    def post(self, request):
        # 添加详细的调试日志
        print("=" * 50)
        print("UpdateStatusView: 接收到状态更新请求")
        print(f"请求方法: {request.method}")
        print(f"请求路径: {request.path}")
        print(f"请求头: {dict(request.headers)}")
        print(f"原始请求体: {request.body}")
        print("=" * 50)
        
        try:
            # 解析请求数据
            data = json.loads(request.body.decode("utf-8"))
            user_id = data.get('id')
            status = data.get('status')
            
            print(f"解析后的数据: {data}")
            print(f"更新用户状态: ID={user_id}, 状态={status}")
            
            if user_id is None or status is None:
                print("错误: 缺少必要参数")
                return JsonResponse({'code': 400, 'info': '缺少必要参数！'})
            
            try:
                # 获取用户对象并更新状态
                user = SysUser.objects.get(id=user_id)
                print(f"找到用户: {user.username}, 当前状态: {user.status}")
                
                # 确保状态为字符串类型，统一逻辑：1启用，0禁用
                user.status = str(status)
                user.update_time = datetime.now()
                user.save()
                
                # 正确的状态文本：1表示启用(正常)，0表示禁用(停用)
                status_text = "启用" if status == 1 else "禁用"
                print(f"用户 {user.username} 状态已更新为: {status_text} (值: {status})")
                
                return JsonResponse({
                    'code': 200, 
                    'info': f'用户状态已更新为{status_text}！'
                })
                
            except SysUser.DoesNotExist:
                print("错误: 用户不存在")
                return JsonResponse({'code': 404, 'info': '用户不存在！'})
                
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            return JsonResponse({'code': 400, 'info': '请求数据格式错误！'})
        except Exception as e:
            print(f"更新用户状态时发生错误: {e}")
            import traceback
            traceback.print_exc()
            return JsonResponse({'code': 500, 'info': '服务器内部错误！'})


class ResetPasswordView(View):
    """
    密码重置视图
    重置用户密码为默认密码
    """
    
    def post(self, request):
        try:
            # 解析请求数据
            data = json.loads(request.body.decode("utf-8"))
            user_id = data.get('id')
            
            print(f"重置用户密码: ID={user_id}")
            
            if user_id is None:
                return JsonResponse({'code': 400, 'info': '缺少用户ID参数！'})
            
            try:
                # 获取用户对象并重置密码
                user = SysUser.objects.get(id=user_id)
                
                # 不允许重置超级管理员账户的密码
                if user.username == 'admin':
                    return JsonResponse({'code': 403, 'info': '不能重置超级管理员密码！'})
                
                # 重置为默认密码
                default_password = '123456'
                user.password = default_password
                user.update_time = datetime.now()
                user.save()
                
                print(f"用户 {user.username} 的密码已重置")
                
                return JsonResponse({
                    'code': 200, 
                    'info': f'用户 {user.username} 的密码已重置为: {default_password}'
                })
                
            except SysUser.DoesNotExist:
                return JsonResponse({'code': 404, 'info': '用户不存在！'})
                
        except json.JSONDecodeError:
            return JsonResponse({'code': 400, 'info': '请求数据格式错误！'})
        except Exception as e:
            print(f"重置密码时发生错误: {e}")
            return JsonResponse({'code': 500, 'info': '服务器内部错误！'})


class DeleteView(View):
    """
    用户删除视图
    删除指定的用户记录，支持单个删除和批量删除
    """
    
    def post(self, request):
        try:
            # 解析请求数据
            data = json.loads(request.body.decode("utf-8"))
            
            # 支持单个删除和批量删除
            if 'id' in data:
                # 单个删除
                user_id = data.get('id')
                id_list = [user_id]
            elif 'idList' in data:
                # 批量删除
                id_list = data.get('idList')
            else:
                return JsonResponse({'code': 400, 'info': '缺少用户ID参数！'})
            
            print(f"删除用户: ID列表={id_list}")
            
            if not id_list:
                return JsonResponse({'code': 400, 'info': '删除列表不能为空！'})
            
            deleted_usernames = []
            
            try:
                # 遍历每个用户ID进行删除
                for user_id in id_list:
                    # 获取用户对象
                    user = SysUser.objects.get(id=user_id)
                    
                    # 不允许删除超级管理员账户
                    if user.username == 'admin':
                        continue
                    
                    username = user.username
                    
                    # 先删除用户角色关联表中的记录
                    from role.models import SysUserRole
                    SysUserRole.objects.filter(user_id=user_id).delete()
                    print(f"已删除用户 {username} 的角色关联信息")
                    
                    # 再删除用户信息
                    user.delete()
                    deleted_usernames.append(username)
                    print(f"用户 {username} 已被删除")
                
                if deleted_usernames:
                    return JsonResponse({
                        'code': 200, 
                        'info': f'成功删除用户: {", ".join(deleted_usernames)}'
                    })
                else:
                    return JsonResponse({'code': 403, 'info': '没有可删除的用户！'})
                
            except SysUser.DoesNotExist:
                return JsonResponse({'code': 404, 'info': '用户不存在！'})
                
        except json.JSONDecodeError:
            return JsonResponse({'code': 400, 'info': '请求数据格式错误！'})
        except Exception as e:
            print(f"删除用户时发生错误: {e}")
            return JsonResponse({'code': 500, 'info': '服务器内部错误！'})


class CheckUsernameView(View):
    """
    用户名检查视图
    检查用户名是否已存在，用于前端用户添加时的实时验证
    """
    
    def post(self, request):
        try:
            # 解析请求数据
            data = json.loads(request.body.decode("utf-8"))
            username = data.get('username')
            
            print(f"检查用户名是否存在: {username}")
            
            if not username:
                return JsonResponse({'code': 400, 'info': '用户名不能为空！'})
            
            # 检查用户名是否已存在
            try:
                SysUser.objects.get(username=username)
                # 如果找到了用户，说明用户名已存在
                print(f"用户名 {username} 已存在")
                return JsonResponse({'code': 500, 'info': '用户名已存在！'})
                
            except SysUser.DoesNotExist:
                # 如果没有找到用户，说明用户名可以使用
                print(f"用户名 {username} 可以使用")
                return JsonResponse({'code': 200, 'info': '用户名可以使用！'})
                
        except json.JSONDecodeError:
            return JsonResponse({'code': 400, 'info': '请求数据格式错误！'})
        except Exception as e:
            print(f"检查用户名时发生错误: {e}")
            return JsonResponse({'code': 500, 'info': '服务器内部错误！'})


class ActionView(View):
    """
    用户详情获取视图
    根据用户ID获取用户的详细信息，用于前端编辑用户时的数据回显
    """
    
    def get(self, request):
        try:
            # 从URL查询参数获取用户ID
            user_id = request.GET.get('id')
            
            print(f"获取用户详情: ID={user_id}")
            
            if not user_id:
                return JsonResponse({'code': 400, 'info': '缺少用户ID参数！'})
            
            try:
                # 获取用户对象
                user = SysUser.objects.get(id=user_id)
                
                # 序列化用户数据
                user_data = SysUserSerializer(user).data
                
                print(f"返回用户 {user.username} 的详细信息")
                
                return JsonResponse({
                    'code': 200, 
                    'user': user_data,
                    'info': '获取用户信息成功！'
                })
                
            except SysUser.DoesNotExist:
                return JsonResponse({'code': 404, 'info': '用户不存在！'})
                
        except Exception as e:
            print(f"获取用户详情时发生错误: {e}")
            return JsonResponse({'code': 500, 'info': '服务器内部错误！'})
    
    def delete(self, request):
        """
        删除操作
        :param request:
        :return:
        """
        idList = json.loads(request.body.decode("utf-8"))
        # 先删除用户角色关联表中的记录
        from role.models import SysUserRole
        SysUserRole.objects.filter(user_id__in=idList).delete()
        # 再删除用户信息
        SysUser.objects.filter(id__in=idList).delete()
        return JsonResponse({'code': 200})
