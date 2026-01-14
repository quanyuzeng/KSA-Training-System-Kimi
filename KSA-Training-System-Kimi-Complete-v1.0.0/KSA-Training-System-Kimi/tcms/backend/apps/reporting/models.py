from django.db import models
from django.utils.translation import gettext_lazy as _


class AuditLog(models.Model):
    """审计日志"""
    
    ACTION_CHOICES = [
        ('create', _('创建')),
        ('read', _('查看')),
        ('update', _('更新')),
        ('delete', _('删除')),
        ('login', _('登录')),
        ('logout', _('登出')),
        ('export', _('导出')),
        ('import', _('导入')),
        ('approve', _('审批')),
        ('reject', _('拒绝')),
    ]
    
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('用户'),
        related_name='audit_logs'
    )
    
    action = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES,
        verbose_name=_('操作')
    )
    
    resource_type = models.CharField(
        max_length=50,
        verbose_name=_('资源类型')
    )
    
    resource_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_('资源ID')
    )
    
    resource_name = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('资源名称')
    )
    
    details = models.JSONField(
        default=dict,
        verbose_name=_('详细信息'),
        help_text=_('JSON格式，存储操作详情')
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
    
    timestamp = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('操作时间')
    )
    
    success = models.BooleanField(
        default=True,
        verbose_name=_('是否成功')
    )
    
    error_message = models.TextField(
        blank=True,
        verbose_name=_('错误信息')
    )

    class Meta:
        verbose_name = _('审计日志')
        verbose_name_plural = _('审计日志')
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['action', 'timestamp']),
            models.Index(fields=['resource_type', 'timestamp']),
        ]

    def __str__(self):
        return f"{self.user} - {self.get_action_display()} - {self.timestamp}"


class ReportTemplate(models.Model):
    """报表模板"""
    
    REPORT_TYPE_CHOICES = [
        ('training_statistics', _('培训统计报表')),
        ('competency_matrix', _('能力矩阵报表')),
        ('exam_results', _('考试成绩报表')),
        ('compliance_report', _('合规性报表')),
        ('employee_training', _('员工培训报表')),
        ('department_training', _('部门培训报表')),
        ('course_feedback', _('课程反馈报表')),
    ]
    
    name = models.CharField(
        max_length=100,
        verbose_name=_('模板名称')
    )
    
    code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_('模板编码')
    )
    
    report_type = models.CharField(
        max_length=30,
        choices=REPORT_TYPE_CHOICES,
        verbose_name=_('报表类型')
    )
    
    description = models.TextField(
        blank=True,
        verbose_name=_('模板描述')
    )
    
    template_file = models.FileField(
        upload_to='report_templates/',
        blank=True,
        verbose_name=_('模板文件')
    )
    
    query_params = models.JSONField(
        default=dict,
        verbose_name=_('查询参数'),
        help_text=_('JSON格式，定义报表查询参数')
    )
    
    columns = models.JSONField(
        default=list,
        verbose_name=_('列定义'),
        help_text=_('JSON格式，定义报表列')
    )
    
    filters = models.JSONField(
        default=dict,
        verbose_name=_('筛选条件'),
        help_text=_('JSON格式，定义默认筛选条件')
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('是否启用')
    )
    
    is_public = models.BooleanField(
        default=False,
        verbose_name=_('是否公开')
    )
    
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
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
        verbose_name = _('报表模板')
        verbose_name_plural = _('报表模板')
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.name}"


class GeneratedReport(models.Model):
    """生成的报表"""
    
    REPORT_FORMAT_CHOICES = [
        ('excel', 'Excel'),
        ('pdf', 'PDF'),
        ('csv', 'CSV'),
        ('json', 'JSON'),
    ]
    
    STATUS_CHOICES = [
        ('pending', _('待生成')),
        ('generating', _('生成中')),
        ('completed', _('已完成')),
        ('failed', _('生成失败')),
    ]
    
    template = models.ForeignKey(
        ReportTemplate,
        on_delete=models.CASCADE,
        verbose_name=_('报表模板'),
        related_name='generated_reports'
    )
    
    title = models.CharField(
        max_length=200,
        verbose_name=_('报表标题')
    )
    
    description = models.TextField(
        blank=True,
        verbose_name=_('报表描述')
    )
    
    report_format = models.CharField(
        max_length=10,
        choices=REPORT_FORMAT_CHOICES,
        default='excel',
        verbose_name=_('报表格式')
    )
    
    file_path = models.FileField(
        upload_to='generated_reports/%Y/%m/',
        blank=True,
        verbose_name=_('报表文件')
    )
    
    file_size = models.BigIntegerField(
        null=True,
        blank=True,
        verbose_name=_('文件大小(字节)')
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name=_('状态')
    )
    
    parameters = models.JSONField(
        default=dict,
        verbose_name=_('生成参数'),
        help_text=_('JSON格式，存储报表生成参数')
    )
    
    data_count = models.IntegerField(
        default=0,
        verbose_name=_('数据条数')
    )
    
    generated_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        verbose_name=_('生成人'),
        related_name='generated_reports'
    )
    
    generated_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('生成时间')
    )
    
    error_message = models.TextField(
        blank=True,
        verbose_name=_('错误信息')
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
        verbose_name = _('生成的报表')
        verbose_name_plural = _('生成的报表')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.get_status_display()}"


