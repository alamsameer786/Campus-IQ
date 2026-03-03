from django.contrib import admin
from .models import QuizTemplate, QuestionBank, GeneratedQuiz, QuizAttempt

@admin.register(QuizTemplate)
class QuizTemplateAdmin(admin.ModelAdmin):
    list_display = ('name', 'semester', 'subject', 'difficulty', 'total_questions', 'is_active')
    list_filter = ('semester', 'difficulty', 'is_active')
    search_fields = ('name', 'subject', 'topic', 'description')
    list_editable = ('is_active',)
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('name', 'description', 'is_active')
        }),
        ('Subject Info', {
            'fields': ('semester', 'subject', 'topic')
        }),
        ('Configuration', {
            'fields': ('difficulty', 'total_questions', 'time_limit')
        }),
        ('Question Distribution', {
            'fields': ('mcq_count', 'tf_count', 'short_count'),
            'classes': ('collapse',)
        }),
        ('Creator', {
            'fields': ('created_by',),
            'classes': ('collapse',)
        }),
    )

@admin.register(QuestionBank)
class QuestionBankAdmin(admin.ModelAdmin):
    list_display = ('question_text', 'question_type', 'difficulty', 'semester', 'subject', 'is_approved', 'usage_count')
    list_filter = ('question_type', 'difficulty', 'semester', 'is_approved')
    search_fields = ('question_text', 'subject', 'topic')
    list_editable = ('is_approved',)
    readonly_fields = ('usage_count', 'created_at')
    
    fieldsets = (
        ('Question Info', {
            'fields': ('question_text', 'question_type', 'difficulty', 'explanation')
        }),
        ('Subject Info', {
            'fields': ('semester', 'subject', 'topic')
        }),
        ('MCQ Options', {
            'fields': ('option_a', 'option_b', 'option_c', 'option_d', 'correct_answer'),
            'classes': ('collapse',)
        }),
        ('True/False', {
            'fields': ('is_true',),
            'classes': ('collapse',)
        }),
        ('Short Answer', {
            'fields': ('expected_answer', 'keywords'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_by', 'is_approved', 'approved_by', 'usage_count', 'created_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(GeneratedQuiz)
class GeneratedQuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'generated_by', 'semester', 'subject', 'difficulty', 'is_completed', 'generated_at')
    list_filter = ('semester', 'difficulty', 'is_completed', 'generated_at')
    search_fields = ('title', 'subject', 'generated_by__email')
    readonly_fields = ('generated_at', 'started_at', 'completed_at', 'questions')
    date_hierarchy = 'generated_at'

@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'quiz', 'is_completed', 'started_at', 'completed_at')
    list_filter = ('is_completed', 'started_at')
    search_fields = ('user__email', 'quiz__title')
    readonly_fields = ('started_at', 'completed_at', 'answers', 'current_question')
    date_hierarchy = 'started_at'
    
    def has_add_permission(self, request):
        return False