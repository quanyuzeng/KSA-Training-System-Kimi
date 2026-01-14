from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Count, Q
from .models import Department, Position, PositionCompetencyRequirement, JobTitle
from .serializers import (
    DepartmentSerializer, DepartmentTreeSerializer, PositionSerializer,
    PositionCompetencyRequirementSerializer, JobTitleSerializer,
    PositionWithRequirementsSerializer
)


class DepartmentListView(generics.ListCreateAPIView):
    """部门列表视图"""
    queryset = Department.objects.annotate(
        employee_count=Count('users', filter=Q(users__is_active=True))
    ).select_related('parent', 'manager').all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # 搜索
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(code__icontains=search)
            )
        
        # 状态筛选
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active)
        
        # 上级部门筛选
        parent = self.request.query_params.get('parent')
        if parent:
            queryset = queryset.filter(parent_id=parent)
        
        return queryset.order_by('sort_order', 'code')


class DepartmentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """部门详情视图"""
    queryset = Department.objects.annotate(
        employee_count=Count('users', filter=Q(users__is_active=True))
    ).select_related('parent', 'manager').all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticated]


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def department_tree(request):
    """部门树形结构"""
    root_departments = Department.objects.filter(parent__isnull=True, is_active=True)
    serializer = DepartmentTreeSerializer(root_departments, many=True)
    return Response(serializer.data)


class PositionListView(generics.ListCreateAPIView):
    """岗位列表视图"""
    queryset = Position.objects.annotate(
        employee_count=Count('users', filter=Q(users__is_active=True))
    ).select_related('department').all()
    serializer_class = PositionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # 搜索
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(code__icontains=search)
            )
        
        # 部门筛选
        department = self.request.query_params.get('department')
        if department:
            queryset = queryset.filter(department_id=department)
        
        # 级别筛选
        level = self.request.query_params.get('level')
        if level:
            queryset = queryset.filter(level=level)
        
        # 状态筛选
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active)
        
        return queryset.order_by('department__code', 'sort_order', 'code')


class PositionDetailView(generics.RetrieveUpdateDestroyAPIView):
    """岗位详情视图"""
    queryset = Position.objects.annotate(
        employee_count=Count('users', filter=Q(users__is_active=True))
    ).select_related('department').all()
    serializer_class = PositionSerializer
    permission_classes = [IsAuthenticated]


class PositionWithRequirementsView(generics.RetrieveAPIView):
    """带能力要求的岗位详情视图"""
    queryset = Position.objects.select_related('department').all()
    serializer_class = PositionWithRequirementsSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'pk'


class PositionCompetencyRequirementListView(generics.ListCreateAPIView):
    """岗位能力要求列表视图"""
    queryset = PositionCompetencyRequirement.objects.select_related(
        'position', 'competency'
    ).all()
    serializer_class = PositionCompetencyRequirementSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # 岗位筛选
        position = self.request.query_params.get('position')
        if position:
            queryset = queryset.filter(position_id=position)
        
        # 能力筛选
        competency = self.request.query_params.get('competency')
        if competency:
            queryset = queryset.filter(competency_id=competency)
        
        return queryset.order_by('position__code', 'priority')


class PositionCompetencyRequirementDetailView(generics.RetrieveUpdateDestroyAPIView):
    """岗位能力要求详情视图"""
    queryset = PositionCompetencyRequirement.objects.select_related(
        'position', 'competency'
    ).all()
    serializer_class = PositionCompetencyRequirementSerializer
    permission_classes = [IsAuthenticated]


class JobTitleListView(generics.ListCreateAPIView):
    """职级列表视图"""
    queryset = JobTitle.objects.all()
    serializer_class = JobTitleSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # 搜索
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(code__icontains=search)
            )
        
        # 状态筛选
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active)
        
        return queryset.order_by('level', 'code')


class JobTitleDetailView(generics.RetrieveUpdateDestroyAPIView):
    """职级详情视图"""
    queryset = JobTitle.objects.all()
    serializer_class = JobTitleSerializer
    permission_classes = [IsAuthenticated]


# 统计视图
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def organization_statistics(request):
    """组织架构统计"""
    from django.db.models import Count
    
    stats = {
        'total_departments': Department.objects.filter(is_active=True).count(),
        'total_positions': Position.objects.filter(is_active=True).count(),
        'departments_with_no_manager': Department.objects.filter(
            is_active=True, manager__isnull=True
        ).count(),
        'positions_by_level': dict(
            Position.objects.filter(is_active=True).values_list('level').annotate(
                count=Count('id')
            ).values_list('level', 'count')
        ),
        'departments_by_parent': dict(
            Department.objects.filter(is_active=True).values_list('parent__name').annotate(
                count=Count('id')
            ).values_list('parent__name', 'count')
        )
    }
    
    return Response(stats)
