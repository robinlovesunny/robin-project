from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='menu_index'),
    # 其他 URL 配置
]