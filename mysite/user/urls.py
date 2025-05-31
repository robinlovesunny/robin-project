from django.urls import path
from .views import TestView  # 导入 TestView
from .views import JwtTestView
from .views import LoginView
from .views import SaveView  # 导入 SaveView
from .views import PwdView  # 导入 PwdView
from .views import ImageView  # 导入 ImageView
from .views import AvatarView  # 导入 AvatarView

urlpatterns = [
    path('test', TestView.as_view(), name='test'),  # 确保这里正确配置了 test 路径
    path('jwt_test', JwtTestView.as_view(), name='jwt_test'), # jwt测试
    path('login', LoginView.as_view(), name='login'), # 登录20250525
    path('save', SaveView.as_view(), name='user_save'), # 用户保存接口
    path('updateUserPwd', PwdView.as_view(), name='updateUserPwd'),  # 修改密码
    path('uploadImage', ImageView.as_view(), name='uploadImage'),  # 头像上传
    path('updateAvatar', AvatarView.as_view(), name='updateAvatar'),  # 更新头像
]