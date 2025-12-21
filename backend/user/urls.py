from django.urls import path
from . import views

urlpatterns = [
    path('login', views.LoginView.as_view()),
    path('test', views.TestView.as_view()),
    path('jwtTest', views.JwtTestView.as_view()),
    path('save', views.SaveView.as_view()),
    path('resetPassword', views.PasswordView.as_view()),
    path('status', views.StatusView.as_view()),  # 用户状态修改
    path('uploadAvatar', views.ImageView.as_view()),
    path('updateAvatar', views.AvatarView.as_view()),
    path('search', views.SearchView.as_view()),
    path('action', views.ActionView.as_view()),
    path('check', views.CheckUsernameView.as_view()),
    path('updateUserPwd', views.UpdateUserPwdView.as_view()),  # 用户修改密码
    path('captcha', views.CaptchaView.as_view()),  # 验证码接口
    path('behavior-captcha', views.BehaviorCaptchaView.as_view()),  # 无感验证码接口
]
