from django.urls import path
from .views import TestView  # 导入 TestView
from .views import JwtTestView
from .views import LoginView
from .views import SaveView  # 导入 SaveView
from .views import PasswordView  # 导入新的密码重置视图
from .views import ImageView  # 导入 ImageView
from .views import AvatarView  # 导入 AvatarView
from .views import SearchView  # 导入 SearchView
from .views import StatusView  # 导入新的状态更新视图
from .views import DeleteView  # 导入用户删除视图
from .views import CheckUsernameView  # 导入用户名检查视图
from .views import ActionView  # 导入用户详情获取视图

urlpatterns = [
    path('test', TestView.as_view(), name='test'),  # 确保这里正确配置了 test 路径
    path('jwt_test', JwtTestView.as_view(), name='jwt_test'), # jwt测试
    path('login', LoginView.as_view(), name='login'), # 登录20250525
    path('save', SaveView.as_view(), name='user_save'), # 用户保存接口
    path('updateUserPwd', PasswordView.as_view(), name='updateUserPwd'),  # 修改密码（旧接口保持兼容）
    path('resetPassword', PasswordView.as_view(), name='resetPassword'), # 重置密码
    path('uploadImage', ImageView.as_view(), name='uploadImage'),  # 头像上传
    path('updateAvatar', AvatarView.as_view(), name='updateAvatar'),  # 更新头像
    path('search', SearchView.as_view(), name='search'), # 用户信息查询
    path('updateStatus', StatusView.as_view(), name='updateStatus'), # 用户状态更新
    path('status', StatusView.as_view(), name='status'), # 状态修改
    path('delete', DeleteView.as_view(), name='delete'), # 用户删除
    path('check', CheckUsernameView.as_view(), name='check'), # 用户名检查
    path('action', ActionView.as_view(), name='action'), # 用户详情获取
]