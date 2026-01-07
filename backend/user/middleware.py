from django.http import HttpResponse
from django.utils.deprecation import MiddlewareMixin
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken

class JwtAuthenticationMiddleware(MiddlewareMixin):
    """
    JWT认证中间件
    用于拦截请求并验证JWT token的有效性
    """

    def process_request(self, request):
        # 定义不需要token验证的路径白名单
        white_list = ["/user/login", "/user/captcha", "/user/behavior-captcha"]  # 请求白名单
        path = request.path
        
        # 检查当前请求路径是否需要token验证
        # 白名单中的路径和/media开头的路径不需要验证
        if path not in white_list and not path.startswith("/media"):
            print("要进行token验证")
            # 从请求头中获取token
            token = request.META.get('HTTP_AUTHORIZATION')
            print("token:", token)
            try:
                # 使用simplejwt验证token
                AccessToken(token)
            # 处理token相关异常
            except (TokenError, InvalidToken) as e:
                return HttpResponse('Token验证失败！')
        else:
            # 白名单路径或媒体文件路径，无需token验证
            print("不需要token验证")
            return None