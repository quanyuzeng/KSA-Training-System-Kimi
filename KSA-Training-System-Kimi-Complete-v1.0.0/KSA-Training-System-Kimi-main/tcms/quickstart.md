# TCMS 快速启动指南

## 环境准备

### 1. 安装基础软件

**Python 3.8+**
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3.8 python3.8-venv python3-pip

# CentOS/RHEL
sudo yum install python38 python38-pip

# Windows
# 从 https://www.python.org/downloads/ 下载安装
```

**Node.js 16+**
```bash
# 使用 NodeSource
curl -fsSL https://deb.nodesource.com/setup_16.x | sudo -E bash -
sudo apt-get install -y nodejs

# 或使用 nvm
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
nvm install 16
nvm use 16
```

**MySQL 8.0**
```bash
# Ubuntu/Debian
sudo apt install mysql-server

# CentOS/RHEL
sudo yum install mysql-server
sudo systemctl start mysqld
```

**Redis**
```bash
# Ubuntu/Debian
sudo apt install redis-server

# CentOS/RHEL
sudo yum install redis
sudo systemctl start redis
```

### 2. 创建数据库

```sql
-- 登录MySQL
mysql -u root -p

-- 创建数据库
CREATE DATABASE tcms_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 创建用户
CREATE USER 'tcms_user'@'localhost' IDENTIFIED BY 'tcms_password';

-- 授权
GRANT ALL PRIVILEGES ON tcms_db.* TO 'tcms_user'@'localhost';
FLUSH PRIVILEGES;
```

## 后端启动

### 1. 克隆项目
```bash
cd /path/to/your/project
git clone <repository-url> tcms
cd tcms
```

### 2. 配置后端
```bash
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Linux/Mac
source venv/bin/activate
# Windows
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 复制环境变量模板
cp .env.example .env
```

### 3. 编辑配置文件
编辑 `.env` 文件：
```env
DJANGO_ENV=development
SECRET_KEY=your-super-secret-key-here-change-this-in-production
DB_NAME=tcms_db
DB_USER=tcms_user
DB_PASSWORD=tcms_password
DB_HOST=localhost
DB_PORT=3306
REDIS_URL=redis://127.0.0.1:6379/1
CELERY_BROKER_URL=redis://127.0.0.1:6379/0
CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/0
FRONTEND_URL=http://localhost:5173
```

### 4. 数据库迁移
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. 创建超级用户
```bash
python manage.py createsuperuser
```

### 6. 启动后端服务
```bash
# 启动Django开发服务器
python manage.py runserver

# 启动Celery Worker (新终端)
celery -A tcms worker -l info

# 启动Celery Beat (可选，用于定时任务)
celery -A tcms beat -l info
```

后端API地址：`http://localhost:8000`

## 前端启动

### 1. 安装前端依赖
```bash
cd ../frontend

# 安装依赖
npm install
# 或使用 yarn
yarn install
```

### 2. 启动前端服务
```bash
# 启动开发服务器
npm run dev

# 构建生产版本
npm run build

# 预览生产版本
npm run preview
```

前端应用地址：`http://localhost:5173`

## 验证安装

### 1. 访问Swagger API文档
```
http://localhost:8000/api/docs/
```

### 2. 访问Django Admin
```
http://localhost:8000/admin/
```

### 3. 访问前端应用
```
http://localhost:5173
```

## 默认账号

使用创建的超级用户账号登录：
- 用户名：admin
- 密码：您设置的密码

## 常见问题

### 1. MySQL连接问题
```bash
# 检查MySQL服务状态
sudo systemctl status mysql

# 启动MySQL服务
sudo systemctl start mysql
```

### 2. Redis连接问题
```bash
# 检查Redis服务状态
sudo systemctl status redis

# 启动Redis服务
sudo systemctl start redis
```

### 3. 端口占用问题
```bash
# 检查端口占用
# Linux/Mac
lsof -i :8000
lsof -i :5173

# Windows
netstat -ano | findstr :8000
netstat -ano | findstr :5173
```

### 4. Python包安装失败
```bash
# 更新pip
pip install --upgrade pip

# 安装编译依赖（Ubuntu/Debian）
sudo apt install build-essential python3-dev

# 安装MySQL开发库
sudo apt install libmysqlclient-dev
```

### 5. Node.js模块安装失败
```bash
# 清理缓存
npm cache clean --force

# 重新安装
npm install
```

## 开发工具推荐

### VS Code 插件
- Python
- Django
- Vue - Official
- ESLint
- Prettier
- Auto Rename Tag
- Bracket Pair Colorizer

### 数据库工具
- MySQL Workbench
- DBeaver
- Navicat

### API测试工具
- Postman
- Insomnia
- Thunder Client (VS Code插件)

## 下一步

1. 配置开发环境
2. 熟悉代码结构
3. 阅读API文档
4. 开始功能开发

## 获取帮助

- 查看项目文档：`docs/`
- 提交Issue到GitHub
- 联系开发团队

## 生产部署

生产环境部署请参考：
- Docker部署：`docker/`
- 部署文档：`docs/deployment.md`
