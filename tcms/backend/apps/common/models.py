from django.db import models
from django.utils.translation import gettext_lazy as _


class SystemConfig(models.Model):
    """系统配置"""
    
    key = models.CharField(
        max_length=100,
        unique=True,
        verbose_name=_('配置键')
    )
    
    value = models.TextField(
        verbose_name=_('配置值')
    )
    
    description = models.TextField(
        blank=True,
        verbose_name=_('配置描述')
    )
    
    config_type = models.CharField(
        max_length=20,
        choices=[
            ('string', _('字符串')),
            ('number', _('数字')),
            ('boolean', _('布尔值')),
            ('json', 'JSON'),
        ],
        default='string',
        verbose_name=_('配置类型')
    )
    
    is_editable = models.BooleanField(
        default=True,
        verbose_name=_('是否可编辑')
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
        verbose_name = _('系统配置')
        verbose_name_plural = _('系统配置')
        ordering = ['key']

    def __str__(self):
        return f"{self.key} = {self.value}"


class Notification(models.Model):
    """通知消息"""
    
    NOTIFICATION_TYPE_CHOICES = [
        ('info', _('信息')),
        ('warning', _('警告')),
        ('error', _('错误')),
        ('success', _('成功')),
        ('reminder', _('提醒')),
    ]
    
    LEVEL_CHOICES = [
        ('low', _('低')),
        ('medium', _('中')),
        ('high', _('高')),
        ('urgent', _('紧急')),
    ]
    
    title = models.CharField(
        max_length=200,
        verbose_name=_('通知标题')
    )
    
    message = models.TextField(
        verbose_name=_('通知内容')
    )
    
    notification_type = models.CharField(
        max_length=20,
        choices=NOTIFICATION_TYPE_CHOICES,
        default='info',
        verbose_name=_('通知类型')
    )
    
    level = models.CharField(
        max_length=10,
        choices=LEVEL_CHOICES,
        default='medium',
        verbose_name=_('通知级别')
    )
    
    recipient = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        verbose_name=_('接收人'),
        related_name='notifications'
    )
    
    sender = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('发送人'),
        related_name='sent_notifications'
    )
    
    is_read = models.BooleanField(
        default=False,
        verbose_name=_('是否已读')
    )
    
    read_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('阅读时间')
    )
    
    action_url = models.URLField(
        blank=True,
        verbose_name=_('操作链接')
    )
    
    related_object_type = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_('关联对象类型')
    )
    
    related_object_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_('关联对象ID')
    )
    
    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('过期时间')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('创建时间')
    )

    class Meta:
        verbose_name = _('通知消息')
        verbose_name_plural = _('通知消息')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.recipient}"


class FileUpload(models.Model):
    """文件上传记录"""
    
    file = models.FileField(
        upload_to='uploads/%Y/%m/',
        verbose_name=_('文件')
    )
    
    original_name = models.CharField(
        max_length=255,
        verbose_name=_('原始文件名')
    )
    
    file_size = models.BigIntegerField(
        verbose_name=_('文件大小')
    )
    
    file_type = models.CharField(
        max_length=50,
        verbose_name=_('文件类型')
    )
    
    uploader = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        verbose_name=_('上传人'),
        related_name='uploaded_files'
    )
    
    related_object_type = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_('关联对象类型')
    )
    
    related_object_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_('关联对象ID')
    )
    
    description = models.TextField(
        blank=True,
        verbose_name=_('文件描述')
    )
    
    is_temporary = models.BooleanField(
        default=False,
        verbose_name=_('是否临时文件')
    )
    
    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('过期时间')
    )
    
    download_count = models.IntegerField(
        default=0,
        verbose_name=_('下载次数')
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
        verbose_name = _('文件上传')
        verbose_name_plural = _('文件上传')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.original_name} - {self.uploader}"

    def save(self, *args, **kwargs):
        # 自动获取文件信息
        if self.file:
            self.file_size = self.file.size
            self.file_type = self.file.content_type or 'unknown'
        super().save(*args, **kwargs)
