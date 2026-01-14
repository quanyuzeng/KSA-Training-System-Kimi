# apps/training/views.py
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Count, Q, Avg, Subquery, OuterRef   # 新增 Subquery / OuterRef
from django.utils import timezone
from .models import (
    CourseCategory, Course, CourseMaterial, TrainingPlan,
    TrainingPlanCourse, TrainingRecord, CourseFeedback
)
from .serializers import (
    CourseCategorySerializer, CourseCategoryTreeSerializer, CourseSerializer,
    CourseMaterialSerializer, TrainingPlanSerializer, TrainingPlanWithDetailsSerializer,
    TrainingRecordSerializer, CourseFeedbackSerializer, CourseWithMaterialsSerializer
)


# ---------------------------------
# 1. 课程分类
# ---------------------------------
class CourseCategoryListView(generics.ListCreateAPIView):
    """课程分类列表视图"""
    serializer_class = CourseCategorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # 子查询：统计已启用的课程数
        active_course_cnt = Subquery(
            Course.objects.filter(
                category=OuterRef('pk'),
                is_active=True
            )
            .values('category')
            .annotate(cnt=Count('pk'))
            .values('cnt')[:1]
        )

        queryset = CourseCategory.objects.annotate(
            course_count=active_course_cnt
        ).select_related('parent')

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

        return queryset.order_by('sort_order', 'code')


class CourseCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = CourseCategory.objects.all()
    serializer_class = CourseCategorySerializer
    permission_classes = [IsAuthenticated]


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def course_category_tree(request):
    root_categories = CourseCategory.objects.filter(parent__isnull=True, is_active=True)
    return Response(CourseCategoryTreeSerializer(root_categories, many=True).data)


# ---------------------------------
# 2. 课程
# ---------------------------------
class CourseListView(generics.ListCreateAPIView):
    """课程列表视图"""
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # 子查询：统计已启用的资料数
        active_material_cnt = Subquery(
            CourseMaterial.objects.filter(
                course=OuterRef('pk'),
                is_active=True
            )
            .values('course')
            .annotate(cnt=Count('pk'))
            .values('cnt')[:1]
        )

        queryset = Course.objects.annotate(
            material_count=active_material_cnt
        ).select_related('category', 'instructor').prefetch_related('target_positions')

        # 搜索
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(code__icontains=search) |
                Q(description__icontains=search) | Q(tags__icontains=search)
            )

        # 分类 / 类型 / 状态 / 讲师 筛选
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category_id=category)

        course_type = self.request.query_params.get('course_type')
        if course_type:
            queryset = queryset.filter(course_type=course_type)

        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)

        instructor = self.request.query_params.get('instructor')
        if instructor:
            queryset = queryset.filter(instructor_id=instructor)

        return queryset.order_by('-created_at')


class CourseDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Course.objects.select_related('category', 'instructor').prefetch_related('target_positions')
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]


class CourseWithMaterialsView(generics.RetrieveAPIView):
    queryset = Course.objects.prefetch_related('materials')
    serializer_class = CourseWithMaterialsSerializer
    permission_classes = [IsAuthenticated]


# ---------------------------------
# 3. 课程资料
# ---------------------------------
class CourseMaterialListView(generics.ListCreateAPIView):
    queryset = CourseMaterial.objects.select_related('course', 'upload_by').all()
    serializer_class = CourseMaterialSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()

        course = self.request.query_params.get('course')
        if course:
            queryset = queryset.filter(course_id=course)

        material_type = self.request.query_params.get('material_type')
        if material_type:
            queryset = queryset.filter(material_type=material_type)

        return queryset.order_by('course', 'sort_order')


class CourseMaterialDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = CourseMaterial.objects.select_related('course', 'upload_by')
    serializer_class = CourseMaterialSerializer
    permission_classes = [IsAuthenticated]


