from django.db import models
from django.conf import settings
import uuid

class Achievement(models.Model):
    """Achievements that users can earn"""
    ACHIEVEMENT_TYPES = [
        ('upload', 'Upload Milestone'),
        ('quality', 'Quality Contributor'),
        ('engagement', 'Engagement'),
        ('speed', 'Fast Learner'),
        ('variety', 'Subject Variety'),
        ('leadership', 'Leadership'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField()
    achievement_type = models.CharField(max_length=20, choices=ACHIEVEMENT_TYPES)
    
    # Criteria
    criteria = models.JSONField(default=dict, 
                               help_text="Criteria for earning this achievement")
    
    # Reward
    points_reward = models.IntegerField(default=0)
    badge_icon = models.CharField(max_length=50, 
                                 help_text="Font Awesome icon class")
    badge_color = models.CharField(max_length=20, default='#4361ee')
    
    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['achievement_type', 'name']
        indexes = [
            models.Index(fields=['achievement_type']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return self.name

class UserAchievement(models.Model):
    """Achievements earned by users"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                           related_name='achievements')
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    
    # Earned details
    earned_at = models.DateTimeField(auto_now_add=True)
    progress_data = models.JSONField(default=dict, 
                                    help_text="Data at time of earning")
    
    class Meta:
        unique_together = ['user', 'achievement']
        ordering = ['-earned_at']
        indexes = [
            models.Index(fields=['user', 'earned_at']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.achievement.name}"

class MonthlyRanking(models.Model):
    """Monthly rankings for users"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    month = models.DateField(help_text="First day of the month")
    
    # Rankings
    rankings = models.JSONField(default=list, 
                               help_text="List of user rankings for the month")
    
    # Statistics
    total_participants = models.IntegerField(default=0)
    total_contributions = models.IntegerField(default=0)
    
    # Metadata
    is_published = models.BooleanField(default=True)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-month']
        unique_together = ['month']
        indexes = [
            models.Index(fields=['month', 'is_published']),
        ]
    
    def __str__(self):
        return f"Rankings - {self.month.strftime('%B %Y')}"

class FeaturedContent(models.Model):
    """Featured content on Hall of Fame"""
    CONTENT_TYPES = [
        ('note', 'Note'),
        ('video', 'Video'),
        ('quiz', 'Quiz'),
        ('dsa_problem', 'DSA Problem'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField()
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES)
    
    # Content reference
    content_id = models.UUIDField()
    content_url = models.URLField(blank=True)
    
    # Featured by
    featured_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                  null=True, related_name='featured_content')
    
    # Reason for featuring
    reason = models.TextField()
    
    # Duration
    start_date = models.DateField()
    end_date = models.DateField()
    
    # Statistics
    views_count = models.IntegerField(default=0)
    
    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-start_date']
        indexes = [
            models.Index(fields=['content_type', 'is_active']),
            models.Index(fields=['start_date', 'end_date']),
        ]
    
    def __str__(self):
        return f"Featured {self.get_content_type_display()}: {self.title}"

class Recognition(models.Model):
    """Special recognition from faculty/admin"""
    RECOGNITION_TYPES = [
        ('best_note', 'Best Explained Note'),
        ('best_video', 'Best Tutorial Video'),
        ('helpful_contributor', 'Most Helpful Contributor'),
        ('quality_content', 'Consistent Quality Content'),
        ('innovative', 'Innovative Contribution'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                           related_name='recognitions')
    recognition_type = models.CharField(max_length=30, choices=RECOGNITION_TYPES)
    
    # Details
    title = models.CharField(max_length=200)
    description = models.TextField()
    
    # Associated content
    content_type = models.CharField(max_length=20, choices=FeaturedContent.CONTENT_TYPES,
                                   blank=True)
    content_id = models.UUIDField(null=True, blank=True)
    
    # Given by
    given_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                               null=True, related_name='given_recognitions')
    
    # Duration
    valid_from = models.DateField()
    valid_until = models.DateField(null=True, blank=True)
    
    # Reward
    points_awarded = models.IntegerField(default=0)
    
    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['recognition_type']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.user.email}"

class ContributorBadge(models.Model):
    """Badges for contributors"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField()
    
    # Criteria
    min_points = models.IntegerField(default=0)
    min_uploads = models.IntegerField(default=0)
    min_rating = models.FloatField(default=0.0)
    
    # Badge design
    icon = models.CharField(max_length=50, help_text="Font Awesome icon class")
    color = models.CharField(max_length=20)
    level = models.IntegerField(default=1, help_text="Badge level (1-5)")
    
    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['level', 'min_points']
        indexes = [
            models.Index(fields=['level']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} (Level {self.level})"

class UserBadge(models.Model):
    """Badges earned by users"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                           related_name='badges')
    badge = models.ForeignKey(ContributorBadge, on_delete=models.CASCADE)
    
    # Earned details
    earned_at = models.DateTimeField(auto_now_add=True)
    display_order = models.IntegerField(default=0)
    
    class Meta:
        unique_together = ['user', 'badge']
        ordering = ['-badge__level', 'display_order']
        indexes = [
            models.Index(fields=['user', 'earned_at']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.badge.name}"

class HallOfFameStats(models.Model):
    """Statistics for Hall of Fame"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    period = models.DateField(unique=True, help_text="Date for statistics")
    
    # Overall stats
    total_contributors = models.IntegerField(default=0)
    total_contributions = models.IntegerField(default=0)
    total_points_awarded = models.IntegerField(default=0)
    
    # Content stats
    notes_uploaded = models.IntegerField(default=0)
    videos_uploaded = models.IntegerField(default=0)
    questions_added = models.IntegerField(default=0)
    problems_solved = models.IntegerField(default=0)
    
    # Quality stats
    avg_note_rating = models.FloatField(default=0.0)
    avg_video_rating = models.FloatField(default=0.0)
    approval_rate = models.FloatField(default=0.0)
    
    # Top performers
    top_contributors = models.JSONField(default=list, 
                                       help_text="Top 10 contributors of the period")
    most_viewed_content = models.JSONField(default=list,
                                          help_text="Most viewed content")
    
    class Meta:
        ordering = ['-period']
        indexes = [
            models.Index(fields=['period']),
        ]
    
    def __str__(self):
        return f"Stats - {self.period.strftime('%B %Y')}"