# apps/competency/urls.py
from django.urls import path
from . import views

app_name = 'competency'

urlpatterns = [
    path('competencies/', views.competency_list, name='competency_list'),
    path('competencies/<int:pk>/', views.competency_detail, name='competency_detail'),
    path('assessments/', views.assessment_list, name='assessment_list'),
    path('certificates/', views.certificate_list, name='certificate_list'),
    path('certificates/<int:pk>/', views.certificate_detail, name='certificate_detail'),
]