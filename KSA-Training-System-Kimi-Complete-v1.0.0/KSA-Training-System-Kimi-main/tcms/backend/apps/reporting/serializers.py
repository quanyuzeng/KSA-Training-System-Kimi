# apps/reporting/serializers.py
from rest_framework import serializers
from .models import (
    AuditLog, ReportTemplate, GeneratedReport, SystemStatistics, ComplianceRecord
)


class AuditLogSerializer(serializers.ModelSerializer):
    """审计日志序列化器"""
    
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    action_name = serializers.CharField(source='get_action_display', read_only=True)
    
    class Meta:
        model = AuditLog
        fields = [
            'id', 'user', 'user_name', 'action', 'action_name', 'resource_type',
            'resource_id', 'resource_name', 'details', 'ip_address', 'user_agent',
            'timestamp', 'success', 'error_message'
        ]
        read_only_fields = ['id', 'timestamp']


class ReportTemplateSerializer(serializers.ModelSerializer):
    """报表模板序列化器"""
    
    report_type_name = serializers.CharField(source='get_report_type_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = ReportTemplate
        fields = [
            'id', 'name', 'code', 'report_type', 'report_type_name', 'description',
            'template_file', 'query_params', 'columns', 'filters', 'is_active',
            'is_public', 'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class GeneratedReportSerializer(serializers.ModelSerializer):
    """生成的报表序列化器"""
    
    template_name = serializers.CharField(source='template.name', read_only=True)
    template_code = serializers.CharField(source='template.code', read_only=True)
    report_format_name = serializers.CharField(source='get_report_format_display', read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    generated_by_name = serializers.CharField(source='generated_by.get_full_name', read_only=True)
    file_size_human = serializers.SerializerMethodField()
    
    class Meta:
        model = GeneratedReport
        fields = [
            'id', 'template', 'template_name', 'template_code', 'title', 'description',
            'report_format', 'report_format_name', 'file_path', 'file_size', 'file_size_human',
            'status', 'status_name', 'parameters', 'data_count', 'generated_by', 'generated_by_name',
            'generated_at', 'error_message', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_file_size_human(self, obj):
        if obj.file_size:
            size = obj.file_size
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.2f} {unit}"
                size /= 1024.0
        return "0 B"


class SystemStatisticsSerializer(serializers.ModelSerializer):
    """系统统计序列化器"""
    
    class Meta:
        model = SystemStatistics
        fields = [
            'id', 'date', 'total_users', 'active_users', 'new_users',
            'total_courses', 'new_courses', 'total_training_records',
            'completed_training_records', 'total_training_hours',
            'total_exams', 'total_exam_participants', 'passed_exam_count',
            'total_certificates', 'new_certificates', 'total_competency_assessments',
            'total_logins', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ComplianceRecordSerializer(serializers.ModelSerializer):
    """合规记录序列化器"""
    
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_employee_id = serializers.CharField(source='user.employee_id', read_only=True)
    compliance_type_name = serializers.CharField(source='get_compliance_type_display', read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    resolved_by_name = serializers.CharField(source='resolved_by.get_full_name', read_only=True)
    is_overdue = serializers.SerializerMethodField()
    
    class Meta:
        model = ComplianceRecord
        fields = [
            'id', 'user', 'user_name', 'user_employee_id', 'compliance_type', 'compliance_type_name',
            'status', 'status_name', 'description', 'details', 'deadline', 'is_overdue',
            'resolved_at', 'resolved_by', 'resolved_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_is_overdue(self, obj):
        from django.utils import timezone
        if obj.deadline and obj.status not in ['compliant', 'resolved']:
            return timezone.now().date() > obj.deadline
        return False
