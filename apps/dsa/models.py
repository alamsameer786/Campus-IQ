from django.db import models
from django.conf import settings
import uuid

class DSATopic(models.Model):
    """DSA Topics"""
    TOPIC_CATEGORIES = [
        ('basic', 'Basic Data Structures'),
        ('advanced', 'Advanced Data Structures'),
        ('algorithms', 'Algorithms'),
        ('problems', 'Practice Problems'),
    ]
    
    DIFFICULTY_LEVELS = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    category = models.CharField(max_length=20, choices=TOPIC_CATEGORIES)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_LEVELS)
    
    # Content
    description = models.TextField()
    theory_content = models.TextField(help_text="Detailed theory explanation")
    visual_explanation = models.TextField(blank=True, help_text="Visual/Diagram explanation")
    
    # Examples
    code_examples = models.JSONField(default=list, 
                                    help_text="List of code examples with language")
    real_world_use = models.TextField(blank=True, 
                                     help_text="Real-world applications")
    
    # Complexity analysis
    time_complexity = models.CharField(max_length=100)
    space_complexity = models.CharField(max_length=100)
    best_use_case = models.TextField(blank=True)
    
    # Metadata
    order = models.IntegerField(default=0, help_text="Order in which topic appears")
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Relationships
    prerequisites = models.ManyToManyField('self', symmetrical=False, 
                                         blank=True, related_name='required_for')
    
    class Meta:
        ordering = ['order', 'title']
        indexes = [
            models.Index(fields=['category']),
            models.Index(fields=['difficulty']),
            models.Index(fields=['is_published']),
            models.Index(fields=['slug']),
        ]
    
    def __str__(self):
        return f"{self.title} ({self.get_difficulty_display()})"
    
    def get_absolute_url(self):
        return f"/dsa/topics/{self.slug}/"

