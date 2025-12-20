from django.urls import path
from . import views
from .views import TreeListView

urlpatterns = [
    path('', views.index, name='menu_index'),
    # 其他 URL 配置
    path('treeList', TreeListView.as_view(), name='treeList'),
]