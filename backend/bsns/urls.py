from django.urls import path
from . import views

urlpatterns = [
    # 部门管理
    path('dept/list', views.dept_list),       # 获取部门树
    path('dept/all', views.dept_all),         # 获取所有部门（下拉）
    path('dept/search', views.dept_search),   # 搜索部门
    path('dept/detail', views.dept_detail),   # 部门详情
    path('dept/action', views.dept_action),   # 增删改
    path('dept/status', views.dept_status),   # 状态修改
    
    # 岗位管理
    path('post/search', views.post_search),   # 搜索岗位
    path('post/all', views.post_all),         # 获取所有岗位（下拉）
    path('post/detail', views.post_detail),   # 岗位详情
    path('post/action', views.post_action),   # 增删改
    path('post/status', views.post_status),   # 状态修改
]
