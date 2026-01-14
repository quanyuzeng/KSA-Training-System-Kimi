# apps/competency/models.py
from django.db import models
from django.utils.translation import gettext_lazy as _


class Competency(models.Model):
    """能力模型"""

    name = models.CharField(max_length=100, verbose_name=_('能力名称'))
    code = models.CharField(max_length=50, unique=True, verbose_name=_('能力编码'))
    description = models.TextField(blank=True, verbose_name=_('能力描述'))
    category = models.CharField(max_length=50, verbose_name=_('能力类别'))

    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('上级能力'),
        related_name='children'
    )

    level_definitions = models.JSONField(
        default=dict,
        verbose_name=_('级别定义'),
        help_text=_('JSON格式，例如：{"1": "了解", "2": "掌握", "3": "精通", "4": "专家"}')
    )

    assessment_criteria = models.TextField(blank=True, verbose_name=_('评估标准'))
    is_active = models.BooleanField(default=True, verbose_name=_('是否启用'))
    sort_order = models.IntegerField(default=0, verbose_name=_('排序'))

    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('创建时间'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('更新时间'))

    class Meta:
        verbose_name = _('能力')
        verbose_name_plural = _('能力')
        ordering = ['sort_order', 'code']

    def __str__(self):
        return f"{self.code} - {self.name}"

    @property
    def level(self):
        level = 0
        parent = self.parent
        while parent:
            level += 1
            parent = parent.parent
        return level


class CompetencyAssessment(models.Model):
    """能力评估"""

    ASSESSMENT_METHOD_CHOICES = [
        ('exam', _('考试')), ('training', _('培训')), ('performance', _('绩效')),
        ('supervisor', _('主管评估')), ('self', _('自评')), ('peer', _('同事评估')),
        ('project', _('项目评估')),
    ]

    LEVEL_CHOICES = [(1, _('了解')), (2, _('掌握')), (3, _('精通')), (4, _('专家'))]

    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        verbose_name=_('员工'),
        related_name='competency_assessments'
    )
    competency = models.ForeignKey(
        Competency,
        on_delete=models.CASCADE,
        verbose_name=_('能力'),
        related_name='assessments'
    )
    assessed_level = models.IntegerField(choices=LEVEL_CHOICES, verbose_name=_('评估级别'))
    assessment_method = models.CharField(
        max_length=20, choices=ASSESSMENT_METHOD_CHOICES, verbose_name=_('评估方式')
    )
    assessor = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='assessments_made',
        verbose_name=_('评估人')
    )
    assessment_date = models.DateField(verbose_name=_('评估日期'))
    expiry_date = models.DateField(null=True, blank=True, verbose_name=_('到期日期'))
    is_valid = models.BooleanField(default=True, verbose_name=_('是否有效'))
    evidence = models.TextField(blank=True, verbose_name=_('评估依据'))
    notes = models.TextField(blank=True, verbose_name=_('备注'))

    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('创建时间'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('更新时间'))

    class Meta:
        verbose_name = _('能力评估')
        verbose_name_plural = _('能力评估')
        ordering = ['-assessment_date']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.competency.name} - 级别{self.assessed_level}"

    def save(self, *args, **kwargs):
        if not self.expiry_date and self.competency:
            from datetime import timedelta
            self.expiry_date = self.assessment_date + timedelta(days=730)
        super().save(*args, **kwargs)


