# apps/competency/views.py
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Count, Q, Avg
from django.utils import timezone
from .models import (
    Competency, CompetencyAssessment, CompetencyMatrix,
    CertificateTemplate, Certificate, PositionQualification
)
from .serializers import (
    CompetencySerializer, CompetencyTreeSerializer,
    CompetencyAssessmentSerializer, CompetencyMatrixSerializer,
    CertificateTemplateSerializer, CertificateSerializer,
    PositionQualificationSerializer
)


# ==========================================
# 1. 能力管理 (Competency)
# ==========================================
class CompetencyListView(generics.ListCreateAPIView):
    """能力列表视图"""
    serializer_class = CompetencySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Competency.objects.annotate(
            assessment_count=Count('assessments', filter=Q(assessments__is_valid=True))
        )

        # 搜索
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(code__icontains=search) | Q(description__icontains=search)
            )

        # 分类筛选
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)

        # 状态筛选
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active)

        return queryset.order_by('sort_order', 'code')


class CompetencyDetailView(generics.RetrieveUpdateDestroyAPIView):
    """能力详情视图"""
    queryset = Competency.objects.all()
    serializer_class = CompetencySerializer
    permission_classes = [IsAuthenticated]


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def competency_tree(request):
    """能力树形结构"""
    root_competencies = Competency.objects.filter(parent__isnull=True, is_active=True)
    serializer = CompetencyTreeSerializer(root_competencies, many=True)
    return Response(serializer.data)


# ==========================================
# 2. 能力评估管理 (Competency Assessment)
# ==========================================
class CompetencyAssessmentListView(generics.ListCreateAPIView):
    """能力评估列表视图"""
    serializer_class = CompetencyAssessmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = CompetencyAssessment.objects.select_related(
            'user', 'competency', 'assessor'
        )

        # 用户筛选
        user = self.request.query_params.get('user')
        if user:
            queryset = queryset.filter(user_id=user)

        # 能力筛选
        competency = self.request.query_params.get('competency')
        if competency:
            queryset = queryset.filter(competency_id=competency)

        # 评估方式筛选
        assessment_method = self.request.query_params.get('assessment_method')
        if assessment_method:
            queryset = queryset.filter(assessment_method=assessment_method)

        # 评估级别筛选
        assessed_level = self.request.query_params.get('assessed_level')
        if assessed_level:
            queryset = queryset.filter(assessed_level=assessed_level)

        # 我的评估
        if self.request.query_params.get('mine') == 'true':
            queryset = queryset.filter(user=self.request.user)

        return queryset.order_by('-assessment_date')


class CompetencyAssessmentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """能力评估详情视图"""
    queryset = CompetencyAssessment.objects.select_related(
        'user', 'competency', 'assessor'
    )
    serializer_class = CompetencyAssessmentSerializer
    permission_classes = [IsAuthenticated]


# ==========================================
# 3. 能力矩阵管理 (Competency Matrix)
# ==========================================
class CompetencyMatrixListView(generics.ListCreateAPIView):
    """能力矩阵列表视图"""
    serializer_class = CompetencyMatrixSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = CompetencyMatrix.objects.select_related(
            'position', 'competency'
        )

        # 岗位筛选
        position = self.request.query_params.get('position')
        if position:
            queryset = queryset.filter(position_id=position)

        # 能力筛选
        competency = self.request.query_params.get('competency')
        if competency:
            queryset = queryset.filter(competency_id=competency)

        return queryset.order_by('position', 'importance')


class CompetencyMatrixDetailView(generics.RetrieveUpdateDestroyAPIView):
    """能力矩阵详情视图"""
    queryset = CompetencyMatrix.objects.select_related(
        'position', 'competency'
    )
    serializer_class = CompetencyMatrixSerializer
    permission_classes = [IsAuthenticated]


# ==========================================
# 4. 证书模板管理 (Certificate Template)
# ==========================================
class CertificateTemplateListView(generics.ListCreateAPIView):
    """证书模板列表视图"""
    serializer_class = CertificateTemplateSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = CertificateTemplate.objects.select_related('created_by')

        # 搜索
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(code__icontains=search)
            )

        # 模板类型筛选
        template_type = self.request.query_params.get('template_type')
        if template_type:
            queryset = queryset.filter(template_type=template_type)

        # 状态筛选
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active)

        return queryset.order_by('-created_at')


class CertificateTemplateDetailView(generics.RetrieveUpdateDestroyAPIView):
    """证书模板详情视图"""
    queryset = CertificateTemplate.objects.select_related('created_by')
    serializer_class = CertificateTemplateSerializer
    permission_classes = [IsAuthenticated]


