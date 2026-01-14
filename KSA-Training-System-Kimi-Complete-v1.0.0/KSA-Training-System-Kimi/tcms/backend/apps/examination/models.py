from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator


class QuestionBank(models.Model):
    """题库"""
    
    name = models.CharField(
        max_length=100,
        verbose_name=_('题库名称')
    )
    
    code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_('题库编码')
    )
    
    description = models.TextField(
        blank=True,
        verbose_name=_('题库描述')
    )
    
    category = models.CharField(
        max_length=50,
        verbose_name=_('题库分类')
    )
    
    question_count = models.IntegerField(
        default=0,
        verbose_name=_('题目数量')
    )
    
    total_score = models.FloatField(
        default=0,
        verbose_name=_('总分值')
    )
    
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        verbose_name=_('创建人'),
        related_name='created_question_banks'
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
        verbose_name = _('题库')
        verbose_name_plural = _('题库')
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.name}"

    def update_stats(self):
        """更新统计信息"""
        from .models import Question
        self.question_count = Question.objects.filter(question_bank=self, is_active=True).count()
        self.total_score = Question.objects.filter(question_bank=self, is_active=True).aggregate(
            total=models.Sum('score')
        )['total'] or 0
        self.save(update_fields=['question_count', 'total_score'])


class Question(models.Model):
    """题目"""
    
    QUESTION_TYPE_CHOICES = [
        ('single_choice', _('单选题')),
        ('multiple_choice', _('多选题')),
        ('true_false', _('判断题')),
        ('fill_blank', _('填空题')),
        ('short_answer', _('简答题')),
        ('essay', _('问答题')),
    ]
    
    DIFFICULTY_CHOICES = [
        (1, _('简单')),
        (2, _('中等')),
        (3, _('困难')),
    ]
    
    question_bank = models.ForeignKey(
        QuestionBank,
        on_delete=models.CASCADE,
        verbose_name=_('所属题库'),
        related_name='questions'
    )
    
    question_type = models.CharField(
        max_length=20,
        choices=QUESTION_TYPE_CHOICES,
        verbose_name=_('题型')
    )
    
    content = models.TextField(
        verbose_name=_('题目内容')
    )
    
    options = models.JSONField(
        default=dict,
        verbose_name=_('选项'),
        help_text=_('JSON格式，例如：{"A": "选项A", "B": "选项B"}')
    )
    
    correct_answer = models.TextField(
        verbose_name=_('正确答案')
    )
    
    explanation = models.TextField(
        blank=True,
        verbose_name=_('答案解析')
    )
    
    difficulty = models.IntegerField(
        choices=DIFFICULTY_CHOICES,
        default=2,
        verbose_name=_('难度')
    )
    
    score = models.FloatField(
        default=1,
        verbose_name=_('分值'),
        validators=[MinValueValidator(0)]
    )
    
    knowledge_point = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('知识点')
    )
    
    tags = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('标签')
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('是否启用')
    )
    
    usage_count = models.IntegerField(
        default=0,
        verbose_name=_('使用次数')
    )
    
    correct_count = models.IntegerField(
        default=0,
        verbose_name=_('正确次数')
    )
    
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        verbose_name=_('创建人'),
        related_name='created_questions'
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
        verbose_name = _('题目')
        verbose_name_plural = _('题目')
        ordering = ['question_bank', '-created_at']

    def __str__(self):
        return f"{self.question_bank.name} - {self.get_question_type_display()}"

    @property
    def correct_rate(self):
        """正确率"""
        if self.usage_count > 0:
            return (self.correct_count / self.usage_count) * 100
        return 0


