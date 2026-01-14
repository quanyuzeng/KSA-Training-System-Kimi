# TCMS 数据库设计

## 数据库模型设计

### 1. 用户与权限模型

#### User 模型 (扩展Django默认用户)
```python
class User(AbstractUser):
    """扩展用户模型"""
    employee_id = models.CharField(max_length=50, unique=True, verbose_name='员工工号')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, verbose_name='部门')
    position = models.ForeignKey(Position, on_delete=models.SET_NULL, null=True, verbose_name='岗位')
    phone = models.CharField(max_length=20, blank=True, verbose_name='联系电话')
    avatar = models.ImageField(upload_to='avatars/', blank=True, verbose_name='头像')
    language = models.CharField(max_length=10, choices=[('zh-CN', '中文'), ('en-US', 'English')], default='zh-CN', verbose_name='语言')
    is_approved = models.BooleanField(default=False, verbose_name='已批准')
    approved_by = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='批准人')
    approved_date = models.DateTimeField(null=True, blank=True, verbose_name='批准时间')
```

#### Role 模型
```python
class Role(models.Model):
    """角色模型"""
    name = models.CharField(max_length=50, verbose_name='角色名称')
    code = models.CharField(max_length=50, unique=True, verbose_name='角色编码')
    description = models.TextField(blank=True, verbose_name='角色描述')
    permissions = models.ManyToManyField(Permission, blank=True, verbose_name='权限')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
```

### 2. 组织与岗位模型

#### Department 模型
```python
class Department(models.Model):
    """部门模型"""
    name = models.CharField(max_length=100, verbose_name='部门名称')
    code = models.CharField(max_length=50, unique=True, verbose_name='部门编码')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, verbose_name='上级部门')
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='部门经理')
    description = models.TextField(blank=True, verbose_name='部门描述')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
```

#### Position 模型
```python
class Position(models.Model):
    """岗位模型"""
    name = models.CharField(max_length=100, verbose_name='岗位名称')
    code = models.CharField(max_length=50, unique=True, verbose_name='岗位编码')
    department = models.ForeignKey(Department, on_delete=models.CASCADE, verbose_name='所属部门')
    level = models.IntegerField(choices=[(1, '初级'), (2, '中级'), (3, '高级'), (4, '专家')], verbose_name='岗位级别')
    description = models.TextField(blank=True, verbose_name='岗位描述')
    required_competencies = models.ManyToManyField('competency.Competency', through='PositionCompetencyRequirement', verbose_name='所需能力')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
```

#### PositionCompetencyRequirement 模型
```python
class PositionCompetencyRequirement(models.Model):
    """岗位能力要求"""
    position = models.ForeignKey(Position, on_delete=models.CASCADE, verbose_name='岗位')
    competency = models.ForeignKey('competency.Competency', on_delete=models.CASCADE, verbose_name='能力')
    required_level = models.IntegerField(choices=[(1, '了解'), (2, '掌握'), (3, '精通'), (4, '专家')], verbose_name='要求级别')
    is_mandatory = models.BooleanField(default=True, verbose_name='是否强制要求')
    validity_period = models.IntegerField(default=365, verbose_name='有效期(天)')
```

### 3. 培训课程模型

#### Course 模型
```python
class Course(models.Model):
    """课程模型"""
    title = models.CharField(max_length=200, verbose_name='课程标题')
    code = models.CharField(max_length=50, unique=True, verbose_name='课程编码')
    description = models.TextField(verbose_name='课程描述')
    category = models.ForeignKey(CourseCategory, on_delete=models.CASCADE, verbose_name='课程分类')
    course_type = models.CharField(max_length=20, choices=[
        ('online', '在线课程'),
        ('offline', '线下培训'),
        ('mixed', '混合式')
    ], default='online', verbose_name='课程类型')
    duration = models.IntegerField(help_text='课时(分钟)', verbose_name='课程时长')
    credit = models.FloatField(default=0, verbose_name='学分')
    passing_score = models.FloatField(default=60, verbose_name='及格分数')
    instructor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name='讲师')
    target_positions = models.ManyToManyField(Position, blank=True, verbose_name='目标岗位')
    prerequisites = models.ManyToManyField('self', blank=True, symmetrical=False, verbose_name='前置课程')
    tags = models.CharField(max_length=200, blank=True, verbose_name='标签')
    status = models.CharField(max_length=20, choices=[
        ('draft', '草稿'),
        ('published', '已发布'),
        ('archived', '已归档')
    ], default='draft', verbose_name='状态')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
```

