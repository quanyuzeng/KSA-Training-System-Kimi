from django.urls import path
from .views import (
    DepartmentListView, DepartmentDetailView, department_tree,
    PositionListView, PositionDetailView, PositionWithRequirementsView,
    PositionCompetencyRequirementListView, PositionCompetencyRequirementDetailView,
    JobTitleListView, JobTitleDetailView, organization_statistics
)

app_name = 'organization'

urlpatterns = [
    # 部门相关
    path('departments/', DepartmentListView.as_view(), name='department_list'),
    path('departments/<int:pk>/', DepartmentDetailView.as_view(), name='department_detail'),
    path('departments/tree/', department_tree, name='department_tree'),
    
    # 岗位相关
    path('positions/', PositionListView.as_view(), name='position_list'),
    path('positions/<int:pk>/', PositionDetailView.as_view(), name='position_detail'),
    path('positions/<int:pk>/requirements/', PositionWithRequirementsView.as_view(), name='position_requirements'),
    
    # 岗位能力要求相关
    path('position-requirements/', PositionCompetencyRequirementListView.as_view(), name='position_requirement_list'),
    path('position-requirements/<int:pk>/', PositionCompetencyRequirementDetailView.as_view(), name='position_requirement_detail'),
    
    # 职级相关
    path('job-titles/', JobTitleListView.as_view(), name='job_title_list'),
    path('job-titles/<int:pk>/', JobTitleDetailView.as_view(), name='job_title_detail'),
    
    # 统计
    path('statistics/', organization_statistics, name='organization_statistics'),
]