class Exam(models.Model):
    """考试"""
    
    EXAM_TYPE_CHOICES = [
        ('practice', _('练习模式')),
        ('formal', _('正式考试')),
        ('makeup', _('补考')),
    ]
    
    STATUS_CHOICES = [
        ('draft', _('草稿')),
        ('published', _('已发布')),
        ('in_progress', _('进行中')),
        ('completed', _('已结束')),
    ]
    
    title = models.CharField(
        max_length=200,
        verbose_name=_('考试标题')
    )
    
    code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_('考试编码')
    )
    
    description = models.TextField(
        blank=True,
        verbose_name=_('考试描述')
    )
    
    course = models.ForeignKey(
        'training.Course',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('关联课程'),
        related_name='exams'
    )
    
    question_bank = models.ForeignKey(
        QuestionBank,
        on_delete=models.CASCADE,
        verbose_name=_('题库'),
        related_name='exams'
    )
    
    exam_type = models.CharField(
        max_length=20,
        choices=EXAM_TYPE_CHOICES,
        default='formal',
        verbose_name=_('考试类型')
    )
    
    total_questions = models.IntegerField(
        default=0,
        verbose_name=_('题目总数')
    )
    
    total_score = models.FloatField(
        default=100,
        verbose_name=_('总分')
    )
    
    passing_score = models.FloatField(
        default=60,
        verbose_name=_('及格分数')
    )
    
    time_limit = models.IntegerField(
        help_text=_('分钟'),
        verbose_name=_('考试时长')
    )
    
    max_attempts = models.IntegerField(
        default=1,
        verbose_name=_('最大尝试次数')
    )
    
    start_time = models.DateTimeField(
        verbose_name=_('开始时间')
    )
    
    end_time = models.DateTimeField(
        verbose_name=_('结束时间')
    )
    
    show_result = models.BooleanField(
        default=True,
        verbose_name=_('显示成绩')
    )
    
    show_answer = models.BooleanField(
        default=False,
        verbose_name=_('显示答案')
    )
    
    random_order = models.BooleanField(
        default=True,
        verbose_name=_('随机顺序')
    )
    
    shuffle_options = models.BooleanField(
        default=False,
        verbose_name=_('选项乱序')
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
        verbose_name=_('创建人'),
        related_name='created_exams'
    )
    
    participants = models.ManyToManyField(
        'accounts.User',
        blank=True,
        verbose_name=_('参与人员'),
        related_name='exams'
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
        verbose_name = _('考试')
        verbose_name_plural = _('考试')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.code} - {self.title}"

    def generate_questions(self):
        """生成考试题目"""
        # 这里可以实现从题库随机选题的逻辑
        pass


class ExamQuestion(models.Model):
    """考试题目关联"""
    
    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        verbose_name=_('考试'),
        related_name='exam_questions'
    )
    
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        verbose_name=_('题目')
    )
    
    sort_order = models.IntegerField(
        default=0,
        verbose_name=_('排序')
    )
    
    score = models.FloatField(
        verbose_name=_('分值')
    )

    class Meta:
        verbose_name = _('考试题目')
        verbose_name_plural = _('考试题目')
        ordering = ['sort_order']

    def __str__(self):
        return f"{self.exam.title} - {self.question.content[:50]}"


class ExamResult(models.Model):
    """考试成绩"""
    
    STATUS_CHOICES = [
        ('in_progress', _('进行中')),
        ('completed', _('已完成')),
        ('abandoned', _('已放弃')),
        ('cheating', _('作弊')),
        ('timeout', _('超时')),
    ]
    
    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        verbose_name=_('考试'),
        related_name='results'
    )
    
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        verbose_name=_('考生'),
        related_name='exam_results'
    )
    
    score = models.FloatField(
        null=True,
        blank=True,
        verbose_name=_('得分')
    )
    
    correct_count = models.IntegerField(
        default=0,
        verbose_name=_('正确题数')
    )
    
    wrong_count = models.IntegerField(
        default=0,
        verbose_name=_('错误题数')
    )
    
    unanswered_count = models.IntegerField(
        default=0,
        verbose_name=_('未答题数')
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='in_progress',
        verbose_name=_('状态')
    )
    
    start_time = models.DateTimeField(
        verbose_name=_('开始时间')
    )
    
    end_time = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('结束时间')
    )
    
    duration = models.IntegerField(
        null=True,
        blank=True,
        verbose_name=_('用时(秒)')
    )
    
    answers = models.JSONField(
        default=dict,
        verbose_name=_('答案详情'),
        help_text=_('{question_id: answer}')
    )
    
    is_passed = models.BooleanField(
        default=False,
        verbose_name=_('是否通过')
    )
    
    certificate = models.ForeignKey(
        'competency.Certificate',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('获得证书')
    )
    
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name=_('IP地址')
    )
    
    user_agent = models.TextField(
        blank=True,
        verbose_name=_('用户代理')
    )
    
    cheating_detected = models.BooleanField(
        default=False,
        verbose_name=_('检测到作弊')
    )
    
    cheating_reason = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('作弊原因')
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
        verbose_name = _('考试成绩')
        verbose_name_plural = _('考试成绩')
        unique_together = ['exam', 'user']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.exam.title} - {self.score}分"

    def calculate_score(self):
        """计算成绩"""
        # 实现成绩计算逻辑
        pass

    def save(self, *args, **kwargs):
        # 自动计算是否通过
        if self.score is not None and self.exam:
            self.is_passed = self.score >= self.exam.passing_score
        super().save(*args, **kwargs)
