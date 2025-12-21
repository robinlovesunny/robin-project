from django.urls import path
from . import views
from .views import RoleSearchView, RoleActionView, RoleDetailView, RoleMenuView, RoleGrantView, UserRoleGrantView

urlpatterns = [
    path('', views.index, name='role_index'),
    # 角色搜索API - 支持分页和关键词搜索
    path('search', RoleSearchView.as_view(), name='role_search'),
    # 角色操作API - 支持增删改操作
    path('action', RoleActionView.as_view(), name='role_action'),
    # 角色详情API - 获取单个角色信息
    path('detail/<int:role_id>', RoleDetailView.as_view(), name='role_detail'),
    # 角色菜单权限查询API - 获取角色已分配的菜单权限
    path('menus', RoleMenuView.as_view(), name='role_menus'),
    # 角色权限分配API - 分配角色菜单权限
    path('grant', RoleGrantView.as_view(), name='role_grant'),
    # 用户角色分配API
    path('userGrant', UserRoleGrantView.as_view(), name='user_role_grant'),
    # 其他 URL 配置
]