# ==========================================
# 5. 证书管理 (Certificate)
# ==========================================
class CertificateListView(generics.ListCreateAPIView):
    """证书列表视图"""
    serializer_class = CertificateSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Certificate.objects.select_related(
            'user', 'course', 'exam', 'competency', 'template', 'issued_by'
        )

        # 用户筛选
        user = self.request.query_params.get('user')
        if user:
            queryset = queryset.filter(user_id=user)

        # 证书类型筛选
        certificate_type = self.request.query_params.get('certificate_type')
        if certificate_type:
            queryset = queryset.filter(certificate_type=certificate_type)

        # 状态筛选
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)

        # 我的证书
        if self.request.query_params.get('mine') == 'true':
            queryset = queryset.filter(user=self.request.user)

        # 证书编号搜索
        certificate_no = self.request.query_params.get('certificate_no')
        if certificate_no:
            queryset = queryset.filter(certificate_no__icontains=certificate_no)

        return queryset.order_by('-issue_date')


class CertificateDetailView(generics.RetrieveUpdateDestroyAPIView):
    """证书详情视图"""
    queryset = Certificate.objects.select_related(
        'user', 'course', 'exam', 'competency', 'template', 'issued_by'
    )
    serializer_class = CertificateSerializer
    permission_classes = [IsAuthenticated]


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def verify_certificate(request, verification_code):
    """验证证书"""
    try:
        certificate = Certificate.objects.get(verification_code=verification_code)
        serializer = CertificateSerializer(certificate)
        return Response({
            'valid': certificate.is_valid,
            'certificate': serializer.data
        })
    except Certificate.DoesNotExist:
        return Response({'valid': False, 'error': '证书不存在'}, status=status.HTTP_404_NOT_FOUND)


# ==========================================
# 6. 岗位资质管理 (Position Qualification)
# ==========================================
class PositionQualificationListView(generics.ListCreateAPIView):
    """岗位资质列表视图"""
    serializer_class = PositionQualificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = PositionQualification.objects.select_related(
            'user', 'position', 'assessor'
        )

        # 用户筛选
        user = self.request.query_params.get('user')
        if user:
            queryset = queryset.filter(user_id=user)

        # 岗位筛选
        position = self.request.query_params.get('position')
        if position:
            queryset = queryset.filter(position_id=position)

        # 状态筛选
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)

        # 是否合格筛选
        is_qualified = self.request.query_params.get('is_qualified')
        if is_qualified is not None:
            queryset = queryset.filter(is_qualified=is_qualified)

        # 我的资质
        if self.request.query_params.get('mine') == 'true':
            queryset = queryset.filter(user=self.request.user)

        return queryset.order_by('-qualification_date')


class PositionQualificationDetailView(generics.RetrieveUpdateDestroyAPIView):
    """岗位资质详情视图"""
    queryset = PositionQualification.objects.select_related(
        'user', 'position', 'assessor'
    )
    serializer_class = PositionQualificationSerializer
    permission_classes = [IsAuthenticated]


# ==========================================
# 7. 统计接口
# ==========================================
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def competency_statistics(request):
    """能力统计"""
    from django.db.models import Count, Avg

    stats = {
        'total_competencies': Competency.objects.filter(is_active=True).count(),
        'total_assessments': CompetencyAssessment.objects.filter(is_valid=True).count(),
        'total_certificates': Certificate.objects.filter(status='valid').count(),
        'total_templates': CertificateTemplate.objects.filter(is_active=True).count(),
        'competencies_by_category': dict(
            Competency.objects.filter(is_active=True).values_list('category').annotate(
                count=Count('id')
            ).values_list('category', 'count')
        ),
        'assessments_by_method': dict(
            CompetencyAssessment.objects.values_list('assessment_method').annotate(
                count=Count('id')
            ).values_list('assessment_method', 'count')
        ),
        'certificates_by_type': dict(
            Certificate.objects.values_list('certificate_type').annotate(
                count=Count('id')
            ).values_list('certificate_type', 'count')
        )
    }

    return Response(stats)


# ==========================================
# 8. 旧函数视图 (保持兼容)
# ==========================================
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def competency_list(request):
    """能力列表 (兼容旧接口)"""
    view = CompetencyListView.as_view()
    return view(request)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def competency_detail(request, pk):
    """能力详情 (兼容旧接口)"""
    view = CompetencyDetailView.as_view()
    return view(request, pk=pk)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def assessment_list(request):
    """能力评估列表 (兼容旧接口)"""
    view = CompetencyAssessmentListView.as_view()
    return view(request)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def certificate_list(request):
    """证书列表 (兼容旧接口)"""
    view = CertificateListView.as_view()
    return view(request)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def certificate_detail(request, pk):
    """证书详情 (兼容旧接口)"""
    view = CertificateDetailView.as_view()
    return view(request, pk=pk)
