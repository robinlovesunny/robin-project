#!/bin/bash

echo "🚀 开始运行单元测试..."

# 切换到后端目录
cd "$(dirname "$0")/../backend" || exit

# 清理旧报告
echo "🧹 清理旧的测试报告..."
rm -rf reports/
mkdir -p reports

# 运行测试
echo "🧪 执行测试用例..."
pytest \
  --html=reports/test_report.html \
  --self-contained-html \
  --alluredir=reports/allure-results \
  --cov=. \
  --cov-report=html:reports/coverage \
  --cov-report=term-missing

# 生成 Allure 报告
echo "📊 生成 Allure 报告..."
if command -v allure &> /dev/null; then
    allure generate reports/allure-results -o reports/allure-report --clean
    echo "✅ Allure 报告已生成"
else
    echo "⚠️  Allure 命令未安装,跳过 Allure 报告生成"
    echo "   安装方法: brew install allure"
fi

echo ""
echo "✅ 测试完成!"
echo "📊 报告位置:"
echo "  - pytest-html: reports/test_report.html"
echo "  - 覆盖率: reports/coverage/index.html"
if command -v allure &> /dev/null; then
    echo "  - Allure: reports/allure-report/index.html"
fi
echo ""

# 自动打开报告
read -p "是否打开测试报告? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    if command -v allure &> /dev/null; then
        allure open reports/allure-report
    else
        open reports/test_report.html
    fi
fi
