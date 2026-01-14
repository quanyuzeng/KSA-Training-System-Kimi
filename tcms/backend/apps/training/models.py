from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator


class CourseCategory(models.Model):
    """课程分类"""
    
    name = models.CharField(
        max_length=100,
        verbose_name=_('分类名称')
    )
    
    code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_('分类编码')
    )
    
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('上级分类'),
        related_name='children'
    )
    
    description = models.TextField(
        blank=True,
        verbose_name=_('分类描述')
    )
    
    icon = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_('图标')
    )
    
    sort_order = models.IntegerField(
        default=0,
        verbose_name=_('排序')
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('是否启用')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('更新时间')
    )

    class Meta:
        verbose_name = _('课程分类')
        verbose_name_plural = _('课程分类')
        ordering = ['sort_order', 'code']

    def __str__(self):
        if self.parent:
            return f"{self.parent.name} / {self.name}"
        return self.name


class Course(models.Model):
    """课程模型"""
    
    COURSE_TYPE_CHOICES = [
        ('online', _('在线课程')),
        ('offline', _('线下培训')),
        ('mixed', _('混合式')),
    ]
    
    STATUS_CHOICES = [
        ('draft', _('草稿')),
        ('published', _('已发布')),
        ('archived', _('已归档')),
    ]
    
    title = models.CharField(
        max_length=200,
        verbose_name=_('课程标题')
    )
    
    code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_('课程编码')
    )
    
    description = models.TextField(
        verbose_name=_('课程描述')
    )
    
    category = models.ForeignKey(
        CourseCategory,
        on_delete=models.CASCADE,
        verbose_name=_('课程分类'),
        related_name='courses'
    )
    
    course_type = models.CharField(
        max_length=20,
        choices=COURSE_TYPE_CHOICES,
        default='online',
        verbose_name=_('课程类型')
    )
    
    duration = models.IntegerField(
        help_text=_('课时(分钟)'),
        verbose_name=_('课程时长'),
        validators=[MinValueValidator(1)]
    )
    
    credit = models.FloatField(
        default=0,
        verbose_name=_('学分'),
        validators=[MinValueValidator(0)]
    )
    
    passing_score = models.FloatField(
        default=60,
        verbose_name=_('及格分数'),
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    
    instructor = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('讲师'),
        related_name='instructed_courses'
    )
    
    target_positions = models.ManyToManyField(
        'organization.Position',
        blank=True,
        verbose_name=_('目标岗位'),
        related_name='target_courses'
    )
    
    prerequisites = models.ManyToManyField(
        'self',
        blank=True,
        symmetrical=False,
        verbose_name=_('前置课程'),
        related_name='prerequisite_for'
    )
    
    tags = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('标签')
    )
    
    thumbnail = models.ImageField(
        upload_to='course_thumbnails/%Y/%m/',
        blank=True,
        verbose_name=_('课程封面')
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name=_('状态')
    )
    
    published_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('发布时间')
    )
    
    view_count = models.IntegerField(
        default=0,
        verbose_name=_('浏览次数')
    )
    
    enrollment_count = models.IntegerField(
        default=0,
        verbose_name=_('报名人数')
    )
    
    completion_count = models.IntegerField(
        default=0,
        verbose_name=_('完成人数')
    )
    
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='created_courses',
        verbose_name=_('创建人')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('更新时间')
    )

    class Meta:
        verbose_name = _('课程')
        verbose_name_plural = _('课程')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.code} - {self.title}"

    @property
    def completion_rate(self):
        """完成率"""
        if self.enrollment_count > 0:
            return (self.completion_count / self.enrollment_count) * 100
        return 0

    @property
    def avg_score(self):
        """平均成绩"""
        from apps.training.models import TrainingRecord
        records = TrainingRecord.objects.filter(course=self, score__isnull=False)
        if records.exists():
            return records.aggregate(models.Avg('score'))['score__avg']
        return None


