from django.http import HttpResponse
from django.utils.deprecation import MiddlewareMixin
from jwt import ExpiredSignatureError, InvalidTokenError, PyJWTError
from rest_framework_jwt.settings import api_settings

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
                # 获取JWT解码处理器并验证token
                jwt_decode_handler = api_settings.JWT_DECODE_HANDLER
                jwt_decode_handler(token)
            # 处理token过期异常
            except ExpiredSignatureError:
                return HttpResponse('Token过期，请重新登录！')
            # 处理token无效异常
            except InvalidTokenError:
                return HttpResponse('Token验证失败！')
            # 处理其他JWT相关异常
            except PyJWTError:
                return HttpResponse('Token验证异常！')
        else:
            # 白名单路径或媒体文件路径，无需token验证
            print("不需要token验证")
            return None