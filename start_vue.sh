#!/bin/bash
# Vue.js 启动脚本

echo "🎨 启动Vue前端服务..."

# 进入Vue项目目录
cd /Users/jiabin/Desktop/DjangoTest_20250820/python222_vue3_admin3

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