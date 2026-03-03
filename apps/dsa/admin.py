from django.contrib import admin
from .models import DSATopic, DSAProblem, LearningPath, UserProgress, ProblemAttempt, CodeExecution, VideoTutorial

@admin.register(DSATopic)
class DSATopicAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'difficulty', 'order', 'is_published')
    list_filter = ('category', 'difficulty', 'is_published')
    search_fields = ('title', 'description', 'theory_content')
    list_editable = ('order', 'is_published')
    filter_horizontal = ('prerequisites',)
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'slug', 'category', 'difficulty', 'order', 'is_published')
        }),
        ('Content', {
            'fields': ('description', 'theory_content', 'visual_explanation', 'code_examples', 'real_world_use')
        }),
        ('Complexity', {
            'fields': ('time_complexity', 'space_complexity', 'best_use_case'),
            'classes': ('collapse',)
        }),
        ('Prerequisites', {
            'fields': ('prerequisites',),
            'classes': ('collapse',)
        }),
    )

@admin.register(DSAProblem)
class DSAProblemAdmin(admin.ModelAdmin):
    list_display = ('title', 'problem_type', 'difficulty', 'is_published', 'created_at')
    list_filter = ('problem_type', 'difficulty', 'is_published')
    search_fields = ('title', 'problem_text', 'solution_explanation')
    filter_horizontal = ('topics',)
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'problem_text', 'problem_type', 'difficulty', 'is_published')
        }),
        ('Topics', {
            'fields': ('topics',)
        }),
        ('MCQ Options', {
            'fields': ('options', 'correct_option'),
            'classes': ('collapse',)
        }),
        ('Coding Problem', {
            'fields': ('input_format', 'output_format', 'constraints', 'sample_input', 'sample_output', 'test_cases', 'starter_code'),
            'classes': ('collapse',)
        }),
        ('Solution', {
            'fields': ('solution_explanation', 'solution_code', 'complexity_analysis', 'hints')
        }),
        ('Metadata', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(LearningPath)
class LearningPathAdmin(admin.ModelAdmin):
    list_display = ('name', 'difficulty', 'estimated_hours', 'is_recommended')
    list_filter = ('difficulty', 'is_recommended')
    search_fields = ('name', 'description')
    filter_horizontal = ('topics',)

@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'topic', 'status', 'started_at', 'completed_at', 'problems_solved')
    list_filter = ('status', 'learning_path')
    search_fields = ('user__email', 'topic__title')
    readonly_fields = ('started_at', 'completed_at')

@admin.register(ProblemAttempt)
class ProblemAttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'problem', 'status', 'started_at', 'time_taken', 'test_cases_passed')
    list_filter = ('status', 'language', 'started_at')
    search_fields = ('user__email', 'problem__title')
    readonly_fields = ('started_at', 'completed_at')
    date_hierarchy = 'started_at'

@admin.register(CodeExecution)
class CodeExecutionAdmin(admin.ModelAdmin):
    list_display = ('user', 'language', 'status', 'created_at', 'execution_time')
    list_filter = ('language', 'status', 'created_at')
    search_fields = ('user__email', 'code')
    readonly_fields = ('created_at', 'stdout', 'stderr', 'execution_time', 'memory_used')
    date_hierarchy = 'created_at'
    
    def has_add_permission(self, request):
        return False

@admin.register(VideoTutorial)
class VideoTutorialAdmin(admin.ModelAdmin):
    list_display = ('title', 'instructor', 'duration', 'quality', 'is_approved')
    list_filter = ('quality', 'language', 'is_approved')
    search_fields = ('title', 'description', 'instructor')
    filter_horizontal = ('topics',)
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'description', 'youtube_url', 'duration')
        }),
        ('Topics', {
            'fields': ('topics',)
        }),
        ('Metadata', {
            'fields': ('instructor', 'language', 'quality', 'is_approved')
        }),
    )