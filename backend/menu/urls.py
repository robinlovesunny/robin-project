from django.urls import path
from . import views
from .views import TreeListView, MenuActionView, MenuListView

urlpatterns = [
    path('', views.index, name='menu_index'),
    path('treeList', TreeListView.as_view(), name='treeList'),
    path('list', MenuListView.as_view(), name='menuList'),
    path('action', MenuActionView.as_view(), name='menuAction'),
]