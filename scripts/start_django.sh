#!/bin/bash
# Django 启动脚本

echo "🚀 启动Django后端服务..."

# 进入Django项目目录
# 获取脚本所在目录的父目录作为项目根目录
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT/backend"

# 检查Python环境
echo "🔍 检查Python环境:"
python3 --version

# 安装依赖
echo "📦 安装Django依赖..."
pip3 install Django==5.2
pip3 install djangorestframework
pip3 install django-cors-headers
pip3 install graphene-django
pip3 install PyJWT

# 尝试安装MySQL客户端（可能需要先安装MySQL开发库）
echo "📦 尝试安装MySQL客户端..."
pip3 install mysqlclient || echo "⚠️ MySQL客户端安装失败，请手动安装"

# 检查项目配置
echo "🔍 检查Django配置..."
python3 manage.py check

# 执行数据库迁移
echo "🗄️ 执行数据库迁移..."
python3 manage.py migrate

# 启动Django开发服务器
echo "📡 启动Django服务器 (http://127.0.0.1:8000)..."
python3 manage.py runserver 127.0.0.1:8000