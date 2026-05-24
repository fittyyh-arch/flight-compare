#!/bin/bash
echo "✈️  Flight Compare - 安装依赖"
echo "================================"

pip3 install -r requirements.txt

echo ""
echo "📦 安装 Chromium 浏览器引擎..."
playwright install chromium

echo ""
echo "✅ 安装完成！运行以下命令启动："
echo "   python3 app.py"
