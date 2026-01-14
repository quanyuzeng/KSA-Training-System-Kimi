from django.urls import path
from .views import AuditLogListView, AuditLogDetailView

app_name = 'reporting_audit'

urlpatterns = [
    path('', AuditLogListView.as_view(), name='auditlog_list'),
    path('<int:pk>/', AuditLogDetailView.as_view(), name='auditlog_detail'),
]
