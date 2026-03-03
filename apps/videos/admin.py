from django.contrib import admin
from .models import VideoCategory, LearningVideo, VideoPlaylist, VideoViewHistory, VideoRating, VideoComment

@admin.register(VideoCategory)
class VideoCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon')
    search_fields = ('name', 'description')

@admin.register(LearningVideo)
class LearningVideoAdmin(admin.ModelAdmin):
    list_display = ('title', 'uploaded_by', 'semester', 'subject', 'status', 'view_count', 'created_at')
    list_filter = ('status', 'semester', 'video_type', 'quality')
    search_fields = ('title', 'description', 'uploaded_by__email', 'subject')
    readonly_fields = ('file_size', 'view_count', 'like_count', 'download_count', 'average_rating', 'created_at', 'updated_at')
    filter_horizontal = ('categories',)
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'description', 'video_file', 'thumbnail', 'duration')
        }),
        ('Video Info', {
            'fields': ('video_type', 'quality', 'instructor')
        }),
        ('Subject Info', {
            'fields': ('semester', 'subject', 'topic')
        }),
        ('Categories', {
            'fields': ('categories',)
        }),
        ('Uploader', {
            'fields': ('uploaded_by',)
        }),
        ('Status', {
            'fields': ('status', 'rejection_reason', 'reviewed_by', 'reviewed_at')
        }),
        ('AI Content', {
            'fields': ('transcript', 'summary', 'key_points'),
            'classes': ('collapse',)
        }),
        ('Statistics', {
            'fields': ('file_size', 'view_count', 'like_count', 'download_count', 'average_rating'),
            'classes': ('collapse',)
        }),
    )

@admin.register(VideoPlaylist)
class VideoPlaylistAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_by', 'is_public', 'created_at')
    list_filter = ('is_public', 'created_at')
    search_fields = ('name', 'description', 'created_by__email')
    filter_horizontal = ('videos',)
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('name', 'description', 'is_public')
        }),
        ('Creator', {
            'fields': ('created_by',)
        }),
        ('Videos', {
            'fields': ('videos',)
        }),
    )

@admin.register(VideoViewHistory)
class VideoViewHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'video', 'percentage_watched', 'last_updated')
    list_filter = ('last_updated',)
    search_fields = ('user__email', 'video__title', 'session_id')
    readonly_fields = ('watched_seconds', 'total_seconds', 'percentage_watched', 'session_id', 'ip_address', 'started_at', 'last_updated')
    date_hierarchy = 'last_updated'
    
    def has_add_permission(self, request):
        return False

@admin.register(VideoRating)
class VideoRatingAdmin(admin.ModelAdmin):
    list_display = ('video', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('video__title', 'user__email', 'review')
    readonly_fields = ('created_at', 'updated_at')
    
    def has_add_permission(self, request):
        return False

@admin.register(VideoComment)
class VideoCommentAdmin(admin.ModelAdmin):
    list_display = ('video', 'user', 'timestamp', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('video__title', 'user__email', 'comment')
    readonly_fields = ('created_at', 'updated_at')
    
    def has_add_permission(self, request):
        return False