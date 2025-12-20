#!/bin/bash

echo "🚀 启动Django + Vue.js 项目..."

# 获取脚本所在目录的父目录作为项目根目录
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
DJANGO_PATH="$PROJECT_ROOT/backend"
VUE_PATH="$PROJECT_ROOT/frontend"

echo "📍 项目路径: $PROJECT_ROOT"
echo "📍 Django路径: $DJANGO_PATH"
echo "📍 Vue路径: $VUE_PATH"

# 检查环境
echo "🔍 检查Python环境..."
which python3
python3 --version

echo "🔍 检查Node.js环境..."
which node
node --version
npm --version

# 安装Django依赖
echo "📦 安装Django依赖..."
cd "$DJANGO_PATH"
pip3 install Django==5.2
pip3 install djangorestframework
pip3 install django-cors-headers
pip3 install mysqlclient
pip3 install graphene-django
pip3 install PyJWT
pip3 install django-rest-framework-jwt

# 检查数据库连接
echo "🗄️  测试数据库连接..."
python3 manage.py check

# 执行数据库迁移
echo "🗄️  执行数据库迁移..."
python3 manage.py migrate

# 启动Django服务
echo "📡 启动Django后端服务..."
nohup python3 manage.py runserver 127.0.0.1:8000 > django.log 2>&1 &
DJANGO_PID=$!
echo "Django服务已启动 (PID: $DJANGO_PID) - http://127.0.0.1:8000"

# 等待Django启动
sleep 5

# 安装Vue依赖并启动
echo "📦 安装Vue依赖..."
cd "$VUE_PATH"
npm install

echo "🎨 启动Vue前端服务..."
npm run serve

echo "✅ 服务启动完成!"
echo "🌐 前端地址: http://localhost:8080"
echo "🔧 后端地址: http://127.0.0.1:8000"