# apps/reporting/views.py
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Count, Q, Avg, Sum
from django.utils import timezone
from django.http import HttpResponse
from .models import (
    AuditLog, ReportTemplate, GeneratedReport, SystemStatistics, ComplianceRecord
)
from .serializers import (
    AuditLogSerializer, ReportTemplateSerializer,
    GeneratedReportSerializer, SystemStatisticsSerializer,
    ComplianceRecordSerializer
)
import json


# ==========================================
# 1. 审计日志管理 (Audit Log)
# ==========================================
class AuditLogListView(generics.ListAPIView):
    """审计日志列表视图"""
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = AuditLog.objects.select_related('user')

        # 用户筛选
        user = self.request.query_params.get('user')
        if user:
            queryset = queryset.filter(user_id=user)

        # 操作类型筛选
        action = self.request.query_params.get('action')
        if action:
            queryset = queryset.filter(action=action)

        # 资源类型筛选
        resource_type = self.request.query_params.get('resource_type')
        if resource_type:
            queryset = queryset.filter(resource_type=resource_type)

        # 时间范围筛选
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date:
            queryset = queryset.filter(timestamp__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(timestamp__date__lte=end_date)

        # 成功状态筛选
        success = self.request.query_params.get('success')
        if success is not None:
            queryset = queryset.filter(success=success)

        return queryset.order_by('-timestamp')


class AuditLogDetailView(generics.RetrieveAPIView):
    """审计日志详情视图"""
    queryset = AuditLog.objects.select_related('user')
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated]


# ==========================================
# 2. 报表模板管理 (Report Template)
# ==========================================
class ReportTemplateListView(generics.ListCreateAPIView):
    """报表模板列表视图"""
    serializer_class = ReportTemplateSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = ReportTemplate.objects.select_related('created_by')

        # 搜索
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(code__icontains=search) | Q(description__icontains=search)
            )

        # 报表类型筛选
        report_type = self.request.query_params.get('report_type')
        if report_type:
            queryset = queryset.filter(report_type=report_type)

        # 状态筛选
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active)

        # 公开模板
        if self.request.query_params.get('public') == 'true':
            queryset = queryset.filter(is_public=True)

        return queryset.order_by('-created_at')


class ReportTemplateDetailView(generics.RetrieveUpdateDestroyAPIView):
    """报表模板详情视图"""
    queryset = ReportTemplate.objects.select_related('created_by')
    serializer_class = ReportTemplateSerializer
    permission_classes = [IsAuthenticated]


# ==========================================
# 3. 生成的报表管理 (Generated Report)
# ==========================================
class GeneratedReportListView(generics.ListCreateAPIView):
    """生成的报表列表视图"""
    serializer_class = GeneratedReportSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = GeneratedReport.objects.select_related(
            'template', 'generated_by'
        )

        # 模板筛选
        template = self.request.query_params.get('template')
        if template:
            queryset = queryset.filter(template_id=template)

        # 状态筛选
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)

        # 格式筛选
        report_format = self.request.query_params.get('report_format')
        if report_format:
            queryset = queryset.filter(report_format=report_format)

        # 我的报表
        if self.request.query_params.get('mine') == 'true':
            queryset = queryset.filter(generated_by=self.request.user)

        return queryset.order_by('-created_at')


class GeneratedReportDetailView(generics.RetrieveAPIView):
    """生成的报表详情视图"""
    queryset = GeneratedReport.objects.select_related(
        'template', 'generated_by'
    )
    serializer_class = GeneratedReportSerializer
    permission_classes = [IsAuthenticated]


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def download_report(request, report_id):
    """下载报表"""
    try:
        report = GeneratedReport.objects.get(id=report_id)
        if not report.file_path:
            return Response({'error': '报表文件不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        # 读取文件
        with open(report.file_path.path, 'rb') as f:
            file_content = f.read()
        
        # 设置响应
        response = HttpResponse(file_content, content_type='application/octet-stream')
        response['Content-Disposition'] = f'attachment; filename="{report.title}.{report.report_format}"'
        return response
    except GeneratedReport.DoesNotExist:
        return Response({'error': '报表不存在'}, status=status.HTTP_404_NOT_FOUND)


# ==========================================
# 4. 系统统计管理 (System Statistics)
# ==========================================
class SystemStatisticsListView(generics.ListAPIView):
    """系统统计列表视图"""
    serializer_class = SystemStatisticsSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = SystemStatistics.objects.all()

        # 日期范围筛选
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)

        return queryset.order_by('-date')


class SystemStatisticsDetailView(generics.RetrieveAPIView):
    """系统统计详情视图"""
    queryset = SystemStatistics.objects.all()
    serializer_class = SystemStatisticsSerializer
    permission_classes = [IsAuthenticated]


# ==========================================
# 5. 合规记录管理 (Compliance Record)
# ==========================================
class ComplianceRecordListView(generics.ListCreateAPIView):
    """合规记录列表视图"""
    serializer_class = ComplianceRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = ComplianceRecord.objects.select_related(
            'user', 'resolved_by'
        )

        # 用户筛选
        user = self.request.query_params.get('user')
        if user:
            queryset = queryset.filter(user_id=user)

        # 合规类型筛选
        compliance_type = self.request.query_params.get('compliance_type')
        if compliance_type:
            queryset = queryset.filter(compliance_type=compliance_type)

        # 状态筛选
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)

        # 我的合规记录
        if self.request.query_params.get('mine') == 'true':
            queryset = queryset.filter(user=self.request.user)

        return queryset.order_by('-created_at')


