# TCMS - Training & Competency Management System
# 制造业新工厂员工培训与岗位能力管理系统

## 项目概述

TCMS是一个专为制造业新工厂设计的综合性员工培训与岗位能力管理系统。系统采用现代化的技术架构，提供完整的培训生命周期管理、能力评估、考试认证和合规审计功能。

## 核心功能

### 1. 用户与权限管理
- 用户认证与授权（JWT）
- 角色权限控制
- 用户个人中心
- 密码管理

### 2. 组织与岗位管理
- 组织架构管理（部门、岗位）
- 岗位能力要求定义
- 岗位资质管理
- 职级体系管理

### 3. 培训课程管理
- 课程资料管理（多格式支持）
- 培训计划制定
- 培训记录跟踪
- 课程反馈评价

### 4. 考试与题库管理
- 题库管理（多种题型）
- 在线考试系统
- 自动评分
- 成绩管理

### 5. 能力评估与认证
- 能力矩阵定义
- 能力评估
- 证书管理
- 岗位资质认证

### 6. 报表与审计
- 多维度统计报表
- PDF/Excel导出
- 审计日志
- 合规性检查

### 7. 多语言支持
- 中英文国际化
- 动态语言切换

## 技术架构

### 后端技术栈
- **Django 4.2+**: Python Web框架
- **Django REST Framework 3.14+**: REST API框架
- **Django JWT**: JWT认证
- **MySQL 8.0**: 关系型数据库
- **Redis**: 缓存和会话存储
- **Celery**: 异步任务队列

### 前端技术栈
- **Vue 3.3+**: 渐进式JavaScript框架
- **Element Plus**: Vue 3组件库
- **Vue Router 4**: 路由管理
- **Pinia**: 状态管理
- **Axios**: HTTP客户端
- **ECharts**: 数据可视化
- **Vue i18n**: 国际化

### 开发工具
- **Vite**: 前端构建工具
- **ESLint**: 代码规范检查
- **Prettier**: 代码格式化
- **Docker**: 容器化部署

## 项目结构

```
tcms/
├── backend/                          # Django 后端项目
│   ├── apps/
│   │   ├── accounts/                 # 用户账户管理
│   │   ├── organization/             # 组织与岗位管理
│   │   ├── training/                 # 培训课程管理
│   │   ├── examination/              # 考试与题库管理
│   │   ├── competency/               # 能力评估与认证
│   │   ├── reporting/                # 报表管理
│   │   └── common/                   # 公共组件
│   ├── tcms/
│   │   ├── settings/                 # 配置文件
│   │   └── ...
│   ├── manage.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/                         # Vue 3 前端项目
│   ├── src/
│   │   ├── views/                    # 页面组件
│   │   ├── components/               # 公共组件
│   │   ├── router/                   # 路由配置
│   │   ├── store/                    # 状态管理
│   │   ├── api/                      # API服务
│   │   ├── utils/                    # 工具函数
│   │   ├── locales/                  # 国际化语言文件
│   │   └── assets/                   # 静态资源
│   ├── package.json
│   ├── vite.config.js
│   └── index.html
│
├── docs/                            # 项目文档
├── docker/                          # Docker配置
└── README.md
```

## 快速开始

### 环境要求
- Python 3.8+
- Node.js 16+
- MySQL 8.0+
- Redis 6+

### 后端启动

1. 创建虚拟环境
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows
```

2. 安装依赖
```bash
pip install -r requirements.txt
```

3. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，配置数据库等信息
```

4. 数据库迁移
```bash
python manage.py makemigrations
python manage.py migrate
```

5. 创建超级用户
```bash
python manage.py createsuperuser
```

6. 启动开发服务器
```bash
python manage.py runserver
```

### 前端启动

1. 安装依赖
```bash
cd frontend
npm install
```

2. 启动开发服务器
```bash
npm run dev
```

3. 访问应用
```
http://localhost:5173
```

## 数据库设计

系统采用模块化设计，主要数据模型包括：

### 用户与权限
- **User**: 扩展用户模型，包含员工工号、部门、岗位等信息
- **Role**: 角色模型，用于权限控制

### 组织管理
- **Department**: 部门模型，支持多级部门结构
- **Position**: 岗位模型，定义岗位级别和要求
- **PositionCompetencyRequirement**: 岗位能力要求

