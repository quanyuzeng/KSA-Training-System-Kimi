# apps/examination/views.py
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Count, Q, Avg
from django.utils import timezone
from .models import (
    QuestionBank, Question, Exam, ExamQuestion, ExamResult
)
from .serializers import (
    QuestionBankSerializer, QuestionSerializer, QuestionDetailSerializer,
    ExamSerializer, ExamDetailSerializer, ExamResultSerializer,
    ExamResultDetailSerializer, ExamSubmissionSerializer
)


# ==========================================
# 1. 题库管理 (Question Bank)
# ==========================================
class QuestionBankListView(generics.ListCreateAPIView):
    """题库列表视图"""
    serializer_class = QuestionBankSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = QuestionBank.objects.annotate(
            question_count=Count('questions', filter=Q(questions__is_active=True))
        ).select_related('created_by')

        # 搜索
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(code__icontains=search) | Q(description__icontains=search)
            )

        # 分类筛选
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)

        # 状态筛选
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active)

        return queryset.order_by('-created_at')


class QuestionBankDetailView(generics.RetrieveUpdateDestroyAPIView):
    """题库详情视图"""
    queryset = QuestionBank.objects.annotate(
        question_count=Count('questions', filter=Q(questions__is_active=True))
    ).select_related('created_by')
    serializer_class = QuestionBankSerializer
    permission_classes = [IsAuthenticated]


# ==========================================
# 2. 题目管理 (Question)
# ==========================================
class QuestionListView(generics.ListCreateAPIView):
    """题目列表视图"""
    serializer_class = QuestionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Question.objects.select_related('question_bank', 'created_by')

        # 题库筛选
        question_bank = self.request.query_params.get('question_bank')
        if question_bank:
            queryset = queryset.filter(question_bank_id=question_bank)

        # 题型筛选
        question_type = self.request.query_params.get('question_type')
        if question_type:
            queryset = queryset.filter(question_type=question_type)

        # 难度筛选
        difficulty = self.request.query_params.get('difficulty')
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)

        # 搜索
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(content__icontains=search) | Q(knowledge_point__icontains=search) | Q(tags__icontains=search)
            )

        # 状态筛选
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active)

        return queryset.order_by('-created_at')


class QuestionDetailView(generics.RetrieveUpdateDestroyAPIView):
    """题目详情视图"""
    queryset = Question.objects.select_related('question_bank', 'created_by')
    serializer_class = QuestionDetailSerializer
    permission_classes = [IsAuthenticated]


# ==========================================
# 3. 考试管理 (Exam)
# ==========================================
class ExamListView(generics.ListCreateAPIView):
    """考试列表视图"""
    serializer_class = ExamSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Exam.objects.select_related(
            'course', 'question_bank', 'created_by'
        ).prefetch_related('participants').annotate(
            participant_count=Count('participants'),
            result_count=Count('results')
        )

        # 搜索
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(code__icontains=search) | Q(description__icontains=search)
            )

        # 考试类型筛选
        exam_type = self.request.query_params.get('exam_type')
        if exam_type:
            queryset = queryset.filter(exam_type=exam_type)

        # 状态筛选
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)

        # 题库筛选
        question_bank = self.request.query_params.get('question_bank')
        if question_bank:
            queryset = queryset.filter(question_bank_id=question_bank)

        return queryset.order_by('-created_at')


class ExamDetailView(generics.RetrieveUpdateDestroyAPIView):
    """考试详情视图"""
    queryset = Exam.objects.select_related(
        'course', 'question_bank', 'created_by'
    ).prefetch_related('participants', 'exam_questions__question')
    serializer_class = ExamDetailSerializer
    permission_classes = [IsAuthenticated]


# ==========================================
# 4. 考试成绩管理 (Exam Result)
# ==========================================
class ExamResultListView(generics.ListCreateAPIView):
    """考试成绩列表视图"""
    serializer_class = ExamResultSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = ExamResult.objects.select_related(
            'exam', 'user', 'certificate'
        )

        # 考试筛选
        exam = self.request.query_params.get('exam')
        if exam:
            queryset = queryset.filter(exam_id=exam)

        # 用户筛选
        user = self.request.query_params.get('user')
        if user:
            queryset = queryset.filter(user_id=user)

        # 状态筛选
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)

        # 是否通过筛选
        is_passed = self.request.query_params.get('is_passed')
        if is_passed is not None:
            queryset = queryset.filter(is_passed=is_passed)

        # 我的考试
        if self.request.query_params.get('mine') == 'true':
            queryset = queryset.filter(user=self.request.user)

        return queryset.order_by('-created_at')


class ExamResultDetailView(generics.RetrieveUpdateDestroyAPIView):
    """考试成绩详情视图"""
    queryset = ExamResult.objects.select_related(
        'exam', 'user', 'certificate'
    )
    serializer_class = ExamResultDetailSerializer
    permission_classes = [IsAuthenticated]


