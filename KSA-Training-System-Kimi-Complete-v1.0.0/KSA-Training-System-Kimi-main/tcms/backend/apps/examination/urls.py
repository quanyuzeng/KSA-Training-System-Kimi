from django.urls import path
from .views import (
    QuestionBankListView, QuestionBankDetailView,
    QuestionListView, QuestionDetailView,
    ExamListView, ExamDetailView,
    ExamResultListView, ExamResultDetailView,
    submit_exam, examination_statistics,
    # 旧函数视图 (兼容)
    questionbank_list, question_list, exam_list, exam_detail, examresult_list
)

app_name = 'examination'

urlpatterns = [
    # 题库管理
    path('question-banks/', QuestionBankListView.as_view(), name='questionbank_list'),
    path('question-banks/<int:pk>/', QuestionBankDetailView.as_view(), name='questionbank_detail'),
    
    # 题目管理
    path('questions/', QuestionListView.as_view(), name='question_list'),
    path('questions/<int:pk>/', QuestionDetailView.as_view(), name='question_detail'),
    
    # 考试管理
    path('exams/', ExamListView.as_view(), name='exam_list'),
    path('exams/<int:pk>/', ExamDetailView.as_view(), name='exam_detail'),
    path('exams/<int:exam_id>/submit/', submit_exam, name='submit_exam'),
    
    # 考试成绩管理
    path('exam-results/', ExamResultListView.as_view(), name='examresult_list'),
    path('exam-results/<int:pk>/', ExamResultDetailView.as_view(), name='examresult_detail'),
    
    # 统计
    path('statistics/', examination_statistics, name='examination_statistics'),
    
    # 旧函数视图 (兼容)
    path('old/question-banks/', questionbank_list, name='old_questionbank_list'),
    path('old/questions/', question_list, name='old_question_list'),
    path('old/exams/', exam_list, name='old_exam_list'),
    path('old/exams/<int:pk>/', exam_detail, name='old_exam_detail'),
    path('old/results/', examresult_list, name='old_examresult_list'),
]