class CompetencyMatrix(models.Model):
    """能力矩阵"""
    position = models.ForeignKey(
        'organization.Position',
        on_delete=models.CASCADE,
        verbose_name=_('岗位'),
        related_name='competency_matrix'
    )
    competency = models.ForeignKey(Competency, on_delete=models.CASCADE, verbose_name=_('能力'))
    required_level = models.IntegerField(
        choices=[(1, _('了解')), (2, _('掌握')), (3, _('精通')), (4, _('专家'))],
        verbose_name=_('要求级别')
    )
    importance = models.IntegerField(
        choices=[(1, _('低')), (2, _('中')), (3, _('高'))], default=2, verbose_name=_('重要性')
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('创建时间'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('更新时间'))

    class Meta:
        verbose_name = _('能力矩阵')
        verbose_name_plural = _('能力矩阵')
        unique_together = ['position', 'competency']
        ordering = ['position', 'importance']

    def __str__(self):
        return f"{self.position.name} - {self.competency.name}"


class CertificateTemplate(models.Model):
    """证书模板"""
    name = models.CharField(max_length=100, verbose_name=_('模板名称'))
    code = models.CharField(max_length=50, unique=True, verbose_name=_('模板编码'))
    template_type = models.CharField(
        max_length=20,
        choices=[
            ('course', _('课程证书')),
            ('exam', _('考试证书')),
            ('competency', _('能力证书')),
            ('qualification', _('资格证书')),
        ],
        verbose_name=_('模板类型')
    )
    template_file = models.FileField(upload_to='certificate_templates/', verbose_name=_('模板文件'))
    background_image = models.ImageField(
        upload_to='certificate_backgrounds/', blank=True, verbose_name=_('背景图片')
    )
    fields_mapping = models.JSONField(
        default=dict,
        verbose_name=_('字段映射'),
        help_text=_('JSON格式，定义证书字段与数据字段的映射关系')
    )
    is_active = models.BooleanField(default=True, verbose_name=_('是否启用'))
    created_by = models.ForeignKey(
        'accounts.User', on_delete=models.CASCADE, verbose_name=_('创建人')
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('创建时间'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('更新时间'))

    class Meta:
        verbose_name = _('证书模板')
        verbose_name_plural = _('证书模板')
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.name}"


class Certificate(models.Model):
    """证书模型"""
    CERTIFICATE_TYPE_CHOICES = [
        ('course', _('课程证书')),
        ('exam', _('考试证书')),
        ('competency', _('能力证书')),
        ('qualification', _('资格证书')),
    ]
    STATUS_CHOICES = [
        ('valid', _('有效')),
        ('expired', _('已过期')),
        ('revoked', _('已撤销')),
        ('suspended', _('已暂停')),
    ]

    certificate_no = models.CharField(
        max_length=100, unique=True, verbose_name=_('证书编号')
    )
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        verbose_name=_('持有人'),
        related_name='certificates'
    )
    certificate_type = models.CharField(
        max_length=20, choices=CERTIFICATE_TYPE_CHOICES, verbose_name=_('证书类型')
    )
    course = models.ForeignKey(
        'training.Course',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('关联课程'),
        related_name='certificates'
    )
    exam = models.ForeignKey(
        'examination.Exam',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('关联考试'),
        related_name='certificates'
    )
    competency = models.ForeignKey(
        Competency,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('关联能力'),
        related_name='certificates'
    )
    template = models.ForeignKey(
        CertificateTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('证书模板')
    )
    title = models.CharField(max_length=200, verbose_name=_('证书标题'))
    issue_date = models.DateField(verbose_name=_('颁发日期'))
    expiry_date = models.DateField(null=True, blank=True, verbose_name=_('到期日期'))
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='valid', verbose_name=_('状态')
    )
    issued_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='issued_certificates',
        verbose_name=_('颁发人')
    )
    pdf_file = models.FileField(
        upload_to='certificates/%Y/%m/', blank=True, verbose_name=_('证书文件')
    )
    verification_code = models.CharField(
        max_length=100, unique=True, verbose_name=_('验证码')
    )
    metadata = models.JSONField(
        default=dict, verbose_name=_('元数据'), help_text=_('JSON格式，存储额外的证书信息')
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('创建时间'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('更新时间'))

    class Meta:
        verbose_name = _('证书')
        verbose_name_plural = _('证书')
        ordering = ['-issue_date']

    def __str__(self):
        return f"{self.certificate_no} - {self.user.get_full_name()}"

    @property
    def is_valid(self):
        from django.utils import timezone
        if self.status != 'valid':
            return False
        if self.expiry_date:
            return timezone.now().date() <= self.expiry_date
        return True

    def save(self, *args, **kwargs):
        if not self.certificate_no:
            from django.utils import timezone
            year, month = timezone.now().year, timezone.now().month
            count = Certificate.objects.filter(
                created_at__year=year, created_at__month=month
            ).count() + 1
            self.certificate_no = f"CERT{year}{str(month).zfill(2)}{str(count).zfill(4)}"

        if not self.verification_code:
            import uuid
            self.verification_code = str(uuid.uuid4()).replace('-', '')[:16]

        super().save(*args, **kwargs)


class PositionQualification(models.Model):
    """岗位资质"""
    STATUS_CHOICES = [
        ('pending', _('待评审')),
        ('qualified', _('已合格')),
        ('expired', _('已过期')),
        ('revoked', _('已撤销')),
        ('suspended', _('已暂停')),
    ]

    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        verbose_name=_('员工'),
        related_name='position_qualifications'
    )
    position = models.ForeignKey(
        'organization.Position',
        on_delete=models.CASCADE,
        verbose_name=_('岗位'),
        related_name='comp_qualifications'   # ← 已改为全局唯一
    )
    is_qualified = models.BooleanField(default=False, verbose_name=_('是否合格'))
    qualification_date = models.DateField(null=True, blank=True, verbose_name=_('资质获得日期'))
    next_review_date = models.DateField(null=True, blank=True, verbose_name=_('下次评审日期'))
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name=_('状态')
    )
    assessment_method = models.CharField(max_length=50, blank=True, verbose_name=_('评估方式'))
    assessor = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assessed_qualifications',
        verbose_name=_('评估人')
    )
    assessment_date = models.DateField(null=True, blank=True, verbose_name=_('评估日期'))
    notes = models.TextField(blank=True, verbose_name=_('备注'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('创建时间'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('更新时间'))

    class Meta:
        verbose_name = _('岗位资质')
        verbose_name_plural = _('岗位资质')
        unique_together = ['user', 'position']
        ordering = ['-qualification_date']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.position.name}"

    @property
    def is_valid(self):
        from django.utils import timezone
        if self.status != 'qualified':
            return False
        if self.next_review_date:
            return timezone.now().date() <= self.next_review_date
        return True