#### CourseMaterial 模型
```python
class CourseMaterial(models.Model):
    """课程资料"""
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name='课程')
    title = models.CharField(max_length=200, verbose_name='资料标题')
    material_type = models.CharField(max_length=20, choices=[
        ('video', '视频'),
        ('document', '文档'),
        ('pdf', 'PDF'),
        ('ppt', 'PPT'),
        ('image', '图片'),
        ('other', '其他')
    ], verbose_name='资料类型')
    file = models.FileField(upload_to='course_materials/', verbose_name='文件')
    version = models.CharField(max_length=20, default='1.0', verbose_name='版本')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    upload_date = models.DateTimeField(auto_now_add=True, verbose_name='上传时间')
```

#### TrainingPlan 模型
```python
class TrainingPlan(models.Model):
    """培训计划"""
    title = models.CharField(max_length=200, verbose_name='计划标题')
    code = models.CharField(max_length=50, unique=True, verbose_name='计划编码')
    description = models.TextField(blank=True, verbose_name='计划描述')
    plan_type = models.CharField(max_length=20, choices=[
        ('individual', '个人计划'),
        ('department', '部门计划'),
        ('position', '岗位计划'),
        ('company', '公司计划')
    ], verbose_name='计划类型')
    target_users = models.ManyToManyField(User, blank=True, verbose_name='培训人员')
    target_department = models.ForeignKey(Department, on_delete=models.CASCADE, null=True, blank=True, verbose_name='目标部门')
    target_position = models.ForeignKey(Position, on_delete=models.CASCADE, null=True, blank=True, verbose_name='目标岗位')
    start_date = models.DateField(verbose_name='开始日期')
    end_date = models.DateField(verbose_name='结束日期')
    courses = models.ManyToManyField(Course, through='TrainingPlanCourse', verbose_name='培训课程')
    status = models.CharField(max_length=20, choices=[
        ('draft', '草稿'),
        ('approved', '已批准'),
        ('in_progress', '进行中'),
        ('completed', '已完成'),
        ('cancelled', '已取消')
    ], default='draft', verbose_name='状态')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_plans', verbose_name='创建人')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_plans', verbose_name='批准人')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
```

#### TrainingRecord 模型
```python
class TrainingRecord(models.Model):
    """培训记录"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='员工')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name='课程')
    training_plan = models.ForeignKey(TrainingPlan, on_delete=models.CASCADE, null=True, blank=True, verbose_name='培训计划')
    status = models.CharField(max_length=20, choices=[
        ('not_started', '未开始'),
        ('in_progress', '进行中'),
        ('completed', '已完成'),
        ('failed', '不合格')
    ], default='not_started', verbose_name='培训状态')
    progress = models.FloatField(default=0, verbose_name='学习进度')
    start_date = models.DateTimeField(null=True, blank=True, verbose_name='开始时间')
    complete_date = models.DateTimeField(null=True, blank=True, verbose_name='完成时间')
    score = models.FloatField(null=True, blank=True, verbose_name='培训成绩')
    certificate = models.ForeignKey('competency.Certificate', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='获得证书')
    evaluator = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='evaluated_records', verbose_name='评估人')
    evaluation_date = models.DateTimeField(null=True, blank=True, verbose_name='评估时间')
    notes = models.TextField(blank=True, verbose_name='备注')
```

### 4. 考试与题库模型

#### QuestionBank 模型
```python
class QuestionBank(models.Model):
    """题库"""
    name = models.CharField(max_length=100, verbose_name='题库名称')
    code = models.CharField(max_length=50, unique=True, verbose_name='题库编码')
    description = models.TextField(blank=True, verbose_name='题库描述')
    category = models.CharField(max_length=50, verbose_name='题库分类')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='创建人')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
```

#### Question 模型
```python
class Question(models.Model):
    """题目"""
    question_bank = models.ForeignKey(QuestionBank, on_delete=models.CASCADE, verbose_name='所属题库')
    question_type = models.CharField(max_length=20, choices=[
        ('single_choice', '单选题'),
        ('multiple_choice', '多选题'),
        ('true_false', '判断题'),
        ('fill_blank', '填空题'),
        ('short_answer', '简答题'),
        ('essay', '问答题')
    ], verbose_name='题型')
    content = models.TextField(verbose_name='题目内容')
    options = models.JSONField(default=dict, verbose_name='选项')  # {A: '选项A', B: '选项B'}
    correct_answer = models.TextField(verbose_name='正确答案')
    explanation = models.TextField(blank=True, verbose_name='答案解析')
    difficulty = models.IntegerField(choices=[(1, '简单'), (2, '中等'), (3, '困难')], default=2, verbose_name='难度')
    score = models.FloatField(default=1, verbose_name='分值')
    knowledge_point = models.CharField(max_length=200, blank=True, verbose_name='知识点')
    tags = models.CharField(max_length=200, blank=True, verbose_name='标签')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
```

