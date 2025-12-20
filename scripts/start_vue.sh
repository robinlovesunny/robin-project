#!/bin/bash
# Vue.js 启动脚本

echo "🎨 启动Vue前端服务..."

# 进入Vue项目目录
# 获取脚本所在目录的父目录作为项目根目录
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT/frontend"

# 检查Node.js环境
echo "🔍 检查Node.js环境:"
node --version
npm --version

# 清理并安装依赖
echo "📦 安装Vue依赖..."
npm cache clean --force
npm install

# 启动Vue开发服务器
echo "🌐 启动Vue服务器 (http://localhost:8080)..."
npm run serve