class CourseMaterial(models.Model):
    """课程资料"""
    
    MATERIAL_TYPE_CHOICES = [
        ('video', _('视频')),
        ('document', _('文档')),
        ('pdf', 'PDF'),
        ('ppt', 'PPT'),
        ('image', _('图片')),
        ('audio', _('音频')),
        ('other', _('其他')),
    ]
    
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        verbose_name=_('课程'),
        related_name='materials'
    )
    
    title = models.CharField(
        max_length=200,
        verbose_name=_('资料标题')
    )
    
    description = models.TextField(
        blank=True,
        verbose_name=_('资料描述')
    )
    
    material_type = models.CharField(
        max_length=20,
        choices=MATERIAL_TYPE_CHOICES,
        verbose_name=_('资料类型')
    )
    
    file = models.FileField(
        upload_to='course_materials/%Y/%m/',
        verbose_name=_('文件')
    )
    
    file_size = models.BigIntegerField(
        null=True,
        blank=True,
        verbose_name=_('文件大小(字节)')
    )
    
    duration = models.IntegerField(
        null=True,
        blank=True,
        help_text=_('视频时长(秒)'),
        verbose_name=_('时长')
    )
    
    version = models.CharField(
        max_length=20,
        default='1.0',
        verbose_name=_('版本')
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('是否启用')
    )
    
    sort_order = models.IntegerField(
        default=0,
        verbose_name=_('排序')
    )
    
    download_count = models.IntegerField(
        default=0,
        verbose_name=_('下载次数')
    )
    
    view_count = models.IntegerField(
        default=0,
        verbose_name=_('浏览次数')
    )
    
    upload_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        verbose_name=_('上传人')
    )
    
    upload_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('上传时间')
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('更新时间')
    )

    class Meta:
        verbose_name = _('课程资料')
        verbose_name_plural = _('课程资料')
        ordering = ['course', 'sort_order']

    def __str__(self):
        return f"{self.course.title} - {self.title}"

    def save(self, *args, **kwargs):
        # 自动获取文件大小
        if self.file and not self.file_size:
            self.file_size = self.file.size
        super().save(*args, **kwargs)


class TrainingPlan(models.Model):
    """培训计划"""
    
    PLAN_TYPE_CHOICES = [
        ('individual', _('个人计划')),
        ('department', _('部门计划')),
        ('position', _('岗位计划')),
        ('company', _('公司计划')),
    ]
    
    STATUS_CHOICES = [
        ('draft', _('草稿')),
        ('approved', _('已批准')),
        ('in_progress', _('进行中')),
        ('completed', _('已完成')),
        ('cancelled', _('已取消')),
    ]
    
    title = models.CharField(
        max_length=200,
        verbose_name=_('计划标题')
    )
    
    code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_('计划编码')
    )
    
    description = models.TextField(
        blank=True,
        verbose_name=_('计划描述')
    )
    
    plan_type = models.CharField(
        max_length=20,
        choices=PLAN_TYPE_CHOICES,
        verbose_name=_('计划类型')
    )
    
    target_users = models.ManyToManyField(
        'accounts.User',
        blank=True,
        verbose_name=_('培训人员'),
        related_name='training_plans'
    )
    
    target_department = models.ForeignKey(
        'organization.Department',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('目标部门'),
        related_name='department_training_plans'
    )
    
    target_position = models.ForeignKey(
        'organization.Position',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('目标岗位'),
        related_name='position_training_plans'
    )
    
    start_date = models.DateField(
        verbose_name=_('开始日期')
    )
    
    end_date = models.DateField(
        verbose_name=_('结束日期')
    )
    
    courses = models.ManyToManyField(
        Course,
        through='TrainingPlanCourse',
        verbose_name=_('培训课程')
    )
    
    total_hours = models.FloatField(
        default=0,
        verbose_name=_('总课时')
    )
    
    total_courses = models.IntegerField(
        default=0,
        verbose_name=_('课程总数')
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name=_('状态')
    )
    
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='created_training_plans',
        verbose_name=_('创建人')
    )
    
    approved_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_training_plans',
        verbose_name=_('批准人')
    )
    
    approved_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('批准时间')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('更新时间')
    )

    class Meta:
        verbose_name = _('培训计划')
        verbose_name_plural = _('培训计划')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.code} - {self.title}"

    def save(self, *args, **kwargs):
        # 自动计算总课时和课程数
        if self.pk:
            self.total_hours = sum(
                course.duration for course in self.courses.all()
            ) / 60  # 转换为小时
            self.total_courses = self.courses.count()
        super().save(*args, **kwargs)


