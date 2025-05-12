from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='role_index'),
    # 其他 URL 配置
]