### 培训管理
- **Course**: 课程模型
- **CourseMaterial**: 课程资料
- **TrainingPlan**: 培训计划
- **TrainingRecord**: 培训记录

### 考试管理
- **QuestionBank**: 题库
- **Question**: 题目
- **Exam**: 考试
- **ExamResult**: 考试成绩

### 能力管理
- **Competency**: 能力模型
- **CompetencyAssessment**: 能力评估
- **Certificate**: 证书
- **PositionQualification**: 岗位资质

### 报表与审计
- **AuditLog**: 审计日志
- **ReportTemplate**: 报表模板
- **GeneratedReport**: 生成的报表

## API设计

系统采用RESTful API设计，主要API模块：

### 认证API
- POST /api/auth/login/ - 登录
- POST /api/auth/logout/ - 登出
- POST /api/auth/token/refresh/ - 刷新Token

### 用户管理API
- GET /api/users/ - 获取用户列表
- POST /api/users/ - 创建用户
- GET /api/users/{id}/ - 获取用户详情
- PUT /api/users/{id}/ - 更新用户
- DELETE /api/users/{id}/ - 删除用户

### 组织管理API
- GET /api/organization/departments/ - 获取部门列表
- POST /api/organization/departments/ - 创建部门
- GET /api/organization/positions/ - 获取岗位列表
- POST /api/organization/positions/ - 创建岗位

### 培训管理API
- GET /api/training/courses/ - 获取课程列表
- POST /api/training/courses/ - 创建课程
- GET /api/training/plans/ - 获取培训计划列表
- GET /api/training/records/ - 获取培训记录

### 考试管理API
- GET /api/examination/exams/ - 获取考试列表
- POST /api/examination/exams/ - 创建考试
- GET /api/examination/exam-results/ - 获取考试成绩

### 能力管理API
- GET /api/competency/competencies/ - 获取能力列表
- GET /api/competency/certificates/ - 获取证书列表

## 权限设计

系统采用基于角色的权限控制（RBAC），主要角色包括：

### 系统管理员 (SYSTEM_ADMIN)
- 完全访问权限
- 用户管理
- 系统配置

### HR经理 (HR_MANAGER)
- 员工管理
- 组织管理
- 培训计划审批

### 培训经理 (TRAINING_MANAGER)
- 课程管理
- 培训计划管理
- 培训记录管理

### 部门经理 (DEPARTMENT_MANAGER)
- 部门员工管理
- 部门培训计划
- 能力评估

### 讲师 (INSTRUCTOR)
- 课程创建
- 培训执行
- 成绩评定

### 普通员工 (EMPLOYEE)
- 查看培训计划
- 参加培训
- 参加考试

## 国际化

系统支持中英文切换，国际化文件位于：
- `frontend/src/locales/zh-CN.js` - 中文语言包
- `frontend/src/locales/en-US.js` - 英文语言包

## 部署说明

### 开发环境
1. 启动后端服务：`python manage.py runserver`
2. 启动前端服务：`npm run dev`
3. 启动Redis：`redis-server`
4. 启动Celery：`celery -A tcms worker -l info`

### 生产环境
1. 使用Docker Compose部署
2. 配置Nginx反向代理
3. 配置HTTPS证书
4. 配置数据库备份

## 开发计划

### 第一阶段 - 核心功能 (已完成)
- [x] 系统架构设计
- [x] 数据库设计
- [x] 用户认证与权限管理
- [x] 基础API开发
- [x] 前端框架搭建
- [x] 基础页面开发

### 第二阶段 - 业务功能 (进行中)
- [ ] 组织管理完整功能
- [ ] 培训课程管理
- [ ] 考试系统开发
- [ ] 能力评估模块

### 第三阶段 - 高级功能
- [ ] 报表系统
- [ ] 数据分析
- [ ] 移动端适配
- [ ] 第三方系统集成

## 贡献指南

1. Fork项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建Pull Request

## 许可证

本项目采用MIT许可证

## 联系方式

- 项目地址：[TCMS GitHub](https://github.com/your-org/tcms)
- 技术支持：support@tcms.com

## 更新日志

### v1.0.0 (2024-01-15)
- 初始版本发布
- 完成系统架构设计
- 实现核心功能模块
- 支持中英文国际化

---

**注意**: 这是一个完整的制造业培训与能力管理系统项目，包含了后端Django API和前端Vue 3应用的全部代码结构。项目采用模块化设计，代码结构清晰，符合企业级应用开发标准。