class TrainingPlanCourse(models.Model):
    """培训计划课程关联"""
    
    training_plan = models.ForeignKey(
        TrainingPlan,
        on_delete=models.CASCADE,
        verbose_name=_('培训计划')
    )
    
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        verbose_name=_('课程')
    )
    
    is_mandatory = models.BooleanField(
        default=True,
        verbose_name=_('是否必修')
    )
    
    sort_order = models.IntegerField(
        default=0,
        verbose_name=_('排序')
    )
    
    deadline_days = models.IntegerField(
        null=True,
        blank=True,
        help_text=_('从计划开始后的完成期限(天)'),
        verbose_name=_('完成期限')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )

    class Meta:
        verbose_name = _('培训计划课程')
        verbose_name_plural = _('培训计划课程')
        unique_together = ['training_plan', 'course']
        ordering = ['sort_order']

    def __str__(self):
        return f"{self.training_plan.title} - {self.course.title}"


class TrainingRecord(models.Model):
    """培训记录"""
    
    STATUS_CHOICES = [
        ('not_started', _('未开始')),
        ('in_progress', _('进行中')),
        ('completed', _('已完成')),
        ('failed', _('不合格')),
        ('expired', _('已过期')),
    ]
    
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        verbose_name=_('员工'),
        related_name='training_records'
    )
    
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        verbose_name=_('课程'),
        related_name='training_records'
    )
    
    training_plan = models.ForeignKey(
        TrainingPlan,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('培训计划'),
        related_name='training_records'
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='not_started',
        verbose_name=_('培训状态')
    )
    
    progress = models.FloatField(
        default=0,
        verbose_name=_('学习进度'),
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    
    start_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('开始时间')
    )
    
    complete_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('完成时间')
    )
    
    study_duration = models.IntegerField(
        default=0,
        help_text=_('分钟'),
        verbose_name=_('学习时长')
    )
    
    last_study_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('最后学习时间')
    )
    
    score = models.FloatField(
        null=True,
        blank=True,
        verbose_name=_('培训成绩')
    )
    
    certificate = models.ForeignKey(
        'competency.Certificate',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('获得证书')
    )
    
    evaluator = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='evaluated_training_records',
        verbose_name=_('评估人')
    )
    
    evaluation_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('评估时间')
    )
    
    notes = models.TextField(
        blank=True,
        verbose_name=_('备注')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('更新时间')
    )

    class Meta:
        verbose_name = _('培训记录')
        verbose_name_plural = _('培训记录')
        unique_together = ['user', 'course', 'training_plan']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.course.title}"

    @property
    def is_expired(self):
        """是否过期"""
        if self.complete_date and self.course.category.validity_period:
            from django.utils import timezone
            expiry_date = self.complete_date + timezone.timedelta(days=self.course.category.validity_period)
            return timezone.now() > expiry_date
        return False


class CourseFeedback(models.Model):
    """课程反馈"""
    
    training_record = models.OneToOneField(
        TrainingRecord,
        on_delete=models.CASCADE,
        verbose_name=_('培训记录'),
        related_name='feedback'
    )
    
    overall_rating = models.IntegerField(
        choices=[(i, f'{i}星') for i in range(1, 6)],
        verbose_name=_('总体评分')
    )
    
    content_rating = models.IntegerField(
        choices=[(i, f'{i}星') for i in range(1, 6)],
        verbose_name=_('内容评分')
    )
    
    instructor_rating = models.IntegerField(
        choices=[(i, f'{i}星') for i in range(1, 6)],
        verbose_name=_('讲师评分')
    )
    
    usefulness_rating = models.IntegerField(
        choices=[(i, f'{i}星') for i in range(1, 6)],
        verbose_name=_('实用性评分')
    )
    
    comments = models.TextField(
        blank=True,
        verbose_name=_('评论')
    )
    
    suggestions = models.TextField(
        blank=True,
        verbose_name=_('建议')
    )
    
    is_anonymous = models.BooleanField(
        default=False,
        verbose_name=_('匿名评价')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )

    class Meta:
        verbose_name = _('课程反馈')
        verbose_name_plural = _('课程反馈')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.training_record.course.title} - 评分{self.overall_rating}星"
