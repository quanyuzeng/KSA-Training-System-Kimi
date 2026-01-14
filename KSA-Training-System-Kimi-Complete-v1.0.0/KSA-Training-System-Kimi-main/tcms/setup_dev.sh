#!/bin/bash

# TCMS 开发环境设置脚本

set -e

echo "=========================================="
echo "TCMS 开发环境设置"
echo "=========================================="

# 检查Python版本
echo "检查Python版本..."
python_version=$(python3 --version 2>&1)
echo "  Python版本: $python_version"

# 检查Node.js版本
echo "检查Node.js版本..."
node_version=$(node --version 2>&1)
echo "  Node.js版本: $node_version"

# 检查MySQL
echo "检查MySQL..."
if command -v mysql &> /dev/null; then
    mysql_version=$(mysql --version 2>&1)
    echo "  MySQL: $mysql_version"
else
    echo "  警告: 未找到MySQL命令"
fi

# 检查Redis
echo "检查Redis..."
if command -v redis-server &> /dev/null; then
    redis_version=$(redis-server --version 2>&1 | head -1)
    echo "  Redis: $redis_version"
else
    echo "  警告: 未找到Redis命令"
fi

# 设置后端
echo "=========================================="
echo "设置后端环境"
echo "=========================================="

cd backend

# 创建虚拟环境
echo "创建Python虚拟环境..."
python3 -m venv venv

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "安装Python依赖..."
pip install --upgrade pip
pip install -r requirements.txt

# 复制环境变量
echo "配置环境变量..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "  已创建 .env 文件，请根据实际情况修改配置"
else
    echo "  .env 文件已存在"
fi

# 返回项目根目录
cd ..

# 设置前端
echo "=========================================="
echo "设置前端环境"
echo "=========================================="

cd frontend

# 安装依赖
echo "安装Node.js依赖..."
npm install

# 返回项目根目录
cd ..

# 创建数据库表
echo "=========================================="
echo "数据库设置"
echo "=========================================="

echo "请确保MySQL服务正在运行，然后执行以下命令："
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  python manage.py makemigrations"
echo "  python manage.py migrate"
echo "  python manage.py createsuperuser"
echo "  python manage.py runserver"

echo ""
echo "=========================================="
echo "设置完成！"
echo "=========================================="
echo "启动后端:"
echo "  cd backend && source venv/bin/activate && python manage.py runserver"
echo ""
echo "启动前端:"
echo "  cd frontend && npm run dev"
echo ""
echo "访问地址:"
echo "  前端: http://localhost:5173"
echo "  后端API: http://localhost:8000"
echo "  Django Admin: http://localhost:8000/admin"
echo "=========================================="
