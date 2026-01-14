from rest_framework import permissions


class IsAdminOrSelf(permissions.BasePermission):
    """管理员或用户自己"""
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        return request.user.is_staff or request.user.is_superuser or request.user == obj


class IsAdminOrManager(permissions.BasePermission):
    """管理员或经理"""
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff or request.user.is_superuser:
            return True
        
        # 检查用户是否是部门经理
        if hasattr(request.user, 'managed_departments'):
            if request.user.managed_departments.exists():
                return True
        
        return False


class IsHRManager(permissions.BasePermission):
    """HR经理权限"""
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and (
            request.user.is_staff or 
            request.user.is_superuser or
            request.user.roles.filter(code='HR_MANAGER').exists()
        )


class IsTrainingManager(permissions.BasePermission):
    """培训经理权限"""
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and (
            request.user.is_staff or 
            request.user.is_superuser or
            request.user.roles.filter(code='TRAINING_MANAGER').exists()
        )


class IsSupervisor(permissions.BasePermission):
    """主管权限"""
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and (
            request.user.is_staff or 
            request.user.is_superuser or
            request.user.roles.filter(code__in=['SUPERVISOR', 'DEPARTMENT_MANAGER']).exists()
        )