#### Exam 模型
```python
class Exam(models.Model):
    """考试"""
    title = models.CharField(max_length=200, verbose_name='考试标题')
    code = models.CharField(max_length=50, unique=True, verbose_name='考试编码')
    description = models.TextField(blank=True, verbose_name='考试描述')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, null=True, blank=True, verbose_name='关联课程')
    question_bank = models.ForeignKey(QuestionBank, on_delete=models.CASCADE, verbose_name='题库')
    exam_type = models.CharField(max_length=20, choices=[
        ('practice', '练习模式'),
        ('formal', '正式考试'),
        ('makeup', '补考')
    ], default='formal', verbose_name='考试类型')
    total_questions = models.IntegerField(default=0, verbose_name='题目总数')
    total_score = models.FloatField(default=100, verbose_name='总分')
    passing_score = models.FloatField(default=60, verbose_name='及格分数')
    time_limit = models.IntegerField(help_text='分钟', verbose_name='考试时长')
    max_attempts = models.IntegerField(default=1, verbose_name='最大尝试次数')
    start_time = models.DateTimeField(verbose_name='开始时间')
    end_time = models.DateTimeField(verbose_name='结束时间')
    show_result = models.BooleanField(default=True, verbose_name='显示成绩')
    show_answer = models.BooleanField(default=False, verbose_name='显示答案')
    random_order = models.BooleanField(default=True, verbose_name='随机顺序')
    status = models.CharField(max_length=20, choices=[
        ('draft', '草稿'),
        ('published', '已发布'),
        ('in_progress', '进行中'),
        ('completed', '已结束')
    ], default='draft', verbose_name='状态')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='创建人')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
```

#### ExamResult 模型
```python
class ExamResult(models.Model):
    """考试成绩"""
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, verbose_name='考试')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='考生')
    score = models.FloatField(verbose_name='得分')
    correct_count = models.IntegerField(default=0, verbose_name='正确题数')
    wrong_count = models.IntegerField(default=0, verbose_name='错误题数')
    status = models.CharField(max_length=20, choices=[
        ('in_progress', '进行中'),
        ('completed', '已完成'),
        ('abandoned', '已放弃'),
        ('cheating', '作弊')
    ], default='in_progress', verbose_name='状态')
    start_time = models.DateTimeField(verbose_name='开始时间')
    end_time = models.DateTimeField(null=True, blank=True, verbose_name='结束时间')
    duration = models.IntegerField(null=True, blank=True, verbose_name='用时(秒)')
    answers = models.JSONField(default=dict, verbose_name='答案详情')  # {question_id: answer}
    is_passed = models.BooleanField(default=False, verbose_name='是否通过')
    certificate = models.ForeignKey('competency.Certificate', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='获得证书')
```

### 5. 能力评估与认证模型

#### Competency 模型
```python
class Competency(models.Model):
    """能力模型"""
    name = models.CharField(max_length=100, verbose_name='能力名称')
    code = models.CharField(max_length=50, unique=True, verbose_name='能力编码')
    description = models.TextField(blank=True, verbose_name='能力描述')
    category = models.CharField(max_length=50, verbose_name='能力类别')
    level_definitions = models.JSONField(default=dict, verbose_name='级别定义')  # {1: '了解', 2: '掌握'}
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
```

#### CompetencyAssessment 模型
```python
class CompetencyAssessment(models.Model):
    """能力评估"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='员工')
    competency = models.ForeignKey(Competency, on_delete=models.CASCADE, verbose_name='能力')
    assessed_level = models.IntegerField(choices=[(1, '了解'), (2, '掌握'), (3, '精通'), (4, '专家')], verbose_name='评估级别')
    assessment_method = models.CharField(max_length=20, choices=[
        ('exam', '考试'),
        ('training', '培训'),
        ('performance', '绩效'),
        ('supervisor', '主管评估'),
        ('self', '自评')
    ], verbose_name='评估方式')
    assessor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assessments_made', verbose_name='评估人')
    assessment_date = models.DateField(verbose_name='评估日期')
    expiry_date = models.DateField(null=True, blank=True, verbose_name='到期日期')
    evidence = models.TextField(blank=True, verbose_name='评估依据')
    notes = models.TextField(blank=True, verbose_name='备注')
```

