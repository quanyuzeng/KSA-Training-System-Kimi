# apps/competency/serializers.py
from rest_framework import serializers
from .models import (
    Competency, CompetencyAssessment, CompetencyMatrix,
    CertificateTemplate, Certificate, PositionQualification
)


class CompetencySerializer(serializers.ModelSerializer):
    """能力序列化器"""
    
    assessment_count = serializers.SerializerMethodField()
    level = serializers.ReadOnlyField()
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    
    class Meta:
        model = Competency
        fields = [
            'id', 'name', 'code', 'description', 'category', 'parent', 'parent_name',
            'level', 'level_definitions', 'assessment_criteria', 'is_active',
            'sort_order', 'assessment_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_assessment_count(self, obj):
        return obj.assessments.filter(is_valid=True).count()


class CompetencyTreeSerializer(serializers.ModelSerializer):
    """能力树形序列化器"""
    
    children = serializers.SerializerMethodField()
    assessment_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Competency
        fields = ['id', 'name', 'code', 'children', 'assessment_count']

    def get_children(self, obj):
        children = obj.children.filter(is_active=True)
        return CompetencyTreeSerializer(children, many=True).data

    def get_assessment_count(self, obj):
        return obj.assessments.filter(is_valid=True).count()


class CompetencyAssessmentSerializer(serializers.ModelSerializer):
    """能力评估序列化器"""
    
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    competency_name = serializers.CharField(source='competency.name', read_only=True)
    competency_code = serializers.CharField(source='competency.code', read_only=True)
    assessor_name = serializers.CharField(source='assessor.get_full_name', read_only=True)
    assessed_level_name = serializers.CharField(source='get_assessed_level_display', read_only=True)
    assessment_method_name = serializers.CharField(source='get_assessment_method_display', read_only=True)
    is_expired = serializers.SerializerMethodField()
    
    class Meta:
        model = CompetencyAssessment
        fields = [
            'id', 'user', 'user_name', 'competency', 'competency_name', 'competency_code',
            'assessed_level', 'assessed_level_name', 'assessment_method', 'assessment_method_name',
            'assessor', 'assessor_name', 'assessment_date', 'expiry_date', 'is_valid',
            'is_expired', 'evidence', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_is_expired(self, obj):
        from django.utils import timezone
        if obj.expiry_date:
            return timezone.now().date() > obj.expiry_date
        return False


class CompetencyMatrixSerializer(serializers.ModelSerializer):
    """能力矩阵序列化器"""
    
    position_name = serializers.CharField(source='position.name', read_only=True)
    position_code = serializers.CharField(source='position.code', read_only=True)
    competency_name = serializers.CharField(source='competency.name', read_only=True)
    competency_code = serializers.CharField(source='competency.code', read_only=True)
    required_level_name = serializers.CharField(source='get_required_level_display', read_only=True)
    importance_name = serializers.CharField(source='get_importance_display', read_only=True)
    
    class Meta:
        model = CompetencyMatrix
        fields = [
            'id', 'position', 'position_name', 'position_code', 'competency', 'competency_name',
            'competency_code', 'required_level', 'required_level_name', 'importance',
            'importance_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class CertificateTemplateSerializer(serializers.ModelSerializer):
    """证书模板序列化器"""
    
    template_type_name = serializers.CharField(source='get_template_type_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = CertificateTemplate
        fields = [
            'id', 'name', 'code', 'template_type', 'template_type_name', 'description',
            'template_file', 'background_image', 'fields_mapping', 'is_active',
            'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class CertificateSerializer(serializers.ModelSerializer):
    """证书序列化器"""
    
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)
    exam_title = serializers.CharField(source='exam.title', read_only=True)
    competency_name = serializers.CharField(source='competency.name', read_only=True)
    template_name = serializers.CharField(source='template.name', read_only=True)
    certificate_type_name = serializers.CharField(source='get_certificate_type_display', read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    issued_by_name = serializers.CharField(source='issued_by.get_full_name', read_only=True)
    is_valid = serializers.ReadOnlyField()
    
    class Meta:
        model = Certificate
        fields = [
            'id', 'certificate_no', 'user', 'user_name', 'certificate_type', 'certificate_type_name',
            'course', 'course_title', 'exam', 'exam_title', 'competency', 'competency_name',
            'template', 'template_name', 'title', 'issue_date', 'expiry_date', 'status', 'status_name',
            'is_valid', 'issued_by', 'issued_by_name', 'pdf_file', 'verification_code', 'metadata',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PositionQualificationSerializer(serializers.ModelSerializer):
    """岗位资质序列化器"""
    
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_employee_id = serializers.CharField(source='user.employee_id', read_only=True)
    position_name = serializers.CharField(source='position.name', read_only=True)
    position_code = serializers.CharField(source='position.code', read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    assessor_name = serializers.CharField(source='assessor.get_full_name', read_only=True)
    is_valid = serializers.ReadOnlyField()
    
    class Meta:
        model = PositionQualification
        fields = [
            'id', 'user', 'user_name', 'user_employee_id', 'position', 'position_name', 'position_code',
            'is_qualified', 'qualification_date', 'next_review_date', 'status', 'status_name',
            'assessment_method', 'assessor', 'assessor_name', 'assessment_date', 'notes', 'is_valid',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
