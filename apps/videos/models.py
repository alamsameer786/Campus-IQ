from django.db import models
from django.conf import settings
import uuid

def video_upload_path(instance, filename):
    """Generate upload path for video files"""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join('videos', str(instance.semester), filename)

class VideoCategory(models.Model):
    """Categories for videos"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, 
                           help_text="Font Awesome icon class")
    
    class Meta:
        ordering = ['name']
        verbose_name_plural = 'video categories'
    
    def __str__(self):
        return self.name

class LearningVideo(models.Model):
    """Learning videos uploaded by users"""
    VIDEO_TYPES = [
        ('lecture', 'Lecture'),
        ('tutorial', 'Tutorial'),
        ('explanation', 'Concept Explanation'),
        ('problem_solving', 'Problem Solving'),
        ('summary', 'Topic Summary'),
    ]
    
    QUALITY_LEVELS = [
        ('low', 'Low Quality'),
        ('medium', 'Medium Quality'),
        ('high', 'High Quality'),
        ('excellent', 'Excellent Quality'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=300)
    description = models.TextField()
    
    # Video file
    video_file = models.FileField(
        upload_to=video_upload_path,
        help_text="Upload video file (MP4, AVI, MOV, etc.)"
    )
    thumbnail = models.ImageField(
        upload_to='video_thumbnails/',
        null=True,
        blank=True,
        help_text="Thumbnail image for video"
    )
    
    # Video metadata
    duration = models.IntegerField(help_text="Duration in seconds")
    file_size = models.IntegerField(help_text="File size in bytes")
    video_type = models.CharField(max_length=20, choices=VIDEO_TYPES, default='tutorial')
    quality = models.CharField(max_length=20, choices=QUALITY_LEVELS, default='medium')
    
    # Subject information
    semester = models.IntegerField()
    subject = models.CharField(max_length=200)
    topic = models.CharField(max_length=200, blank=True)
    
    # Categorization
    categories = models.ManyToManyField(VideoCategory, related_name='videos', blank=True)
    
    # Uploader information
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                  related_name='uploaded_videos')
    instructor = models.CharField(max_length=100, blank=True, 
                                 help_text="Name of instructor in video")
    
    # Status
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ], default='pending')
    
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                  null=True, blank=True, related_name='reviewed_videos')
    rejection_reason = models.TextField(blank=True)
    
    # AI-generated content
    transcript = models.TextField(blank=True, help_text="Auto-generated transcript")
    summary = models.TextField(blank=True, help_text="AI-generated summary")
    key_points = models.JSONField(default=list, blank=True, 
                                 help_text="Key points from video")
    
    # Statistics
    view_count = models.IntegerField(default=0)
    like_count = models.IntegerField(default=0)
    download_count = models.IntegerField(default=0)
    average_rating = models.FloatField(default=0.0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['semester']),
            models.Index(fields=['uploaded_by']),
            models.Index(fields=['video_type']),
            models.Index(fields=['view_count']),
            models.Index(fields=['average_rating']),
        ]
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        # Calculate file size if file is uploaded
        if self.video_file and not self.file_size:
            self.file_size = self.video_file.size
        
        super().save(*args, **kwargs)
    
    def format_duration(self):
        """Format duration as HH:MM:SS"""
        hours = self.duration // 3600
        minutes = (self.duration % 3600) // 60
        seconds = self.duration % 60
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes:02d}:{seconds:02d}"
    
    def format_file_size(self):
        """Convert bytes to human readable format"""
        size = self.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    def get_embed_url(self):
        """Get embed URL for video (if external)"""
        # For uploaded files, we'll serve directly
        if self.video_file:
            return self.video_file.url
        return None

class VideoPlaylist(models.Model):
    """Playlist for organizing videos"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Owner
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                 related_name='created_playlists')
    
    # Videos
    videos = models.ManyToManyField(LearningVideo, through='PlaylistVideo', 
                                   related_name='playlists')
    
    # Visibility
    is_public = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['created_by']),
            models.Index(fields=['is_public']),
        ]
    
    def __str__(self):
        return self.name

class PlaylistVideo(models.Model):
    """Intermediate model for playlist videos"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    playlist = models.ForeignKey(VideoPlaylist, on_delete=models.CASCADE)
    video = models.ForeignKey(LearningVideo, on_delete=models.CASCADE)
    order = models.IntegerField(default=0)
    added_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['order']
        unique_together = ['playlist', 'video']

class VideoViewHistory(models.Model):
    """Track video views"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    video = models.ForeignKey(LearningVideo, on_delete=models.CASCADE)
    
    # View details
    watched_seconds = models.IntegerField(default=0)
    total_seconds = models.IntegerField(default=0)
    percentage_watched = models.FloatField(default=0.0)
    
    # Session
    session_id = models.CharField(max_length=100)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    # Timestamps
    started_at = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-last_updated']
        indexes = [
            models.Index(fields=['user', 'video']),
            models.Index(fields=['video', 'percentage_watched']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.video.title}"

class VideoRating(models.Model):
    """Ratings for videos"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    video = models.ForeignKey(LearningVideo, on_delete=models.CASCADE)
    
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    review = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'video']
        indexes = [
            models.Index(fields=['video', 'rating']),
        ]
    
    def __str__(self):
        return f"{self.rating} stars - {self.video.title}"

class VideoComment(models.Model):
    """Comments on videos"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    video = models.ForeignKey(LearningVideo, on_delete=models.CASCADE)
    
    comment = models.TextField()
    timestamp = models.IntegerField(default=0, help_text="Timestamp in seconds")
    
    # For threaded comments
    parent = models.ForeignKey('self', on_delete=models.CASCADE, 
                              null=True, blank=True, related_name='replies')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['timestamp', 'created_at']
        indexes = [
            models.Index(fields=['video', 'timestamp']),
        ]
    
    def __str__(self):
        return f"Comment by {self.user.email} on {self.video.title}"