#### Certificate 模型
```python
class Certificate(models.Model):
    """证书模型"""
    certificate_no = models.CharField(max_length=100, unique=True, verbose_name='证书编号')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='持有人')
    certificate_type = models.CharField(max_length=50, choices=[
        ('course', '课程证书'),
        ('exam', '考试证书'),
        ('competency', '能力证书'),
        ('qualification', '资格证书')
    ], verbose_name='证书类型')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, null=True, blank=True, verbose_name='关联课程')
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, null=True, blank=True, verbose_name='关联考试')
    competency = models.ForeignKey(Competency, on_delete=models.CASCADE, null=True, blank=True, verbose_name='关联能力')
    issue_date = models.DateField(verbose_name='颁发日期')
    expiry_date = models.DateField(null=True, blank=True, verbose_name='到期日期')
    is_valid = models.BooleanField(default=True, verbose_name='是否有效')
    issued_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='issued_certificates', verbose_name='颁发人')
    pdf_file = models.FileField(upload_to='certificates/', blank=True, verbose_name='证书文件')
```

#### PositionQualification 模型
```python
class PositionQualification(models.Model):
    """岗位资质"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='员工')
    position = models.ForeignKey(Position, on_delete=models.CASCADE, verbose_name='岗位')
    is_qualified = models.BooleanField(default=False, verbose_name='是否合格')
    qualification_date = models.DateField(null=True, blank=True, verbose_name='资质获得日期')
    next_review_date = models.DateField(null=True, blank=True, verbose_name='下次评审日期')
    status = models.CharField(max_length=20, choices=[
        ('pending', '待评审'),
        ('qualified', '已合格'),
        ('expired', '已过期'),
        ('revoked', '已撤销')
    ], default='pending', verbose_name='状态')
    notes = models.TextField(blank=True, verbose_name='备注')
```

### 6. 报表与日志模型

#### AuditLog 模型
```python
class AuditLog(models.Model):
    """审计日志"""
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name='用户')
    action = models.CharField(max_length=100, verbose_name='操作')
    resource_type = models.CharField(max_length=50, verbose_name='资源类型')
    resource_id = models.CharField(max_length=100, blank=True, verbose_name='资源ID')
    details = models.JSONField(default=dict, verbose_name='详细信息')
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name='IP地址')
    user_agent = models.TextField(blank=True, verbose_name='用户代理')
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name='操作时间')
```

## 数据库关系图

```
User (员工)
├── Department (部门) - 多对一
├── Position (岗位) - 多对一
├── Role (角色) - 多对多
└── CompetencyAssessment (能力评估) - 一对多

Position (岗位)
├── Department (部门) - 多对一
├── PositionCompetencyRequirement (岗位能力要求) - 一对多
└── PositionQualification (岗位资质) - 一对多

Course (课程)
├── CourseMaterial (课程资料) - 一对多
├── TrainingPlan (培训计划) - 多对多
├── TrainingRecord (培训记录) - 一对多
└── Exam (考试) - 一对多

TrainingPlan (培训计划)
├── User (培训人员) - 多对多
└── TrainingPlanCourse (培训课程关联) - 一对多

QuestionBank (题库)
└── Question (题目) - 一对多

Exam (考试)
├── QuestionBank (题库) - 多对一
└── ExamResult (考试成绩) - 一对多

Competency (能力)
├── CompetencyAssessment (能力评估) - 一对多
├── PositionCompetencyRequirement (岗位能力要求) - 多对多
└── Certificate (证书) - 一对多

Certificate (证书)
└── User (持有人) - 多对一
```

## 索引设计

```sql
-- 用户相关索引
CREATE INDEX idx_user_employee_id ON accounts_user(employee_id);
CREATE INDEX idx_user_department ON accounts_user(department_id);
CREATE INDEX idx_user_position ON accounts_user(position_id);

-- 培训记录索引
CREATE INDEX idx_training_record_user ON training_trainingrecord(user_id);
CREATE INDEX idx_training_record_course ON training_trainingrecord(course_id);
CREATE INDEX idx_training_record_status ON training_trainingrecord(status);

-- 考试成绩索引
CREATE INDEX idx_exam_result_user ON examination_examresult(user_id);
CREATE INDEX idx_exam_result_exam ON examination_examresult(exam_id);

-- 能力评估索引
CREATE INDEX idx_competency_assessment_user ON competency_competencyassessment(user_id);
CREATE INDEX idx_competency_assessment_date ON competency_competencyassessment(assessment_date);

-- 审计日志索引
CREATE INDEX idx_audit_log_user ON reporting_auditlog(user_id);
CREATE INDEX idx_audit_log_timestamp ON reporting_auditlog(timestamp);
CREATE INDEX idx_audit_log_action ON reporting_auditlog(action);
```