# ==========================================
# 5. 考试提交 (Exam Submission)
# ==========================================
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_exam(request, exam_id):
    """提交考试"""
    try:
        exam = Exam.objects.get(id=exam_id)
    except Exam.DoesNotExist:
        return Response({'error': '考试不存在'}, status=status.HTTP_404_NOT_FOUND)

    # 检查考试是否在进行中
    now = timezone.now()
    if now < exam.start_time or now > exam.end_time:
        return Response({'error': '考试不在进行时间内'}, status=status.HTTP_400_BAD_REQUEST)

    # 获取或创建考试成绩记录
    exam_result, created = ExamResult.objects.get_or_create(
        exam=exam,
        user=request.user,
        defaults={'start_time': now}
    )

    if not created and exam_result.status == 'completed':
        return Response({'error': '您已完成此考试'}, status=status.HTTP_400_BAD_REQUEST)

    # 序列化提交的数据
    serializer = ExamSubmissionSerializer(data=request.data)
    if serializer.is_valid():
        answers = serializer.validated_data['answers']
        
        # 计算成绩
        total_score = 0
        correct_count = 0
        wrong_count = 0
        
        for exam_question in exam.exam_questions.all():
            question_id = str(exam_question.question.id)
            user_answer = answers.get(question_id, '')
            correct_answer = exam_question.question.correct_answer
            
            # 判断答案是否正确
            is_correct = False
            if exam_question.question.question_type == 'multiple_choice':
                # 多选题：答案排序后比较
                user_answers = sorted(user_answer.split(',')) if user_answer else []
                correct_answers = sorted(correct_answer.split(','))
                is_correct = user_answers == correct_answers
            else:
                # 其他题型：直接比较
                is_correct = user_answer == correct_answer
            
            if is_correct:
                correct_count += 1
                total_score += exam_question.score
            else:
                wrong_count += 1
        
        # 更新考试成绩
        exam_result.answers = answers
        exam_result.score = total_score
        exam_result.correct_count = correct_count
        exam_result.wrong_count = wrong_count
        exam_result.unanswered_count = exam.total_questions - correct_count - wrong_count
        exam_result.is_passed = total_score >= exam.passing_score
        exam_result.status = 'completed'
        exam_result.end_time = now
        exam_result.duration = (now - exam_result.start_time).total_seconds()
        exam_result.save()

        # 如果通过考试，生成证书
        if exam_result.is_passed:
            from apps.competency.models import Certificate
            certificate = Certificate.objects.create(
                user=request.user,
                certificate_type='exam',
                exam=exam,
                title=f"{exam.title} 合格证书",
                issued_by=request.user,
                issue_date=now.date()
            )
            exam_result.certificate = certificate
            exam_result.save()

        return Response({
            'message': '考试提交成功',
            'score': total_score,
            'correct_count': correct_count,
            'wrong_count': wrong_count,
            'is_passed': exam_result.is_passed
        })

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ==========================================
# 6. 统计接口
# ==========================================
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def examination_statistics(request):
    """考试统计"""
    from django.db.models import Sum, Avg

    stats = {
        'total_question_banks': QuestionBank.objects.filter(is_active=True).count(),
        'total_questions': Question.objects.filter(is_active=True).count(),
        'total_exams': Exam.objects.count(),
        'active_exams': Exam.objects.filter(status='in_progress').count(),
        'total_participants': ExamResult.objects.filter(status='completed').count(),
        'passed_count': ExamResult.objects.filter(status='completed', is_passed=True).count(),
        'avg_score': ExamResult.objects.filter(status='completed').aggregate(
            avg=Avg('score')
        )['avg'] or 0,
        'questions_by_type': dict(
            Question.objects.filter(is_active=True).values_list('question_type').annotate(
                count=Count('id')
            ).values_list('question_type', 'count')
        ),
        'exams_by_status': dict(
            Exam.objects.values_list('status').annotate(
                count=Count('id')
            ).values_list('status', 'count')
        )
    }

    return Response(stats)


# ==========================================
# 7. 旧函数视图 (保持兼容)
# ==========================================
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def questionbank_list(request):
    """题库列表 (兼容旧接口)"""
    view = QuestionBankListView.as_view()
    return view(request)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def question_list(request):
    """题目列表 (兼容旧接口)"""
    if request.method == 'GET':
        view = QuestionListView.as_view()
    else:
        view = QuestionListView.as_view()
    return view(request)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def exam_list(request):
    """考试列表 (兼容旧接口)"""
    if request.method == 'GET':
        view = ExamListView.as_view()
    else:
        view = ExamListView.as_view()
    return view(request)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def exam_detail(request, pk):
    """考试详情 (兼容旧接口)"""
    view = ExamDetailView.as_view()
    return view(request, pk=pk)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def examresult_list(request):
    """考试成绩列表 (兼容旧接口)"""
    view = ExamResultListView.as_view()
    return view(request)