# ---------------------------------
# 4. 培训计划
# ---------------------------------
class TrainingPlanListView(generics.ListCreateAPIView):
    queryset = TrainingPlan.objects.select_related(
        'target_department', 'target_position', 'created_by', 'approved_by'
    ).prefetch_related('target_users', 'courses').all()
    serializer_class = TrainingPlanSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()

        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(code__icontains=search)
            )

        plan_type = self.request.query_params.get('plan_type')
        if plan_type:
            queryset = queryset.filter(plan_type=plan_type)

        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)

        department = self.request.query_params.get('department')
        if department:
            queryset = queryset.filter(
                Q(target_department_id=department) |
                Q(target_users__department_id=department)
            )

        return queryset.order_by('-created_at').distinct()


class TrainingPlanDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = TrainingPlan.objects.select_related(
        'target_department', 'target_position', 'created_by', 'approved_by'
    ).prefetch_related('target_users', 'courses')
    serializer_class = TrainingPlanSerializer
    permission_classes = [IsAuthenticated]


class TrainingPlanWithDetailsView(generics.RetrieveAPIView):
    queryset = TrainingPlan.objects.select_related(
        'target_department', 'target_position', 'created_by', 'approved_by'
    ).prefetch_related('target_users', 'courses')
    serializer_class = TrainingPlanWithDetailsSerializer
    permission_classes = [IsAuthenticated]


# ---------------------------------
# 5. 培训记录
# ---------------------------------
class TrainingRecordListView(generics.ListCreateAPIView):
    queryset = TrainingRecord.objects.select_related(
        'user', 'course', 'training_plan', 'evaluator', 'certificate'
    )
    serializer_class = TrainingRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()

        user = self.request.query_params.get('user')
        if user:
            queryset = queryset.filter(user_id=user)

        course = self.request.query_params.get('course')
        if course:
            queryset = queryset.filter(course_id=course)

        training_plan = self.request.query_params.get('training_plan')
        if training_plan:
            queryset = queryset.filter(training_plan_id=training_plan)

        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)

        if self.request.query_params.get('mine') == 'true':
            queryset = queryset.filter(user=self.request.user)

        return queryset.order_by('-created_at')


class TrainingRecordDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = TrainingRecord.objects.select_related(
        'user', 'course', 'training_plan', 'evaluator', 'certificate'
    )
    serializer_class = TrainingRecordSerializer
    permission_classes = [IsAuthenticated]


# ---------------------------------
# 6. 课程反馈
# ---------------------------------
class CourseFeedbackListView(generics.ListCreateAPIView):
    queryset = CourseFeedback.objects.select_related('training_record')
    serializer_class = CourseFeedbackSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()

        course = self.request.query_params.get('course')
        if course:
            queryset = queryset.filter(training_record__course_id=course)

        rating = self.request.query_params.get('rating')
        if rating:
            queryset = queryset.filter(overall_rating=rating)

        return queryset.order_by('-created_at')


class CourseFeedbackDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = CourseFeedback.objects.select_related('training_record')
    serializer_class = CourseFeedbackSerializer
    permission_classes = [IsAuthenticated]


# ---------------------------------
# 7. 统计
# ---------------------------------
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def training_statistics(request):
    from django.db.models import Sum

    stats = {
        'total_courses': Course.objects.filter(is_active=True).count(),
        'total_training_plans': TrainingPlan.objects.count(),
        'total_training_records': TrainingRecord.objects.count(),
        'completed_training_records': TrainingRecord.objects.filter(status='completed').count(),
        'total_training_hours': TrainingRecord.objects.filter(status='completed').aggregate(
            total=Sum('study_duration')
        )['total'] or 0,
        'avg_completion_rate': TrainingRecord.objects.filter(status='completed').aggregate(
            avg=Avg('score')
        )['avg'] or 0,
        'courses_by_category': dict(
            Course.objects.filter(is_active=True).values_list('category__name').annotate(
                count=Count('id')
            ).values_list('category__name', 'count')
        ),
        'training_records_by_status': dict(
            TrainingRecord.objects.values_list('status').annotate(
                count=Count('id')
            ).values_list('status', 'count')
        )
    }
    return Response(stats)