class SystemStatistics(models.Model):
    """系统统计"""
    
    date = models.DateField(
        unique=True,
        verbose_name=_('统计日期')
    )
    
    # 用户统计
    total_users = models.IntegerField(
        default=0,
        verbose_name=_('总用户数')
    )
    
    active_users = models.IntegerField(
        default=0,
        verbose_name=_('活跃用户数')
    )
    
    new_users = models.IntegerField(
        default=0,
        verbose_name=_('新增用户数')
    )
    
    # 课程统计
    total_courses = models.IntegerField(
        default=0,
        verbose_name=_('总课程数')
    )
    
    new_courses = models.IntegerField(
        default=0,
        verbose_name=_('新增课程数')
    )
    
    # 培训统计
    total_training_records = models.IntegerField(
        default=0,
        verbose_name=_('总培训记录数')
    )
    
    completed_training_records = models.IntegerField(
        default=0,
        verbose_name=_('已完成培训数')
    )
    
    total_training_hours = models.FloatField(
        default=0,
        verbose_name=_('总培训时长(小时)')
    )
    
    # 考试统计
    total_exams = models.IntegerField(
        default=0,
        verbose_name=_('总考试数')
    )
    
    total_exam_participants = models.IntegerField(
        default=0,
        verbose_name=_('考试参与人次')
    )
    
    passed_exam_count = models.IntegerField(
        default=0,
        verbose_name=_('通过考试数')
    )
    
    # 证书统计
    total_certificates = models.IntegerField(
        default=0,
        verbose_name=_('总证书数')
    )
    
    new_certificates = models.IntegerField(
        default=0,
        verbose_name=_('新增证书数')
    )
    
    # 能力评估统计
    total_competency_assessments = models.IntegerField(
        default=0,
        verbose_name=_('总能力评估数')
    )
    
    # 系统使用统计
    total_logins = models.IntegerField(
        default=0,
        verbose_name=_('总登录次数')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )

    class Meta:
        verbose_name = _('系统统计')
        verbose_name_plural = _('系统统计')
        ordering = ['-date']

    def __str__(self):
        return f"{self.date} - 系统统计"


class ComplianceRecord(models.Model):
    """合规记录"""
    
    COMPLIANCE_TYPE_CHOICES = [
        ('training', _('培训合规')),
        ('certification', _('认证合规')),
        ('competency', _('能力合规')),
        ('position', _('岗位合规')),
    ]
    
    STATUS_CHOICES = [
        ('compliant', _('合规')),
        ('non_compliant', _('不合规')),
        ('warning', _('警告')),
        ('expired', _('已过期')),
    ]
    
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        verbose_name=_('员工'),
        related_name='compliance_records'
    )
    
    compliance_type = models.CharField(
        max_length=20,
        choices=COMPLIANCE_TYPE_CHOICES,
        verbose_name=_('合规类型')
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        verbose_name=_('合规状态')
    )
    
    description = models.TextField(
        verbose_name=_('描述')
    )
    
    details = models.JSONField(
        default=dict,
        verbose_name=_('详细信息'),
        help_text=_('JSON格式，存储合规检查的详细信息')
    )
    
    deadline = models.DateField(
        null=True,
        blank=True,
        verbose_name=_('整改截止日期')
    )
    
    resolved_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('解决时间')
    )
    
    resolved_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='resolved_compliance_records',
        verbose_name=_('解决人')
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
        verbose_name = _('合规记录')
        verbose_name_plural = _('合规记录')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_compliance_type_display()} - {self.get_status_display()}"
