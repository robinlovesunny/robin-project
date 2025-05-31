import json  # 添加json导入
import os  # 添加os导入
from datetime import datetime  # 添加datetime导入
from django.http import JsonResponse
from django.shortcuts import render
from django.views import View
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
        username = request.GET.get("username")
        password = request.GET.get("password")
        try:
            user = SysUser.objects.get(username=username, password=password)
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
            print(e)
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