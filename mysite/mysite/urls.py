from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.shortcuts import render
from graphene_django.views import GraphQLView

def home(request):
    return render(request, 'index.html')

urlpatterns = [
    path('', home, name='home'),  # 使用函數視圖
    path('user/', include('user.urls')),
    path('graphql', GraphQLView.as_view(graphiql=True)),  # 不帶斜線的版本
    path('graphql/', GraphQLView.as_view(graphiql=True)),  # 帶斜線的版本
]
