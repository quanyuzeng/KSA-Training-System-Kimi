from django.urls import path
from .views import (
    AuditLogListView, AuditLogDetailView,
    ReportTemplateListView, ReportTemplateDetailView,
    GeneratedReportListView, GeneratedReportDetailView,
    SystemStatisticsListView, SystemStatisticsDetailView,
    ComplianceRecordListView, ComplianceRecordDetailView,
    generate_report, download_report, dashboard_statistics,
    # 旧函数视图 (兼容)
    report_list, report_detail, template_list, auditlog_list
)

app_name = 'reporting'

urlpatterns = [
    # 审计日志
    path('audit-logs/', AuditLogListView.as_view(), name='auditlog_list'),
    path('audit-logs/<int:pk>/', AuditLogDetailView.as_view(), name='auditlog_detail'),
    
    # 报表模板
    path('templates/', ReportTemplateListView.as_view(), name='template_list'),
    path('templates/<int:pk>/', ReportTemplateDetailView.as_view(), name='template_detail'),
    
    # 生成的报表
    path('reports/', GeneratedReportListView.as_view(), name='report_list'),
    path('reports/<int:pk>/', GeneratedReportDetailView.as_view(), name='report_detail'),
    path('reports/<int:template_id>/generate/', generate_report, name='generate_report'),
    path('reports/<int:report_id>/download/', download_report, name='download_report'),
    
    # 系统统计
    path('statistics/', SystemStatisticsListView.as_view(), name='statistics_list'),
    path('statistics/<int:pk>/', SystemStatisticsDetailView.as_view(), name='statistics_detail'),
    
    # 合规记录
    path('compliance/', ComplianceRecordListView.as_view(), name='compliance_list'),
    path('compliance/<int:pk>/', ComplianceRecordDetailView.as_view(), name='compliance_detail'),
    
    # 仪表盘统计
    path('dashboard/', dashboard_statistics, name='dashboard_statistics'),
    
    # 旧函数视图 (兼容)
    path('old/reports/', report_list, name='old_report_list'),
    path('old/reports/<int:pk>/', report_detail, name='old_report_detail'),
    path('old/templates/', template_list, name='old_template_list'),
]
