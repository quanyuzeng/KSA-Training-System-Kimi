#!/bin/bash

# KSA Training System 启动脚本

set -e

echo "=========================================="
echo "KSA Training System 启动脚本"
echo "=========================================="

# 检查Docker和Docker Compose是否安装
if ! command -v docker &> /dev/null; then
    echo "错误: Docker 未安装"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "错误: Docker Compose 未安装"
    exit 1
fi

# 创建必要的目录
echo "创建必要的目录..."
mkdir -p logs media ssl frontend/dist database

# 设置环境变量
echo "设置环境变量..."
export COMPOSE_PROJECT_NAME=ksa-training
export COMPOSE_FILE=docker-compose.yml

# 启动服务
echo "启动Docker服务..."
docker-compose up -d

echo "=========================================="
echo "服务启动完成！"
echo "=========================================="
echo "前端访问地址: http://localhost"
echo "后端API地址: http://localhost/api/"
echo "Django管理后台: http://localhost/admin/"
echo ""
echo "查看日志: docker-compose logs -f"
echo "停止服务: docker-compose down"
echo "=========================================="
