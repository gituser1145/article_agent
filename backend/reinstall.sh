#!/bin/bash
# 重新安装依赖脚本

echo "========================================"
echo "清理并重新安装依赖"
echo "========================================"

# 激活虚拟环境
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
else
    echo "错误: 虚拟环境不存在，请先运行 start.sh"
    exit 1
fi

# 清理已安装标记
rm -f venv/.installed

# 升级pip
echo "升级pip..."
pip install --upgrade pip

# 卸载可能冲突的包
echo "清理旧版本..."
pip uninstall -y langchain langchain-core langchain-openai langchain-community 2>/dev/null

# 安装依赖
echo "安装新依赖..."
pip install -r requirements.txt

# 创建安装标记
if [ $? -eq 0 ]; then
    touch venv/.installed
    echo "✅ 依赖安装成功"
else
    echo "❌ 依赖安装失败"
    exit 1
fi

echo "========================================"
echo "可以运行 ./start.sh 启动服务"
echo "========================================"

