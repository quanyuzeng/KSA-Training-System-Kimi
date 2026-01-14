# apps/examination/serializers.py
from rest_framework import serializers
from .models import QuestionBank, Question, Exam, ExamQuestion, ExamResult


class QuestionBankSerializer(serializers.ModelSerializer):
    """题库序列化器"""
    
    question_count = serializers.SerializerMethodField()
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = QuestionBank
        fields = [
            'id', 'name', 'code', 'description', 'category', 'question_count',
            'total_score', 'created_by', 'created_by_name', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_question_count(self, obj):
        return obj.questions.filter(is_active=True).count()


class QuestionSerializer(serializers.ModelSerializer):
    """题目序列化器"""
    
    question_bank_name = serializers.CharField(source='question_bank.name', read_only=True)
    question_type_name = serializers.CharField(source='get_question_type_display', read_only=True)
    difficulty_name = serializers.CharField(source='get_difficulty_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    correct_rate = serializers.ReadOnlyField()
    
    class Meta:
        model = Question
        fields = [
            'id', 'question_bank', 'question_bank_name', 'question_type', 'question_type_name',
            'content', 'options', 'correct_answer', 'explanation', 'difficulty', 'difficulty_name',
            'score', 'knowledge_point', 'tags', 'is_active', 'usage_count', 'correct_count',
            'correct_rate', 'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class QuestionDetailSerializer(serializers.ModelSerializer):
    """题目详情序列化器"""
    
    question_bank_name = serializers.CharField(source='question_bank.name', read_only=True)
    question_type_name = serializers.CharField(source='get_question_type_display', read_only=True)
    difficulty_name = serializers.CharField(source='get_difficulty_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    correct_rate = serializers.ReadOnlyField()
    
    class Meta:
        model = Question
        fields = [
            'id', 'question_bank', 'question_bank_name', 'question_type', 'question_type_name',
            'content', 'options', 'correct_answer', 'explanation', 'difficulty', 'difficulty_name',
            'score', 'knowledge_point', 'tags', 'is_active', 'usage_count', 'correct_count',
            'correct_rate', 'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ExamSerializer(serializers.ModelSerializer):
    """考试序列化器"""
    
    course_title = serializers.CharField(source='course.title', read_only=True)
    question_bank_name = serializers.CharField(source='question_bank.name', read_only=True)
    exam_type_name = serializers.CharField(source='get_exam_type_display', read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    participant_count = serializers.SerializerMethodField()
    result_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Exam
        fields = [
            'id', 'title', 'code', 'description', 'course', 'course_title',
            'question_bank', 'question_bank_name', 'exam_type', 'exam_type_name',
            'total_questions', 'total_score', 'passing_score', 'time_limit',
            'max_attempts', 'start_time', 'end_time', 'show_result', 'show_answer',
            'random_order', 'shuffle_options', 'status', 'status_name',
            'participants', 'participant_count', 'result_count',
            'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_participant_count(self, obj):
        return obj.participants.count()

    def get_result_count(self, obj):
        return obj.results.count()


class ExamDetailSerializer(serializers.ModelSerializer):
    """考试详情序列化器"""
    
    course_title = serializers.CharField(source='course.title', read_only=True)
    question_bank_name = serializers.CharField(source='question_bank.name', read_only=True)
    exam_type_name = serializers.CharField(source='get_exam_type_display', read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    participants_detail = serializers.SerializerMethodField()
    exam_questions_detail = serializers.SerializerMethodField()
    
    class Meta:
        model = Exam
        fields = [
            'id', 'title', 'code', 'description', 'course', 'course_title',
            'question_bank', 'question_bank_name', 'exam_type', 'exam_type_name',
            'total_questions', 'total_score', 'passing_score', 'time_limit',
            'max_attempts', 'start_time', 'end_time', 'show_result', 'show_answer',
            'random_order', 'shuffle_options', 'status', 'status_name',
            'participants', 'participants_detail', 'exam_questions_detail',
            'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]

    def get_participants_detail(self, obj):
        from apps.accounts.serializers import UserSerializer
        return UserSerializer(obj.participants, many=True).data

    def get_exam_questions_detail(self, obj):
        questions = []
        for exam_question in obj.exam_questions.all():
            question_data = QuestionSerializer(exam_question.question).data
            question_data['exam_score'] = exam_question.score
            question_data['sort_order'] = exam_question.sort_order
            questions.append(question_data)
        return questions


class ExamResultSerializer(serializers.ModelSerializer):
    """考试成绩序列化器"""
    
    exam_title = serializers.CharField(source='exam.title', read_only=True)
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    duration_human = serializers.SerializerMethodField()
    
    class Meta:
        model = ExamResult
        fields = [
            'id', 'exam', 'exam_title', 'user', 'user_name', 'score', 'correct_count',
            'wrong_count', 'unanswered_count', 'status', 'status_name', 'start_time',
            'end_time', 'duration', 'duration_human', 'is_passed', 'certificate',
            'ip_address', 'cheating_detected', 'cheating_reason', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_duration_human(self, obj):
        if obj.duration:
            hours = int(obj.duration // 3600)
            minutes = int((obj.duration % 3600) // 60)
            seconds = int(obj.duration % 60)
            if hours > 0:
                return f"{hours}小时{minutes}分{seconds}秒"
            else:
                return f"{minutes}分{seconds}秒"
        return None


class ExamResultDetailSerializer(serializers.ModelSerializer):
    """考试成绩详情序列化器"""
    
    exam_title = serializers.CharField(source='exam.title', read_only=True)
    exam_detail = ExamSerializer(source='exam', read_only=True)
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_detail = serializers.SerializerMethodField()
    status_name = serializers.CharField(source='get_status_display', read_only=True)
    duration_human = serializers.SerializerMethodField()
    answers_detail = serializers.SerializerMethodField()
    
    class Meta:
        model = ExamResult
        fields = [
            'id', 'exam', 'exam_title', 'exam_detail', 'user', 'user_name', 'user_detail',
            'score', 'correct_count', 'wrong_count', 'unanswered_count', 'status', 'status_name',
            'start_time', 'end_time', 'duration', 'duration_human', 'is_passed', 'certificate',
            'answers', 'answers_detail', 'ip_address', 'cheating_detected', 'cheating_reason',
            'created_at', 'updated_at'
        ]

    def get_user_detail(self, obj):
        from apps.accounts.serializers import UserSerializer
        return UserSerializer(obj.user).data

    def get_duration_human(self, obj):
        if obj.duration:
            hours = int(obj.duration // 3600)
            minutes = int((obj.duration % 3600) // 60)
            seconds = int(obj.duration % 60)
            if hours > 0:
                return f"{hours}小时{minutes}分{seconds}秒"
            else:
                return f"{minutes}分{seconds}秒"
        return None

    def get_answers_detail(self, obj):
        """获取答案详情"""
        answers_detail = []
        for question_id, user_answer in obj.answers.items():
            try:
                question = Question.objects.get(id=question_id)
                is_correct = False
                if question.question_type == 'multiple_choice':
                    user_answers = sorted(user_answer.split(',')) if user_answer else []
                    correct_answers = sorted(question.correct_answer.split(','))
                    is_correct = user_answers == correct_answers
                else:
                    is_correct = user_answer == question.correct_answer
                
                answers_detail.append({
                    'question_id': question_id,
                    'question_content': question.content,
                    'question_type': question.question_type,
                    'user_answer': user_answer,
                    'correct_answer': question.correct_answer,
                    'is_correct': is_correct,
                    'score': question.score if is_correct else 0,
                    'explanation': question.explanation
                })
            except Question.DoesNotExist:
                continue
        return answers_detail


class ExamSubmissionSerializer(serializers.Serializer):
    """考试提交序列化器"""
    
    answers = serializers.JSONField(
        help_text='答案JSON对象，格式：{"question_id": "answer"}'
    )


class ExamQuestionSerializer(serializers.ModelSerializer):
    """考试题目关联序列化器"""
    
    exam_title = serializers.CharField(source='exam.title', read_only=True)
    question_detail = QuestionSerializer(source='question', read_only=True)
    
    class Meta:
        model = ExamQuestion
        fields = [
            'id', 'exam', 'exam_title', 'question', 'question_detail',
            'sort_order', 'score'
        ]
        read_only_fields = ['id']
