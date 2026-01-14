from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from .models import Role, UserLoginLog

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """用户序列化器"""
    
    department_name = serializers.CharField(source='department.name', read_only=True)
    position_name = serializers.CharField(source='position.name', read_only=True)
    role_names = serializers.SerializerMethodField()
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'full_name',
            'employee_id', 'department', 'department_name', 'position', 'position_name',
            'phone', 'avatar', 'language', 'is_approved', 'approved_by', 'approved_date',
            'roles', 'role_names', 'total_training_hours', 'completed_courses_count',
            'certificates_count', 'is_active', 'date_joined', 'last_login',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'employee_id', 'created_at', 'updated_at']

    def get_role_names(self, obj):
        return [role.name for role in obj.roles.all()]

    def get_full_name(self, obj):
        return obj.get_full_name() or obj.username


class UserCreateSerializer(serializers.ModelSerializer):
    """创建用户序列化器"""
    
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name', 'password',
            'password_confirm', 'department', 'position', 'phone', 'language'
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password": "两次输入的密码不一致"})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """更新用户序列化器"""
    
    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'email', 'department', 'position',
            'phone', 'avatar', 'language'
        ]


class ChangePasswordSerializer(serializers.Serializer):
    """修改密码序列化器"""
    
    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(required=True, write_only=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(required=True, write_only=True)
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({"new_password": "两次输入的新密码不一致"})
        return attrs


class RoleSerializer(serializers.ModelSerializer):
    """角色序列化器"""
    
    permission_names = serializers.SerializerMethodField()
    user_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Role
        fields = [
            'id', 'name', 'code', 'description', 'permissions',
            'permission_names', 'user_count', 'is_system', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_permission_names(self, obj):
        return [f"{p.content_type.app_label}.{p.codename}" for p in obj.permissions.all()]

    def get_user_count(self, obj):
        return obj.users.count()


class RoleCreateSerializer(serializers.ModelSerializer):
    """创建角色序列化器"""
    
    class Meta:
        model = Role
        fields = ['name', 'code', 'description', 'permissions']


class UserLoginLogSerializer(serializers.ModelSerializer):
    """登录日志序列化器"""
    
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = UserLoginLog
        fields = [
            'id', 'user', 'user_name', 'login_time', 'ip_address',
            'user_agent', 'login_result', 'failure_reason'
        ]
        read_only_fields = ['id']


class UserProfileSerializer(serializers.ModelSerializer):
    """用户个人资料序列化器"""
    
    department_name = serializers.CharField(source='department.name', read_only=True)
    position_name = serializers.CharField(source='position.name', read_only=True)
    role_names = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'employee_id', 'department', 'department_name', 'position', 'position_name',
            'phone', 'avatar', 'language', 'total_training_hours',
            'completed_courses_count', 'certificates_count', 'roles', 'role_names',
            'date_joined', 'last_login'
        ]
        read_only_fields = ['id', 'username', 'employee_id', 'date_joined', 'last_login']

    def get_role_names(self, obj):
        return [role.name for role in obj.roles.all()]
