from rest_framework import serializers
from .models import Department, Position, PositionCompetencyRequirement, JobTitle


class DepartmentSerializer(serializers.ModelSerializer):
    """部门序列化器"""
    
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    manager_name = serializers.CharField(source='manager.get_full_name', read_only=True)
    employee_count = serializers.SerializerMethodField()
    level = serializers.ReadOnlyField()
    
    class Meta:
        model = Department
        fields = [
            'id', 'name', 'code', 'parent', 'parent_name', 'manager', 'manager_name',
            'description', 'is_active', 'sort_order', 'employee_count', 'level',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_employee_count(self, obj):
        return obj.users.filter(is_active=True).count()


class DepartmentTreeSerializer(serializers.ModelSerializer):
    """部门树形结构序列化器"""
    
    children = serializers.SerializerMethodField()
    employee_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Department
        fields = ['id', 'name', 'code', 'children', 'employee_count']

    def get_children(self, obj):
        children = obj.children.filter(is_active=True)
        return DepartmentTreeSerializer(children, many=True).data

    def get_employee_count(self, obj):
        return obj.users.filter(is_active=True).count()


class PositionSerializer(serializers.ModelSerializer):
    """岗位序列化器"""
    
    department_name = serializers.CharField(source='department.name', read_only=True)
    level_name = serializers.CharField(source='get_level_display', read_only=True)
    employee_count = serializers.ReadOnlyField()
    required_competencies_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Position
        fields = [
            'id', 'name', 'code', 'department', 'department_name', 'level', 'level_name',
            'description', 'responsibilities', 'qualifications', 'required_training_hours',
            'min_experience_months', 'min_education_level', 'is_active', 'sort_order',
            'employee_count', 'required_competencies_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_required_competencies_count(self, obj):
        return obj.required_competencies.count()


class PositionCompetencyRequirementSerializer(serializers.ModelSerializer):
    """岗位能力要求序列化器"""
    
    position_name = serializers.CharField(source='position.name', read_only=True)
    competency_name = serializers.CharField(source='competency.name', read_only=True)
    required_level_name = serializers.CharField(source='get_required_level_display', read_only=True)
    
    class Meta:
        model = PositionCompetencyRequirement
        fields = [
            'id', 'position', 'position_name', 'competency', 'competency_name',
            'required_level', 'required_level_name', 'is_mandatory', 'validity_period',
            'priority', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class JobTitleSerializer(serializers.ModelSerializer):
    """职级序列化器"""
    
    class Meta:
        model = JobTitle
        fields = [
            'id', 'name', 'code', 'level', 'description', 'min_salary',
            'max_salary', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PositionWithRequirementsSerializer(serializers.ModelSerializer):
    """带能力要求的岗位序列化器"""
    
    department_name = serializers.CharField(source='department.name', read_only=True)
    competency_requirements = PositionCompetencyRequirementSerializer(
        source='competency_requirements', many=True, read_only=True
    )
    
    class Meta:
        model = Position
        fields = [
            'id', 'name', 'code', 'department', 'department_name', 'level',
            'description', 'responsibilities', 'qualifications', 'is_active',
            'competency_requirements', 'created_at', 'updated_at'
        ]
