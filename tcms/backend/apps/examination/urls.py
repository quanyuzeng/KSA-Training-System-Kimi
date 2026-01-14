from django.urls import path
from . import views

app_name = 'examination'

urlpatterns = [
    path('question-banks/', views.questionbank_list, name='questionbank_list'),
    path('questions/',      views.question_list,    name='question_list'),
    path('exams/',          views.exam_list,        name='exam_list'),
    path('exams/<int:pk>/', views.exam_detail,      name='exam_detail'),
    path('results/',        views.examresult_list,  name='examresult_list'),
]