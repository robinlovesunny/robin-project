from django.urls import path
from .views import TestView  # 导入 TestView
from .views import JwtTestView
from .views import LoginView

urlpatterns = [
    path('test', TestView.as_view(), name='test'),  # 确保这里正确配置了 test 路径
    path('jwt_test', JwtTestView.as_view(), name='jwt_test'), # jwt测试
    path('login', LoginView.as_view(), name='login'), # 登录20250525
]