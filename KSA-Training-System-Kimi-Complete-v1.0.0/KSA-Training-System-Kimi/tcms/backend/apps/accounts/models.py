from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """扩展用户模型"""
    
    LANGUAGE_CHOICES = [
        ('zh-CN', '简体中文'),
        ('en-US', 'English'),
    ]
    
    employee_id = models.CharField(
        max_length=50, 
        unique=True, 
        verbose_name=_('员工工号'),
        help_text=_('唯一的员工工号')
    )
    
    department = models.ForeignKey(
        'organization.Department', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        verbose_name=_('部门'),
        related_name='users'
    )
    
    position = models.ForeignKey(
        'organization.Position', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        verbose_name=_('岗位'),
        related_name='users'
    )
    
    phone = models.CharField(
        max_length=20, 
        blank=True, 
        verbose_name=_('联系电话')
    )
    
    avatar = models.ImageField(
        upload_to='avatars/%Y/%m/', 
        blank=True, 
        verbose_name=_('头像')
    )
    
    language = models.CharField(
        max_length=10, 
        choices=LANGUAGE_CHOICES, 
        default='zh-CN', 
        verbose_name=_('语言偏好')
    )
    
    is_approved = models.BooleanField(
        default=False, 
        verbose_name=_('已批准')
    )
    
    approved_by = models.ForeignKey(
        'self', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        verbose_name=_('批准人'),
        related_name='approved_users'
    )
    
    approved_date = models.DateTimeField(
        null=True, 
        blank=True, 
        verbose_name=_('批准时间')
    )
    
    roles = models.ManyToManyField(
        'Role',
        blank=True,
        verbose_name=_('角色'),
        related_name='users'
    )
    
    # 统计字段
    total_training_hours = models.FloatField(
        default=0,
        verbose_name=_('总培训时长(小时)')
    )
    
    completed_courses_count = models.IntegerField(
        default=0,
        verbose_name=_('已完成课程数')
    )
    
    certificates_count = models.IntegerField(
        default=0,
        verbose_name=_('证书数量')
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
        verbose_name = _('用户')
        verbose_name_plural = _('用户')
        ordering = ['employee_id']

    def __str__(self):
        if self.employee_id:
            return f"{self.employee_id} - {self.get_full_name() or self.username}"
        return self.get_full_name() or self.username

    def save(self, *args, **kwargs):
        # 自动生成员工工号
        if not self.employee_id and self.pk is None:
            from django.utils import timezone
            year = timezone.now().year
            last_user = User.objects.filter(employee_id__startswith=str(year)).order_by('-employee_id').first()
            if last_user:
                last_number = int(last_user.employee_id[-4:])
                self.employee_id = f"{year}{str(last_number + 1).zfill(4)}"
            else:
                self.employee_id = f"{year}0001"
        super().save(*args, **kwargs)


class Role(models.Model):
    """角色模型"""
    
    name = models.CharField(
        max_length=50, 
        verbose_name=_('角色名称')
    )
    
    code = models.CharField(
        max_length=50, 
        unique=True, 
        verbose_name=_('角色编码')
    )
    
    description = models.TextField(
        blank=True, 
        verbose_name=_('角色描述')
    )
    
    permissions = models.ManyToManyField(
        'auth.Permission', 
        blank=True, 
        verbose_name=_('权限')
    )
    
    is_system = models.BooleanField(
        default=False,
        verbose_name=_('系统角色')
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
        verbose_name = _('角色')
        verbose_name_plural = _('角色')
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.name}"


class UserLoginLog(models.Model):
    """用户登录日志"""
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('用户'),
        related_name='login_logs'
    )
    
    login_time = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('登录时间')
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
    
    login_result = models.CharField(
        max_length=20,
        choices=[
            ('success', '成功'),
            ('failed', '失败'),
            ('locked', '账户锁定'),
        ],
        default='success',
        verbose_name=_('登录结果')
    )
    
    failure_reason = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_('失败原因')
    )

    class Meta:
        verbose_name = _('登录日志')
        verbose_name_plural = _('登录日志')
        ordering = ['-login_time']

    def __str__(self):
        return f"{self.user} - {self.login_time}"


class PasswordHistory(models.Model):
    """密码历史记录"""
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('用户'),
        related_name='password_history'
    )
    
    password_hash = models.CharField(
        max_length=128,
        verbose_name=_('密码哈希')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )

    class Meta:
        verbose_name = _('密码历史')
        verbose_name_plural = _('密码历史')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user} - {self.created_at}"
