import logging  # 导入 logging 模块

logger = logging.getLogger(__name__)  # 创建 logger 实例

from django.shortcuts import render, HttpResponse


# 引入restapi包
from django.views import View
from django.http import JsonResponse
from django.core.cache import cache  # 导入 cache
# 导入models
from .models import SysUser

# 导入jwt包
from rest_framework_jwt.settings import api_settings
# 导入serializers
from user.models import SysUser, SysUserSerializer



class LoginView(View):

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
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'info': '用户名或者密码错误！'})
        return JsonResponse({'code': 200, 'token': token, 'user': SysUserSerializer(user).data, 'info': '登录成功'})





class TestView(View):   
    # def get(self, request):
    #     cache.clear()  # 清理缓存
    #     logger.info("TestView is called and cache is cleared")  # 添加日志输出
    #     return JsonResponse({'code': 200, 'info': '测试！'})
    # def get(self,request):
    #     userList_obj=SysUser.objects.all()
    #     print(userList_obj, type(userList_obj))
    #     userList_dict=userList_obj.values() # 转存字典
    #     print(userList_dict,type(userList_dict))
    #     userList=list(userList_dict) # 把外层的容器转为List
    #     print(userList, type(userList))
    #     return JsonResponse({'code': 200, 'info': '测试！','data':userList})
    
    def get(self, request):
        token = request.META.get('HTTP_AUTHORIZATION')
        print("token:", token)
        if token is not None and token != '':
            userList_obj = SysUser.objects.all()
            print(userList_obj, type(userList_obj))
            userList_dict = userList_obj.values()  # 转存字典
            print(userList_dict, type(userList_dict))
            userList = list(userList_dict)  # 把外层的容器转为List
            print(userList, type(userList))
            return JsonResponse({'code': 200, 'info': '测试！', 'data': userList})
        else:
            return JsonResponse({'code': 401, 'info': '没有访问权限！'})

# 验证下codeup导入
# 验证下codeup导入2
# 验证下codeup导入3
# 验证下codeup导入4
# 验证下codeup导入5
# 验证下codeup导入6
from django.shortcuts import get_object_or_404  # 导入 get_object_or_404

class JwtTestView(View):
    def get(self, request):
        try:
            # 尝试获取用户
            user = get_object_or_404(SysUser, username='python222', password='123456')
        except SysUser.DoesNotExist:
            # 如果用户不存在，返回 404 错误
            return JsonResponse({'code': 404, 'error': 'User not found'}, status=404)

        jwt_payload_handler = api_settings.JWT_PAYLOAD_HANDLER
        jwt_encode_handler = api_settings.JWT_ENCODE_HANDLER

        # 将用户对象传递进去，获取到该对象的属性值
        payload = jwt_payload_handler(user)
        
        # 将属性值编码成jwt格式的字符串
        token = jwt_encode_handler(payload)

        return JsonResponse({'code': 200, 'token': token})
