from django.urls import path
from .views import (
    CourseCategoryListView, CourseCategoryDetailView, course_category_tree,
    CourseListView, CourseDetailView, CourseWithMaterialsView,
    CourseMaterialListView, CourseMaterialDetailView,
    TrainingPlanListView, TrainingPlanDetailView, TrainingPlanWithDetailsView,
    TrainingRecordListView, TrainingRecordDetailView,
    CourseFeedbackListView, CourseFeedbackDetailView, training_statistics
)

app_name = 'training'

urlpatterns = [
    # 课程分类相关
    path('categories/', CourseCategoryListView.as_view(), name='course_category_list'),
    path('categories/<int:pk>/', CourseCategoryDetailView.as_view(), name='course_category_detail'),
    path('categories/tree/', course_category_tree, name='course_category_tree'),
    
    # 课程相关
    path('courses/', CourseListView.as_view(), name='course_list'),
    path('courses/<int:pk>/', CourseDetailView.as_view(), name='course_detail'),
    path('courses/<int:pk>/materials/', CourseWithMaterialsView.as_view(), name='course_with_materials'),
    
    # 课程资料相关
    path('materials/', CourseMaterialListView.as_view(), name='course_material_list'),
    path('materials/<int:pk>/', CourseMaterialDetailView.as_view(), name='course_material_detail'),
    
    # 培训计划相关
    path('plans/', TrainingPlanListView.as_view(), name='training_plan_list'),
    path('plans/<int:pk>/', TrainingPlanDetailView.as_view(), name='training_plan_detail'),
    path('plans/<int:pk>/details/', TrainingPlanWithDetailsView.as_view(), name='training_plan_details'),
    
    # 培训记录相关
    path('records/', TrainingRecordListView.as_view(), name='training_record_list'),
    path('records/<int:pk>/', TrainingRecordDetailView.as_view(), name='training_record_detail'),
    
    # 课程反馈相关
    path('feedback/', CourseFeedbackListView.as_view(), name='course_feedback_list'),
    path('feedback/<int:pk>/', CourseFeedbackDetailView.as_view(), name='course_feedback_detail'),
    
    # 统计
    path('statistics/', training_statistics, name='training_statistics'),
]
