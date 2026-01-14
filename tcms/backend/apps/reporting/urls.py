# apps/reporting/urls.py
from django.urls import path
from . import views

app_name = 'reporting'

urlpatterns = [
    # 报表相关
    path('reports/', views.report_list, name='report_list'),
    path('reports/<int:pk>/', views.report_detail, name='report_detail'),

    # 模板相关
    path('templates/', views.template_list, name='template_list'),

    # 审计日志
    path('audit-logs/', views.auditlog_list, name='auditlog_list'),
]