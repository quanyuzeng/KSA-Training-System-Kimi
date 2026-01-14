# Training & Competency Management System (TCMS)
# 制造业新工厂员工培训与岗位能力管理系统

## 项目目录结构

```
tcms/
├── backend/                          # Django 后端项目
│   ├── manage.py
│   ├── requirements.txt
│   ├── tcms/
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   ├── asgi.py
│   │   └── settings/
│   │       ├── __init__.py
│   │       ├── base.py
│   │       ├── development.py
│   │       ├── production.py
│   │       └── testing.py
│   ├── apps/
│   │   ├── __init__.py
│   │   ├── accounts/                 # 用户账户管理
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── views.py
│   │   │   ├── serializers.py
│   │   │   ├── permissions.py
│   │   │   ├── urls.py
│   │   │   └── migrations/
│   │   ├── organization/             # 组织与岗位管理
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── views.py
│   │   │   ├── serializers.py
│   │   │   ├── urls.py
│   │   │   └── migrations/
│   │   ├── training/                 # 培训课程管理
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── views.py
│   │   │   ├── serializers.py
│   │   │   ├── urls.py
│   │   │   └── migrations/
│   │   ├── examination/              # 考试与题库管理
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── views.py
│   │   │   ├── serializers.py
│   │   │   ├── urls.py
│   │   │   └── migrations/
│   │   ├── competency/               # 能力评估与认证
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── views.py
│   │   │   ├── serializers.py
│   │   │   ├── urls.py
│   │   │   └── migrations/
│   │   ├── reporting/                # 报表管理
│   │   │   ├── __init__.py
│   │   │   ├── models.py
│   │   │   ├── views.py
│   │   │   ├── serializers.py
│   │   │   ├── urls.py
│   │   │   ├── utils.py
│   │   │   └── migrations/
│   │   └── common/                   # 公共组件
│   │       ├── __init__.py
│   │       ├── models.py
│   │       ├── permissions.py
│   │       └── utils.py
│   ├── media/                        # 媒体文件
│   └── static/                       # 静态文件
│
├── frontend/                         # Vue 3 前端项目
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   ├── src/
│   │   ├── main.js
│   │   ├── App.vue
│   │   ├── router/
│   │   │   └── index.js
│   │   ├── store/
│   │   │   └── index.js
│   │   ├── api/
│   │   │   └── index.js
│   │   ├── components/
│   │   │   ├── common/
│   │   │   ├── layout/
│   │   │   └── modules/
│   │   ├── views/
│   │   │   ├── auth/
│   │   │   ├── dashboard/
│   │   │   ├── organization/
│   │   │   ├── training/
│   │   │   ├── examination/
│   │   │   ├── competency/
│   │   │   ├── reporting/
│   │   │   └── profile/
│   │   ├── utils/
│   │   ├── assets/
│   │   │   ├── css/
│   │   │   └── images/
│   │   └── locales/
│   │       ├── zh-CN.js
│   │       └── en-US.js
│   └── public/
│
├── docs/                            # 项目文档
│   ├── api/
│   ├── database/
│   └── user_manual/
│
└── docker/                          # Docker 配置
    ├── Dockerfile.backend
    ├── Dockerfile.frontend
    └── docker-compose.yml
```

## 核心模块说明

### 1. 用户与权限管理 (accounts)
- 用户认证与授权
- JWT Token 管理
- 角色权限控制
- 用户个人中心

### 2. 组织与岗位管理 (organization)
- 组织架构管理
- 岗位定义与层级
- 岗位能力要求
- 部门管理

### 3. 培训课程管理 (training)
- 课程资料管理
- 培训计划制定
- 培训记录跟踪
- 多格式资料支持

### 4. 考试与题库管理 (examination)
- 题库管理
- 在线考试
- 自动评分
- 成绩管理

### 5. 能力评估与认证 (competency)
- 能力矩阵
- 资质认证
- 合规性检查
- 岗位胜任力评估

### 6. 报表管理 (reporting)
- 培训统计报表
- 能力评估报告
- 合规性报告
- PDF/Excel 导出

## 技术栈

### 后端
- Django 4.2+
- Django REST Framework 3.14+
- Django CORS Headers
- Django JWT
- MySQL 8.0
- Redis (缓存)
- Celery (异步任务)

### 前端
- Vue 3.3+
- Element Plus
- Vue Router 4
- Pinia (状态管理)
- Axios
- Vue i18n
- ECharts (图表)

### 工具
- Vite
- ESLint
- Prettier
- Docker
- Git
