from rest_framework import serializers
from .models import (
    CourseCategory, Course, CourseMaterial, TrainingPlan,
    TrainingPlanCourse, TrainingRecord, CourseFeedback
)


class CourseCategorySerializer(serializers.ModelSerializer):
    """课程分类序列化器"""
    
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    course_count = serializers.SerializerMethodField()
    
    class Meta:
        model = CourseCategory
        fields = [
            'id', 'name', 'code', 'parent', 'parent_name', 'description',
            'icon', 'sort_order', 'is_active', 'course_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_course_count(self, obj):
        return obj.courses.filter(is_active=True).count()


class CourseCategoryTreeSerializer(serializers.ModelSerializer):
    """课程分类树形序列化器"""
    
    children = serializers.SerializerMethodField()
    course_count = serializers.SerializerMethodField()
    
    class Meta:
        model = CourseCategory
        fields = ['id', 'name', 'code', 'children', 'course_count']

    def get_children(self, obj):
        children = obj.children.filter(is_active=True)
        return CourseCategoryTreeSerializer(children, many=True).data

    def get_course_count(self, obj):
        return obj.courses.filter(is_active=True).count()


class CourseSerializer(serializers.ModelSerializer):
    """课程序列化器"""
    
    category_name = serializers.CharField(source='category.name', read_only=True)
    instructor_name = serializers.CharField(source='instructor.get_full_name', read_only=True)
    target_position_names = serializers.SerializerMethodField()
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    course_type_name = serializers.CharField(source='get_course_type_display', read_only=True)
    completion_rate = serializers.ReadOnlyField()
    avg_score = serializers.ReadOnlyField()
    material_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Course
        fields = [
            'id', 'title', 'code', 'description', 'category', 'category_name',
            'course_type', 'course_type_name', 'duration', 'credit', 'passing_score',
            'instructor', 'instructor_name', 'target_positions', 'target_position_names',
            'prerequisites', 'tags', 'thumbnail', 'status', 'status_name',
            'published_at', 'view_count', 'enrollment_count', 'completion_count',
            'completion_rate', 'avg_score', 'material_count',
            'created_by', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_target_position_names(self, obj):
        return [pos.name for pos in obj.target_positions.all()]

    def get_material_count(self, obj):
        return obj.materials.filter(is_active=True).count()


class CourseMaterialSerializer(serializers.ModelSerializer):
    """课程资料序列化器"""
    
    course_title = serializers.CharField(source='course.title', read_only=True)
    material_type_name = serializers.CharField(source='get_material_type_display', read_only=True)
    file_size_human = serializers.SerializerMethodField()
    duration_human = serializers.SerializerMethodField()
    
    class Meta:
        model = CourseMaterial
        fields = [
            'id', 'course', 'course_title', 'title', 'description', 'material_type',
            'material_type_name', 'file', 'file_size', 'file_size_human', 'duration',
            'duration_human', 'version', 'is_active', 'sort_order', 'download_count',
            'view_count', 'upload_by', 'upload_date', 'updated_at'
        ]
        read_only_fields = ['id', 'upload_date', 'updated_at']

    def get_file_size_human(self, obj):
        if obj.file_size:
            size = obj.file_size
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.2f} {unit}"
                size /= 1024.0
        return "0 B"

    def get_duration_human(self, obj):
        if obj.duration:
            hours = obj.duration // 3600
            minutes = (obj.duration % 3600) // 60
            seconds = obj.duration % 60
            if hours > 0:
                return f"{hours}:{str(minutes).zfill(2)}:{str(seconds).zfill(2)}"
            else:
                return f"{minutes}:{str(seconds).zfill(2)}"
        return None


class TrainingPlanSerializer(serializers.ModelSerializer):
    """培训计划序列化器"""
    
    target_department_name = serializers.CharField(source='target_department.name', read_only=True)
    target_position_name = serializers.CharField(source='target_position.name', read_only=True)
    plan_type_name = serializers.CharField(source='get_plan_type_display', read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.get_full_name', read_only=True)
    target_user_count = serializers.SerializerMethodField()
    course_count = serializers.SerializerMethodField()
    
    class Meta:
        model = TrainingPlan
        fields = [
            'id', 'title', 'code', 'description', 'plan_type', 'plan_type_name',
            'target_users', 'target_department', 'target_department_name',
            'target_position', 'target_position_name', 'start_date', 'end_date',
            'courses', 'total_hours', 'total_courses', 'target_user_count', 'course_count',
            'status', 'status_name', 'created_by', 'created_by_name',
            'approved_by', 'approved_by_name', 'approved_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'total_hours', 'total_courses', 'created_at', 'updated_at']

    def get_target_user_count(self, obj):
        return obj.target_users.count()

    def get_course_count(self, obj):
        return obj.courses.count()


class TrainingPlanCourseSerializer(serializers.ModelSerializer):
    """培训计划课程序列化器"""
    
    training_plan_title = serializers.CharField(source='training_plan.title', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)
    course_duration = serializers.ReadOnlyField(source='course.duration')
    course_credit = serializers.ReadOnlyField(source='course.credit')
    
    class Meta:
        model = TrainingPlanCourse
        fields = [
            'id', 'training_plan', 'training_plan_title', 'course', 'course_title',
            'course_duration', 'course_credit', 'is_mandatory', 'sort_order',
            'deadline_days', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class TrainingRecordSerializer(serializers.ModelSerializer):
    """培训记录序列化器"""
    
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)
    course_code = serializers.CharField(source='course.code', read_only=True)
    training_plan_title = serializers.CharField(source='training_plan.title', read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    evaluator_name = serializers.CharField(source='evaluator.get_full_name', read_only=True)
    study_duration_human = serializers.SerializerMethodField()
    
    class Meta:
        model = TrainingRecord
        fields = [
            'id', 'user', 'user_name', 'course', 'course_title', 'course_code',
            'training_plan', 'training_plan_title', 'status', 'status_name',
            'progress', 'start_date', 'complete_date', 'study_duration', 'study_duration_human',
            'last_study_date', 'score', 'certificate', 'evaluator', 'evaluator_name',
            'evaluation_date', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_study_duration_human(self, obj):
        if obj.study_duration:
            hours = obj.study_duration // 60
            minutes = obj.study_duration % 60
            if hours > 0:
                return f"{hours}小时{minutes}分钟"
            else:
                return f"{minutes}分钟"
        return "0分钟"


class CourseFeedbackSerializer(serializers.ModelSerializer):
    """课程反馈序列化器"""
    
    training_record_info = serializers.SerializerMethodField()
    
    class Meta:
        model = CourseFeedback
        fields = [
            'id', 'training_record', 'training_record_info', 'overall_rating',
            'content_rating', 'instructor_rating', 'usefulness_rating',
            'comments', 'suggestions', 'is_anonymous', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def get_training_record_info(self, obj):
        return {
            'user': obj.training_record.user.get_full_name(),
            'course': obj.training_record.course.title,
            'training_plan': obj.training_record.training_plan.title if obj.training_record.training_plan else None
        }


class CourseWithMaterialsSerializer(serializers.ModelSerializer):
    """带资料的课程序列化器"""
    
    category_name = serializers.CharField(source='category.name', read_only=True)
    instructor_name = serializers.CharField(source='instructor.get_full_name', read_only=True)
    materials = CourseMaterialSerializer(many=True, read_only=True)
    target_position_names = serializers.SerializerMethodField()
    
    class Meta:
        model = Course
        fields = [
            'id', 'title', 'code', 'description', 'category', 'category_name',
            'course_type', 'duration', 'credit', 'passing_score', 'instructor',
            'instructor_name', 'target_positions', 'target_position_names',
            'prerequisites', 'tags', 'thumbnail', 'status', 'materials',
            'created_at', 'updated_at'
        ]

    def get_target_position_names(self, obj):
        return [pos.name for pos in obj.target_positions.all()]


class TrainingPlanWithDetailsSerializer(serializers.ModelSerializer):
    """带详细信息的培训计划序列化器"""
    
    target_department_name = serializers.CharField(source='target_department.name', read_only=True)
    target_position_name = serializers.CharField(source='target_position.name', read_only=True)
    plan_type_name = serializers.CharField(source='get_plan_type_display', read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    courses_detail = CourseSerializer(source='courses', many=True, read_only=True)
    target_users_detail = serializers.SerializerMethodField()
    
    class Meta:
        model = TrainingPlan
        fields = [
            'id', 'title', 'code', 'description', 'plan_type', 'plan_type_name',
            'target_users', 'target_users_detail', 'target_department', 'target_department_name',
            'target_position', 'target_position_name', 'start_date', 'end_date',
            'courses', 'courses_detail', 'total_hours', 'total_courses', 'status', 'status_name',
            'created_by', 'approved_by', 'approved_at',
            'created_at', 'updated_at'
        ]

    def get_target_users_detail(self, obj):
        from apps.accounts.serializers import UserSerializer
        return UserSerializer(obj.target_users, many=True).data
