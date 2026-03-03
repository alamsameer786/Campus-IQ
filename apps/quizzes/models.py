from django.db import models
from django.conf import settings
import uuid

class QuizTemplate(models.Model):
    """Template for generating quizzes"""
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Subject information
    semester = models.IntegerField()
    subject = models.CharField(max_length=200)
    topic = models.CharField(max_length=200, blank=True)
    
    # Configuration
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='medium')
    total_questions = models.IntegerField(default=10)
    time_limit = models.IntegerField(default=30, help_text="Time limit in minutes")
    
    # Question distribution
    mcq_count = models.IntegerField(default=5)
    tf_count = models.IntegerField(default=3)
    short_count = models.IntegerField(default=2)
    
    # Metadata
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, 
                                 null=True, related_name='created_quizzes')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['semester', 'subject', 'difficulty']
        indexes = [
            models.Index(fields=['semester', 'subject']),
            models.Index(fields=['difficulty']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.difficulty})"

class QuestionBank(models.Model):
    """Bank of questions for quiz generation"""
    QUESTION_TYPES = [
        ('mcq', 'Multiple Choice'),
        ('tf', 'True/False'),
        ('short', 'Short Answer'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    question_text = models.TextField()
    question_type = models.CharField(max_length=10, choices=QUESTION_TYPES)
    difficulty = models.CharField(max_length=10, choices=QuizTemplate.DIFFICULTY_CHOICES)
    
    # Subject information
    semester = models.IntegerField()
    subject = models.CharField(max_length=200)
    topic = models.CharField(max_length=200, blank=True)
    
    # For MCQ
    option_a = models.TextField(blank=True)
    option_b = models.TextField(blank=True)
    option_c = models.TextField(blank=True)
    option_d = models.TextField(blank=True)
    correct_answer = models.CharField(max_length=1, choices=[
        ('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')
    ], blank=True)
    
    # For True/False
    is_true = models.BooleanField(default=True)
    
    # For Short Answer
    expected_answer = models.TextField(blank=True)
    keywords = models.JSONField(default=list, blank=True, 
                               help_text="Keywords that should be in answer")
    
    # Explanation
    explanation = models.TextField(blank=True, help_text="Detailed explanation of answer")
    
    # Metadata
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, 
                                 null=True, related_name='created_questions')
    created_at = models.DateTimeField(auto_now_add=True)
    usage_count = models.IntegerField(default=0)
    is_approved = models.BooleanField(default=False)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, 
                                  null=True, blank=True, related_name='approved_questions')
    
    class Meta:
        ordering = ['semester', 'subject', 'difficulty']
        indexes = [
            models.Index(fields=['question_type']),
            models.Index(fields=['difficulty']),
            models.Index(fields=['is_approved']),
            models.Index(fields=['semester', 'subject']),
        ]
    
    def __str__(self):
        return f"{self.question_text[:50]}... ({self.question_type})"

class GeneratedQuiz(models.Model):
    """Instance of a generated quiz"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Source template
    template = models.ForeignKey(QuizTemplate, on_delete=models.CASCADE, 
                               related_name='generated_quizzes')
    
    # Quiz configuration
    semester = models.IntegerField()
    subject = models.CharField(max_length=200)
    topic = models.CharField(max_length=200, blank=True)
    difficulty = models.CharField(max_length=10, choices=QuizTemplate.DIFFICULTY_CHOICES)
    
    # Questions
    questions = models.JSONField(default=list, help_text="List of question IDs")
    
    # Session info
    generated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                   related_name='generated_quizzes')
    generated_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Timing
    time_limit = models.IntegerField(default=30)
    time_taken = models.IntegerField(default=0, help_text="Time taken in seconds")
    
    # Results (no storage of scores, just completion status)
    is_completed = models.BooleanField(default=False)
    total_questions = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['-generated_at']
        indexes = [
            models.Index(fields=['generated_by', 'generated_at']),
            models.Index(fields=['is_completed']),
            models.Index(fields=['semester', 'subject']),
        ]
    
    def __str__(self):
        return f"Quiz: {self.title} ({self.generated_by.email})"

class QuizAttempt(models.Model):
    """User attempt for a quiz (no score storage)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quiz = models.ForeignKey(GeneratedQuiz, on_delete=models.CASCADE, 
                           related_name='attempts')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    
    # Answers storage
    answers = models.JSONField(default=dict, 
                              help_text="Dictionary of question_id: answer")
    
    # Timing
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Completion status
    is_completed = models.BooleanField(default=False)
    current_question = models.IntegerField(default=0)
    
    class Meta:
        unique_together = ['quiz', 'user']
        indexes = [
            models.Index(fields=['user', 'started_at']),
            models.Index(fields=['is_completed']),
        ]
    
    def __str__(self):
        return f"Attempt: {self.user.email} - {self.quiz.title}"