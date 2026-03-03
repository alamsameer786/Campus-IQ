from django.contrib import admin
from .models import Subject, Note, NoteRating, NoteComment, DownloadHistory

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'semester', 'created_at')
    list_filter = ('semester',)
    search_fields = ('name', 'code', 'description')
    ordering = ('semester', 'name')

@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('title', 'uploaded_by', 'subject', 'semester', 'status', 'download_count', 'created_at')
    list_filter = ('status', 'semester', 'difficulty', 'subject')
    search_fields = ('title', 'description', 'uploaded_by__email')
    readonly_fields = ('file_size', 'file_type', 'download_count', 'view_count', 'created_at', 'updated_at')
    date_hierarchy = 'created_at'
    filter_horizontal = ('tags',)
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'description', 'file', 'uploaded_by', 'subject')
        }),
        ('Metadata', {
            'fields': ('semester', 'difficulty', 'tags', 'status', 'rejection_reason')
        }),
        ('AI Content', {
            'fields': ('summary', 'key_points', 'important_questions'),
            'classes': ('collapse',)
        }),
        ('Statistics', {
            'fields': ('file_size', 'file_type', 'download_count', 'view_count', 'rating', 'rating_count'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'reviewed_at', 'reviewed_by'),
            'classes': ('collapse',)
        }),
    )

@admin.register(NoteRating)
class NoteRatingAdmin(admin.ModelAdmin):
    list_display = ('note', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('note__title', 'user__email', 'feedback')
    readonly_fields = ('created_at',)

@admin.register(NoteComment)
class NoteCommentAdmin(admin.ModelAdmin):
    list_display = ('note', 'user', 'is_helpful', 'created_at')
    list_filter = ('is_helpful', 'created_at')
    search_fields = ('note__title', 'user__email', 'comment')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(DownloadHistory)
class DownloadHistoryAdmin(admin.ModelAdmin):
    list_display = ('note', 'user', 'downloaded_at')
    list_filter = ('downloaded_at',)
    search_fields = ('note__title', 'user__email')
    readonly_fields = ('downloaded_at',)
    date_hierarchy = 'downloaded_at'
    
    def has_add_permission(self, request):
        return False