from django.contrib import admin
from .models import Achievement, UserAchievement, MonthlyRanking, FeaturedContent, Recognition, ContributorBadge, UserBadge, HallOfFameStats

@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ('name', 'achievement_type', 'points_reward', 'is_active')
    list_filter = ('achievement_type', 'is_active')
    search_fields = ('name', 'description')
    list_editable = ('is_active', 'points_reward')
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('name', 'description', 'achievement_type', 'is_active')
        }),
        ('Criteria', {
            'fields': ('criteria',)
        }),
        ('Reward', {
            'fields': ('points_reward', 'badge_icon', 'badge_color')
        }),
    )

@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ('user', 'achievement', 'earned_at')
    list_filter = ('earned_at', 'achievement__achievement_type')
    search_fields = ('user__email', 'achievement__name')
    readonly_fields = ('earned_at', 'progress_data')
    date_hierarchy = 'earned_at'
    
    def has_add_permission(self, request):
        return False

@admin.register(MonthlyRanking)
class MonthlyRankingAdmin(admin.ModelAdmin):
    list_display = ('month', 'total_participants', 'total_contributions', 'is_published', 'published_at')
    list_filter = ('is_published', 'month')
    readonly_fields = ('rankings', 'total_participants', 'total_contributions', 'created_at', 'updated_at')
    date_hierarchy = 'month'

@admin.register(FeaturedContent)
class FeaturedContentAdmin(admin.ModelAdmin):
    list_display = ('title', 'content_type', 'start_date', 'end_date', 'is_active', 'views_count')
    list_filter = ('content_type', 'is_active', 'start_date', 'end_date')
    search_fields = ('title', 'description', 'reason')
    readonly_fields = ('views_count', 'created_at')
    date_hierarchy = 'start_date'
    
    fieldsets = (
        ('Content Info', {
            'fields': ('title', 'description', 'content_type', 'content_id', 'content_url')
        }),
        ('Featured Info', {
            'fields': ('featured_by', 'reason', 'is_active')
        }),
        ('Duration', {
            'fields': ('start_date', 'end_date')
        }),
        ('Statistics', {
            'fields': ('views_count',),
            'classes': ('collapse',)
        }),
    )

@admin.register(Recognition)
class RecognitionAdmin(admin.ModelAdmin):
    list_display = ('user', 'recognition_type', 'title', 'is_active', 'valid_from')
    list_filter = ('recognition_type', 'is_active', 'valid_from')
    search_fields = ('user__email', 'title', 'description')
    readonly_fields = ('created_at',)
    date_hierarchy = 'valid_from'
    
    fieldsets = (
        ('Recognition Info', {
            'fields': ('user', 'recognition_type', 'title', 'description')
        }),
        ('Associated Content', {
            'fields': ('content_type', 'content_id')
        }),
        ('Given By', {
            'fields': ('given_by',)
        }),
        ('Duration', {
            'fields': ('valid_from', 'valid_until')
        }),
        ('Reward', {
            'fields': ('points_awarded',)
        }),
        ('Status', {
            'fields': ('is_active', 'created_at')
        }),
    )

@admin.register(ContributorBadge)
class ContributorBadgeAdmin(admin.ModelAdmin):
    list_display = ('name', 'level', 'min_points', 'min_uploads', 'min_rating', 'is_active')
    list_filter = ('level', 'is_active')
    search_fields = ('name', 'description')
    list_editable = ('is_active', 'level')
    
    fieldsets = (
        ('Badge Info', {
            'fields': ('name', 'description', 'level', 'is_active')
        }),
        ('Criteria', {
            'fields': ('min_points', 'min_uploads', 'min_rating')
        }),
        ('Design', {
            'fields': ('icon', 'color')
        }),
    )

@admin.register(UserBadge)
class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ('user', 'badge', 'earned_at')
    list_filter = ('earned_at', 'badge__level')
    search_fields = ('user__email', 'badge__name')
    readonly_fields = ('earned_at',)
    date_hierarchy = 'earned_at'
    
    def has_add_permission(self, request):
        return False

@admin.register(HallOfFameStats)
class HallOfFameStatsAdmin(admin.ModelAdmin):
    list_display = ('period', 'total_contributors', 'total_contributions', 'notes_uploaded', 'videos_uploaded')
    readonly_fields = ('period', 'total_contributors', 'total_contributions', 'notes_uploaded', 
                      'videos_uploaded', 'questions_added', 'problems_solved', 'avg_note_rating',
                      'avg_video_rating', 'approval_rate', 'top_contributors', 'most_viewed_content')
    date_hierarchy = 'period'
    
    def has_add_permission(self, request):
        return False