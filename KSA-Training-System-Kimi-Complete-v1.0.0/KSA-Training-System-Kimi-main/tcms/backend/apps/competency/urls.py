# apps/competency/urls.py
from django.urls import path
from .views import (
    CompetencyListView, CompetencyDetailView, competency_tree,
    CompetencyAssessmentListView, CompetencyAssessmentDetailView,
    CompetencyMatrixListView, CompetencyMatrixDetailView,
    CertificateTemplateListView, CertificateTemplateDetailView,
    CertificateListView, CertificateDetailView, verify_certificate,
    PositionQualificationListView, PositionQualificationDetailView,
    competency_statistics,
    # 旧函数视图 (兼容)
    competency_list, competency_detail, assessment_list, certificate_list, certificate_detail
)

app_name = 'competency'

urlpatterns = [
    # 能力管理
    path('competencies/', CompetencyListView.as_view(), name='competency_list'),
    path('competencies/<int:pk>/', CompetencyDetailView.as_view(), name='competency_detail'),
    path('competencies/tree/', competency_tree, name='competency_tree'),
    
    # 能力评估管理
    path('assessments/', CompetencyAssessmentListView.as_view(), name='assessment_list'),
    path('assessments/<int:pk>/', CompetencyAssessmentDetailView.as_view(), name='assessment_detail'),
    
    # 能力矩阵管理
    path('matrix/', CompetencyMatrixListView.as_view(), name='matrix_list'),
    path('matrix/<int:pk>/', CompetencyMatrixDetailView.as_view(), name='matrix_detail'),
    
    # 证书模板管理
    path('certificate-templates/', CertificateTemplateListView.as_view(), name='certificate_template_list'),
    path('certificate-templates/<int:pk>/', CertificateTemplateDetailView.as_view(), name='certificate_template_detail'),
    
    # 证书管理
    path('certificates/', CertificateListView.as_view(), name='certificate_list'),
    path('certificates/<int:pk>/', CertificateDetailView.as_view(), name='certificate_detail'),
    path('certificates/verify/<str:verification_code>/', verify_certificate, name='verify_certificate'),
    
    # 岗位资质管理
    path('position-qualifications/', PositionQualificationListView.as_view(), name='position_qualification_list'),
    path('position-qualifications/<int:pk>/', PositionQualificationDetailView.as_view(), name='position_qualification_detail'),
    
    # 统计
    path('statistics/', competency_statistics, name='competency_statistics'),
    
    # 旧函数视图 (兼容)
    path('old/competencies/', competency_list, name='old_competency_list'),
    path('old/competencies/<int:pk>/', competency_detail, name='old_competency_detail'),
    path('old/assessments/', assessment_list, name='old_assessment_list'),
    path('old/certificates/', certificate_list, name='old_certificate_list'),
    path('old/certificates/<int:pk>/', certificate_detail, name='old_certificate_detail'),
]
