from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import RegexValidator


class Department(models.Model):
    """部门模型"""
    
    name = models.CharField(
        max_length=100, 
        verbose_name=_('部门名称')
    )
    
    code = models.CharField(
        max_length=50, 
        unique=True, 
        verbose_name=_('部门编码'),
        validators=[
            RegexValidator(
                regex='^[A-Z0-9_]+$',
                message=_('部门编码只能包含大写字母、数字和下划线')
            )
        ]
    )
    
    parent = models.ForeignKey(
        'self', 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        verbose_name=_('上级部门'),
        related_name='children'
    )
    
    manager = models.ForeignKey(
        'accounts.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        verbose_name=_('部门经理'),
        related_name='managed_departments'
    )
    
    description = models.TextField(
        blank=True, 
        verbose_name=_('部门描述')
    )
    
    is_active = models.BooleanField(
        default=True, 
        verbose_name=_('是否启用')
    )
    
    sort_order = models.IntegerField(
        default=0,
        verbose_name=_('排序')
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
        verbose_name = _('部门')
        verbose_name_plural = _('部门')
        ordering = ['sort_order', 'code']

    def __str__(self):
        if self.parent:
            return f"{self.parent.name} / {self.name}"
        return self.name

    @property
    def level(self):
        """获取部门层级"""
        level = 0
        parent = self.parent
        while parent:
            level += 1
            parent = parent.parent
        return level

    def get_all_children(self):
        """获取所有子部门"""
        children = list(self.children.all())
        for child in self.children.all():
            children.extend(child.get_all_children())
        return children


class Position(models.Model):
    """岗位模型"""
    
    LEVEL_CHOICES = [
        (1, _('初级')),
        (2, _('中级')),
        (3, _('高级')),
        (4, _('专家')),
    ]
    
    name = models.CharField(
        max_length=100, 
        verbose_name=_('岗位名称')
    )
    
    code = models.CharField(
        max_length=50, 
        unique=True, 
        verbose_name=_('岗位编码'),
        validators=[
            RegexValidator(
                regex='^[A-Z0-9_]+$',
                message=_('岗位编码只能包含大写字母、数字和下划线')
            )
        ]
    )
    
    department = models.ForeignKey(
        Department, 
        on_delete=models.CASCADE, 
        verbose_name=_('所属部门'),
        related_name='positions'
    )
    
    level = models.IntegerField(
        choices=LEVEL_CHOICES, 
        default=1,
        verbose_name=_('岗位级别')
    )
    
    description = models.TextField(
        blank=True, 
        verbose_name=_('岗位描述')
    )
    
    responsibilities = models.TextField(
        blank=True,
        verbose_name=_('岗位职责')
    )
    
    qualifications = models.TextField(
        blank=True,
        verbose_name=_('任职资格')
    )
    
    required_competencies = models.ManyToManyField(
        'competency.Competency', 
        through='PositionCompetencyRequirement',
        blank=True,
        verbose_name=_('所需能力'),
        related_name='positions'
    )
    
    required_training_hours = models.FloatField(
        default=0,
        verbose_name=_('要求培训时长(小时/年)')
    )
    
    min_experience_months = models.IntegerField(
        default=0,
        verbose_name=_('最低工作经验(月)')
    )
    
    min_education_level = models.CharField(
        max_length=20,
        choices=[
            ('high_school', _('高中')),
            ('associate', _('大专')),
            ('bachelor', _('本科')),
            ('master', _('硕士')),
            ('doctorate', _('博士')),
        ],
        blank=True,
        verbose_name=_('最低学历要求')
    )
    
    is_active = models.BooleanField(
        default=True, 
        verbose_name=_('是否启用')
    )
    
    sort_order = models.IntegerField(
        default=0,
        verbose_name=_('排序')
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
        verbose_name = _('岗位')
        verbose_name_plural = _('岗位')
        ordering = ['department', 'sort_order', 'code']

    def __str__(self):
        return f"{self.department.name} - {self.name}"

    @property
    def employee_count(self):
        """岗位员工数量"""
        return self.users.filter(is_active=True).count()


class PositionCompetencyRequirement(models.Model):
    """岗位能力要求"""
    
    LEVEL_CHOICES = [
        (1, _('了解')),
        (2, _('掌握')),
        (3, _('精通')),
        (4, _('专家')),
    ]
    
    position = models.ForeignKey(
        Position, 
        on_delete=models.CASCADE, 
        verbose_name=_('岗位'),
        related_name='competency_requirements'
    )
    
    competency = models.ForeignKey(
        'competency.Competency', 
        on_delete=models.CASCADE, 
        verbose_name=_('能力')
    )
    
    required_level = models.IntegerField(
        choices=LEVEL_CHOICES, 
        default=2,
        verbose_name=_('要求级别')
    )
    
    is_mandatory = models.BooleanField(
        default=True, 
        verbose_name=_('是否强制要求')
    )
    
    validity_period = models.IntegerField(
        default=365, 
        help_text=_('天'),
        verbose_name=_('有效期')
    )
    
    priority = models.IntegerField(
        default=1,
        choices=[
            (1, _('低')),
            (2, _('中')),
            (3, _('高')),
        ],
        verbose_name=_('优先级')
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
        verbose_name = _('岗位能力要求')
        verbose_name_plural = _('岗位能力要求')
        unique_together = ['position', 'competency']
        ordering = ['position', 'priority']

    def __str__(self):
        return f"{self.position.name} - {self.competency.name} (级别{self.required_level})"


class JobTitle(models.Model):
    """职级模型"""
    
    name = models.CharField(
        max_length=100,
        verbose_name=_('职级名称')
    )
    
    code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_('职级编码')
    )
    
    level = models.IntegerField(
        verbose_name=_('职级级别')
    )
    
    description = models.TextField(
        blank=True,
        verbose_name=_('职级描述')
    )
    
    min_salary = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name=_('最低薪资')
    )
    
    max_salary = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name=_('最高薪资')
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
        verbose_name = _('职级')
        verbose_name_plural = _('职级')
        ordering = ['level']

    def __str__(self):
        return f"{self.code} - {self.name}"
