#!/bin/bash
# MySQL 数据库设置脚本

echo "🗄️ 设置MySQL数据库..."

# 检查MySQL是否运行
echo "🔍 检查MySQL服务状态..."
brew services list | grep mysql

# 启动MySQL服务
echo "📡 启动MySQL服务..."
brew services start mysql

# 等待MySQL启动
sleep 3

echo "🔧 数据库设置说明:"
echo "1. 请确保MySQL服务正在运行"
echo "2. 数据库配置信息:"
echo "   - 数据库名: unicom"
echo "   - 用户名: root"
echo "   - 密码: 123456"
echo "   - 主机: localhost"
echo "   - 端口: 3306"
echo ""
echo "3. 如果数据库不存在，请执行:"
echo "   mysql -u root -p"
echo "   CREATE DATABASE unicom CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
echo ""
echo "4. 如果需要导入测试数据，请执行:"
echo "   mysql -u root -p unicom < docs/database/unicom_database_setup.sql"

# 测试数据库连接
echo "🔍 测试数据库连接..."
mysql -u root -p123456 -e "SHOW DATABASES LIKE 'unicom';" 2>/dev/null || echo "⚠️ 数据库连接失败，请检查MySQL配置"