class DSAProblem(models.Model):
    """Practice problems for DSA"""
    PROBLEM_TYPES = [
        ('mcq', 'Multiple Choice'),
        ('coding', 'Coding Problem'),
        ('conceptual', 'Conceptual'),
        ('implementation', 'Implementation'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    problem_text = models.TextField()
    problem_type = models.CharField(max_length=20, choices=PROBLEM_TYPES)
    difficulty = models.CharField(max_length=20, choices=DSATopic.DIFFICULTY_LEVELS)
    
    # Topic relationship
    topics = models.ManyToManyField(DSATopic, related_name='problems')
    
    # For MCQ
    options = models.JSONField(default=list, blank=True, 
                              help_text="List of options for MCQ")
    correct_option = models.IntegerField(null=True, blank=True, 
                                        help_text="Index of correct option (0-based)")
    
    # For coding problems
    input_format = models.TextField(blank=True)
    output_format = models.TextField(blank=True)
    constraints = models.TextField(blank=True)
    sample_input = models.TextField(blank=True)
    sample_output = models.TextField(blank=True)
    test_cases = models.JSONField(default=list, blank=True, 
                                 help_text="List of test cases")
    starter_code = models.JSONField(default=dict, blank=True,
                                   help_text="Starter code in different languages")
    
    # Solution
    solution_explanation = models.TextField()
    solution_code = models.JSONField(default=dict, blank=True,
                                    help_text="Solution code in different languages")
    complexity_analysis = models.TextField(blank=True)
    
    # Hints
    hints = models.JSONField(default=list, blank=True, 
                            help_text="List of hints for the problem")
    
    # Metadata
    is_published = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                 null=True, related_name='created_dsa_problems')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['difficulty', 'title']
        indexes = [
            models.Index(fields=['problem_type']),
            models.Index(fields=['difficulty']),
            models.Index(fields=['is_published']),
        ]
    
    def __str__(self):
        return f"{self.title} ({self.get_difficulty_display()})"

class LearningPath(models.Model):
    """Structured learning path for DSA"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField()
    difficulty = models.CharField(max_length=20, choices=DSATopic.DIFFICULTY_LEVELS)
    
    # Structure
    topics = models.ManyToManyField(DSATopic, through='LearningPathTopic', 
                                   related_name='learning_paths')
    
    # Metadata
    estimated_hours = models.IntegerField(default=20)
    is_recommended = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['difficulty', 'name']
        indexes = [
            models.Index(fields=['difficulty']),
            models.Index(fields=['is_recommended']),
        ]
    
    def __str__(self):
        return self.name

class LearningPathTopic(models.Model):
    """Intermediate model for learning path topics"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    learning_path = models.ForeignKey(LearningPath, on_delete=models.CASCADE)
    topic = models.ForeignKey(DSATopic, on_delete=models.CASCADE)
    order = models.IntegerField(default=0)
    
    # Recommended problems for this topic in this path
    recommended_problems = models.ManyToManyField(DSAProblem, blank=True)
    
    class Meta:
        ordering = ['order']
        unique_together = ['learning_path', 'topic']

class UserProgress(models.Model):
    """Track user progress in DSA learning"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                           related_name='dsa_progress')
    topic = models.ForeignKey(DSATopic, on_delete=models.CASCADE)
    
    # Progress tracking
    status = models.CharField(max_length=20, choices=[
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ], default='not_started')
    
    # Completion details
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    time_spent = models.IntegerField(default=0, help_text="Time spent in minutes")
    
    # Problem attempts
    problems_attempted = models.IntegerField(default=0)
    problems_solved = models.IntegerField(default=0)
    
    # Notes
    user_notes = models.TextField(blank=True)
    
    # Learning path context
    learning_path = models.ForeignKey(LearningPath, on_delete=models.SET_NULL,
                                    null=True, blank=True)
    
    class Meta:
        unique_together = ['user', 'topic']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.topic.title}"

class ProblemAttempt(models.Model):
    """User attempts on DSA problems"""
    ATTEMPT_STATUS = [
        ('attempted', 'Attempted'),
        ('solved', 'Solved'),
        ('failed', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    problem = models.ForeignKey(DSAProblem, on_delete=models.CASCADE)
    
    # Attempt details
    status = models.CharField(max_length=20, choices=ATTEMPT_STATUS, default='attempted')
    user_code = models.TextField(blank=True, help_text="User's submitted code")
    language = models.CharField(max_length=50, blank=True)
    
    # For MCQ/conceptual
    user_answer = models.TextField(blank=True)
    is_correct = models.BooleanField(default=False)
    
    # Execution results
    test_cases_passed = models.IntegerField(default=0)
    total_test_cases = models.IntegerField(default=0)
    
    # Metadata
    attempt_number = models.IntegerField(default=1)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    time_taken = models.IntegerField(default=0, help_text="Time taken in seconds")
    
    # Feedback
    feedback = models.TextField(blank=True)
    hints_used = models.JSONField(default=list, blank=True)
    
    class Meta:
        ordering = ['-started_at']
        indexes = [
            models.Index(fields=['user', 'problem']),
            models.Index(fields=['status']),
            models.Index(fields=['started_at']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.problem.title}"

class CodeExecution(models.Model):
    """Code execution for practice problems"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    problem = models.ForeignKey(DSAProblem, on_delete=models.CASCADE, null=True, blank=True)
    
    # Code details
    code = models.TextField()
    language = models.CharField(max_length=50)
    stdin = models.TextField(blank=True)
    
    # Execution results
    stdout = models.TextField(blank=True)
    stderr = models.TextField(blank=True)
    execution_time = models.FloatField(null=True, blank=True)
    memory_used = models.FloatField(null=True, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('error', 'Error'),
        ('timeout', 'Timeout'),
    ], default='pending')
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['status']),
        ]

class VideoTutorial(models.Model):
    """Video tutorials for DSA topics"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    youtube_url = models.URLField()
    duration = models.IntegerField(help_text="Duration in seconds")
    
    # Topic relationship
    topics = models.ManyToManyField(DSATopic, related_name='videos')
    
    # Metadata
    instructor = models.CharField(max_length=100)
    language = models.CharField(max_length=50, default='English')
    quality = models.CharField(max_length=20, choices=[
        ('beginner', 'Beginner Friendly'),
        ('detailed', 'Detailed Explanation'),
        ('advanced', 'Advanced Concepts'),
    ])
    
    is_approved = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['title']
        indexes = [
            models.Index(fields=['quality']),
            models.Index(fields=['is_approved']),
        ]
    
    def __str__(self):
        return self.title
    
    def get_embed_url(self):
        """Convert YouTube URL to embed URL"""
        if 'youtube.com/watch?v=' in self.youtube_url:
            video_id = self.youtube_url.split('v=')[1].split('&')[0]
            return f"https://www.youtube.com/embed/{video_id}"
        elif 'youtu.be/' in self.youtube_url:
            video_id = self.youtube_url.split('youtu.be/')[1].split('?')[0]
            return f"https://www.youtube.com/embed/{video_id}"
        return self.youtube_url