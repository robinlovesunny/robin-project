from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.shortcuts import render
from graphene_django.views import GraphQLView
from django.conf import settings
from django.views.static import serve
from django.urls import re_path

def home(request):
    return render(request, 'index.html')

urlpatterns = [
    path('', home, name='home'),  # 使用函數視圖
    path('user/', include('user.urls')),  # 用户模块
    path('role/', include('role.urls')),  # 角色模块
    path('menu/', include('menu.urls')),  # 权限模块
    path('intelligence/', include('intelligence.urls')),  # 情报管理模块
    path('llm/', include('llm.urls')),  # LLM 聊天机器人模块
    path('bsns/', include('bsns.urls')),  # 组织管理模块（部门/岗位）
    path('price-scout/', include('price_scout.urls')),  # 报价侠模块
    path('graphql', GraphQLView.as_view(graphiql=True)),  # 不帶斜線的版本
    path('graphql/', GraphQLView.as_view(graphiql=True)),  # 帶斜線的版本
     # 配置媒体文件的路由地址
    re_path('media/(?P<path>.*)', serve, {'document_root': settings.MEDIA_ROOT}, name='media')
]