class ComplianceRecordDetailView(generics.RetrieveUpdateDestroyAPIView):
    """合规记录详情视图"""
    queryset = ComplianceRecord.objects.select_related(
        'user', 'resolved_by'
    )
    serializer_class = ComplianceRecordSerializer
    permission_classes = [IsAuthenticated]


# ==========================================
# 6. 报表生成接口
# ==========================================
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_report(request, template_id):
    """生成报表"""
    try:
        template = ReportTemplate.objects.get(id=template_id)
    except ReportTemplate.DoesNotExist:
        return Response({'error': '报表模板不存在'}, status=status.HTTP_404_NOT_FOUND)

    # 获取生成参数
    parameters = request.data.get('parameters', {})
    report_format = request.data.get('format', 'excel')
    title = request.data.get('title', template.name)

    # 创建生成的报表记录
    generated_report = GeneratedReport.objects.create(
        template=template,
        title=title,
        report_format=report_format,
        generated_by=request.user,
        parameters=parameters,
        status='generating'
    )

    # 这里应该调用实际的报表生成逻辑
    # 为了演示，我们模拟生成过程
    try:
        # 模拟数据查询
        data_count = 100  # 假设有100条数据
        
        # 模拟文件生成
        import os
        from django.conf import settings
        
        # 创建报表目录
        report_dir = os.path.join(settings.MEDIA_ROOT, 'generated_reports', 
                                str(timezone.now().year), str(timezone.now().month))
        os.makedirs(report_dir, exist_ok=True)
        
        # 模拟生成文件
        file_name = f"report_{generated_report.id}.{report_format}"
        file_path = os.path.join(report_dir, file_name)
        
        # 创建模拟文件内容
        if report_format == 'excel':
            # 这里应该使用openpyxl或xlsxwriter生成真实的Excel文件
            with open(file_path, 'w') as f:
                f.write("Mock Excel Content")
        elif report_format == 'pdf':
            # 这里应该使用reportlab生成真实的PDF文件
            with open(file_path, 'w') as f:
                f.write("Mock PDF Content")
        else:
            # 其他格式
            with open(file_path, 'w') as f:
                f.write("Mock Report Content")
        
        # 更新报表记录
        generated_report.file_path.name = f"generated_reports/{timezone.now().year}/{timezone.now().month}/{file_name}"
        generated_report.file_size = os.path.getsize(file_path)
        generated_report.data_count = data_count
        generated_report.status = 'completed'
        generated_report.generated_at = timezone.now()
        generated_report.save()
        
        serializer = GeneratedReportSerializer(generated_report)
        return Response(serializer.data)
        
    except Exception as e:
        generated_report.status = 'failed'
        generated_report.error_message = str(e)
        generated_report.save()
        return Response({'error': f'报表生成失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ==========================================
# 7. 综合统计接口
# ==========================================
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_statistics(request):
    """仪表盘统计"""
    from django.db.models import Count, Sum, Avg
    from apps.accounts.models import User
    from apps.training.models import Course, TrainingRecord
    from apps.examination.models import Exam, ExamResult
    from apps.competency.models import Certificate, CompetencyAssessment

    # 获取今日日期
    today = timezone.now().date()
    this_month = today.replace(day=1)

    stats = {
        # 用户统计
        'total_users': User.objects.filter(is_active=True).count(),
        'new_users_this_month': User.objects.filter(
            date_joined__date__gte=this_month, is_active=True
        ).count(),
        
        # 课程统计
        'total_courses': Course.objects.filter(is_active=True).count(),
        'new_courses_this_month': Course.objects.filter(
            created_at__date__gte=this_month, is_active=True
        ).count(),
        
        # 培训统计
        'total_training_records': TrainingRecord.objects.count(),
        'completed_training_this_month': TrainingRecord.objects.filter(
            complete_date__date__gte=this_month, status='completed'
        ).count(),
        'total_training_hours': TrainingRecord.objects.filter(
            status='completed'
        ).aggregate(total=Sum('study_duration'))['total'] or 0,
        
        # 考试统计
        'total_exams': Exam.objects.count(),
        'total_exam_participants': ExamResult.objects.filter(
            status='completed'
        ).count(),
        'avg_exam_score': ExamResult.objects.filter(
            status='completed'
        ).aggregate(avg=Avg('score'))['avg'] or 0,
        
        # 证书统计
        'total_certificates': Certificate.objects.filter(status='valid').count(),
        'new_certificates_this_month': Certificate.objects.filter(
            issue_date__gte=this_month, status='valid'
        ).count(),
        
        # 能力评估统计
        'total_competency_assessments': CompetencyAssessment.objects.filter(
            is_valid=True
        ).count(),
        
        # 培训完成率
        'training_completion_rate': 0,  # 这里可以计算实际的完成率
        
        # 考试通过率
        'exam_pass_rate': ExamResult.objects.filter(
            status='completed', is_passed=True
        ).count() / max(ExamResult.objects.filter(status='completed').count(), 1) * 100,
    }

    return Response(stats)


# ==========================================
# 8. 旧函数视图 (保持兼容)
# ==========================================
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def report_list(request):
    """报表列表 (兼容旧接口)"""
    view = GeneratedReportListView.as_view()
    return view(request)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def report_detail(request, pk):
    """报表详情 (兼容旧接口)"""
    view = GeneratedReportDetailView.as_view()
    return view(request, pk=pk)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def template_list(request):
    """模板列表 (兼容旧接口)"""
    view = ReportTemplateListView.as_view()
    return view(request)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def auditlog_list(request):
    """审计日志列表 (兼容旧接口)"""
    view = AuditLogListView.as_view()
    return view(request)
