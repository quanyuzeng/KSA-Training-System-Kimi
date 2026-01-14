# KSA Training System 部署指南

## 系统要求

### 硬件要求
- CPU: 4核心以上
- 内存: 8GB以上
- 存储: 50GB以上可用空间

### 软件要求
- Docker 20.10+
- Docker Compose 2.0+
- Git

## 快速部署

### 1. 克隆代码
```bash
git clone https://github.com/quanyuzeng/KSA-Training-System-Kimi.git
cd KSA-Training-System-Kimi
```

### 2. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，修改必要的配置
```

### 3. 启动服务
```bash
chmod +x start.sh
./start.sh
```

### 4. 访问系统
- 前端地址: http://localhost
- 后端API地址: http://localhost/api/
- Django管理后台: http://localhost/admin/

## 详细部署步骤

### 1. 环境准备

#### 安装Docker
```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# CentOS/RHEL
sudo yum install -y docker
sudo systemctl start docker
sudo systemctl enable docker
```

#### 安装Docker Compose
```bash
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 2. 代码部署

#### 克隆代码库
```bash
git clone https://github.com/quanyuzeng/KSA-Training-System-Kimi.git
cd KSA-Training-System-Kimi
```

#### 创建必要的目录
```bash
mkdir -p logs media ssl frontend/dist database
```

### 3. 配置修改

#### 修改环境变量
```bash
cp .env.example .env
```

编辑 `.env` 文件，修改以下重要配置：
- `SECRET_KEY`: Django密钥，生产环境请更换
- `DATABASE_URL`: 数据库连接字符串
- `REDIS_URL`: Redis连接字符串
- `EMAIL_*`: 邮件服务器配置

#### 修改Nginx配置（可选）
如果需要使用HTTPS，请修改 `nginx.conf` 文件，添加SSL证书配置。

### 4. 数据库初始化

#### 创建数据库
```bash
docker-compose up -d db
```

#### 运行数据库迁移
```bash
docker-compose run backend python manage.py migrate
```

#### 创建超级用户
```bash
docker-compose run backend python manage.py createsuperuser
```

#### 初始化数据（可选）
```bash
docker-compose run backend python manage.py loaddata init_data.json
```

### 5. 启动所有服务

```bash
docker-compose up -d
```

### 6. 验证部署

#### 检查服务状态
```bash
docker-compose ps
```

#### 查看日志
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
```

## 系统配置

### 1. 数据库配置

#### PostgreSQL配置
- 数据库名: ksa_training
- 用户名: ksa_user
- 密码: ksa_password
- 端口: 5432

#### Redis配置
- 端口: 6379
- 数据库: 0

### 2. Django配置

#### 生产环境配置
```python
# 修改 tcms/settings/production.py
DEBUG = False
ALLOWED_HOSTS = ['your-domain.com']
```

#### 静态文件收集
```bash
docker-compose run backend python manage.py collectstatic --noinput
```

### 3. 前端配置

#### 生产环境构建
```bash
cd tcms/frontend
npm run build
```

#### API地址配置
修改 `tcms/frontend/.env.production` 文件中的 `VUE_APP_API_BASE_URL`。

## 监控和维护

### 1. 日志监控

#### 查看实时日志
```bash
docker-compose logs -f
```

#### 日志文件位置
- Django日志: /app/logs/django.log
- Nginx日志: /var/log/nginx/
- 应用日志: ./logs/

### 2. 性能监控

#### 使用Prometheus和Grafana（可选）
```yaml
# 添加监控服务到 docker-compose.yml
prometheus:
  image: prom/prometheus
  ports:
    - "9090:9090"

grafana:
  image: grafana/grafana
  ports:
    - "3001:3000"
```

### 3. 备份策略

#### 数据库备份
```bash
# 自动备份脚本
#!/bin/bash
BACKUP_DIR="/backup/ksa-training"
DATE=$(date +%Y%m%d_%H%M%S)
docker-compose exec -T db pg_dump -U ksa_user ksa_training > $BACKUP_DIR/backup_$DATE.sql
```

#### 文件备份
```bash
# 备份媒体文件
tar -czf media_backup_$(date +%Y%m%d).tar.gz media/
```

## 故障排除

### 1. 服务启动失败

#### 检查端口占用
```bash
netstat -tlnp | grep :80
netstat -tlnp | grep :8000
netstat -tlnp | grep :5432
```

#### 检查Docker状态
```bash
docker ps
docker-compose logs
```

### 2. 数据库连接问题

#### 检查数据库连接
```bash
docker-compose exec db pg_isready -U ksa_user -d ksa_training
```

#### 重置数据库
```bash
docker-compose down -v
docker-compose up -d db
```

### 3. 前端构建问题

#### 清除缓存
```bash
cd tcms/frontend
rm -rf node_modules package-lock.json
npm install
```

### 4. 权限问题

#### 修复文件权限
```bash
sudo chown -R $USER:$USER ./
chmod +x start.sh
```

## 安全建议

### 1. 网络安全
- 使用HTTPS协议
- 配置防火墙规则
- 限制IP访问

### 2. 密码安全
- 使用强密码
- 定期更换密码
- 启用双因素认证

### 3. 数据安全
- 定期备份数据
- 加密敏感数据
- 限制数据库访问权限

## 性能优化

### 1. 数据库优化
- 添加索引
- 优化查询
- 使用连接池

### 2. 缓存优化
- 配置Redis缓存
- 使用CDN
- 启用浏览器缓存

### 3. 前端优化
- 代码分割
- 图片压缩
- 启用Gzip压缩

## 扩展配置

### 1. 邮件服务
配置SMTP服务器用于发送通知邮件。

### 2. 消息队列
使用Celery + Redis实现异步任务处理。

### 3. 文件存储
配置云存储服务（如AWS S3、阿里云OSS）。

## 技术支持

如有问题，请联系技术支持：
- GitHub Issues: https://github.com/quanyuzeng/KSA-Training-System-Kimi/issues
- Email: support@example.com

## 版本信息

- 当前版本: 1.0.0
- 发布日期: 2026-01-14
- 更新日志: CHANGELOG.md
