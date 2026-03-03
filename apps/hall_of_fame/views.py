from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum, Avg, Q
from django.core.paginator import Paginator
from datetime import datetime, timedelta

from .models import (Achievement, UserAchievement, MonthlyRanking, 
                    FeaturedContent, Recognition, ContributorBadge, 
                    UserBadge, HallOfFameStats)
from apps.accounts.models import User
from apps.notes.models import Note
from apps.videos.models import LearningVideo

@login_required
def hall_of_fame(request):
    """Main Hall of Fame page"""
    # Get current month's rankings
    current_month = datetime.now().replace(day=1).date()
    monthly_ranking = MonthlyRanking.objects.filter(
        month=current_month,
        is_published=True
    ).first()
    
    # Get featured content
    featured_content = FeaturedContent.objects.filter(
        is_active=True,
        start_date__lte=datetime.now().date(),
        end_date__gte=datetime.now().date()
    ).order_by('-start_date')[:5]
    
    # Get recent recognitions
    recent_recognitions = Recognition.objects.filter(
        is_active=True,
        valid_from__lte=datetime.now().date(),
        valid_until__gte=datetime.now().date() if Q(valid_until__isnull=False) else Q()
    ).select_related('user').order_by('-created_at')[:10]
    
    # Get top contributors (all time)
    top_contributors = User.objects.annotate(
        total_contributions=Count('uploaded_notes') + Count('uploaded_videos'),
        avg_note_rating=Avg('uploaded_notes__rating'),
        avg_video_rating=Avg('uploaded_videos__average_rating')
    ).filter(
        total_contributions__gt=0
    ).order_by('-contribution_points')[:10]
    
    # Get recent achievements
    recent_achievements = UserAchievement.objects.select_related(
        'user', 'achievement'
    ).order_by('-earned_at')[:15]
    
    context = {
        'monthly_ranking': monthly_ranking,
        'featured_content': featured_content,
        'recent_recognitions': recent_recognitions,
        'top_contributors': top_contributors,
        'recent_achievements': recent_achievements,
    }
    return render(request, 'hall_of_fame/index.html', context)

@login_required
def top_contributors(request):
    """List of top contributors"""
    time_period = request.GET.get('period', 'all')
    
    # Filter based on time period
    if time_period == 'month':
        start_date = datetime.now().replace(day=1).date()
        end_date = (start_date + timedelta(days=32)).replace(day=1)
        
        # Get users with contributions in this month
        contributors = User.objects.annotate(
            monthly_contributions=Count('uploaded_notes', 
                                      filter=Q(uploaded_notes__created_at__gte=start_date)) +
                               Count('uploaded_videos', 
                                   filter=Q(uploaded_videos__created_at__gte=start_date)),
            monthly_points=Sum('uploaded_notes__download_count', 
                             filter=Q(uploaded_notes__created_at__gte=start_date)) * 1 +
                          Sum('uploaded_videos__view_count', 
                            filter=Q(uploaded_videos__created_at__gte=start_date)) * 0.5
        ).filter(
            monthly_contributions__gt=0
        ).order_by('-monthly_points', '-monthly_contributions')
    
    elif time_period == 'week':
        start_date = datetime.now().date() - timedelta(days=7)
        
        contributors = User.objects.annotate(
            weekly_contributions=Count('uploaded_notes', 
                                     filter=Q(uploaded_notes__created_at__gte=start_date)) +
                              Count('uploaded_videos', 
                                  filter=Q(uploaded_videos__created_at__gte=start_date))
        ).filter(
            weekly_contributions__gt=0
        ).order_by('-weekly_contributions', '-contribution_points')
    
    else:  # all time
        contributors = User.objects.annotate(
            total_contributions=Count('uploaded_notes') + Count('uploaded_videos'),
            avg_rating=(Avg('uploaded_notes__rating') + Avg('uploaded_videos__average_rating')) / 2
        ).filter(
            total_contributions__gt=0
        ).order_by('-contribution_points', '-total_contributions', '-avg_rating')
    
    # Pagination
    paginator = Paginator(contributors, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'contributors': page_obj,
        'period': time_period,
        'periods': [
            ('all', 'All Time'),
            ('month', 'This Month'),
            ('week', 'This Week'),
        ],
    }
    return render(request, 'hall_of_fame/top_contributors.html', context)

@login_required
def contributor_detail(request, user_id):
    """View contributor details"""
    contributor = get_object_or_404(User, id=user_id)
    
    # Get contributor stats
    notes_count = contributor.uploaded_notes.count()
    videos_count = contributor.uploaded_videos.count()
    
    # Get average ratings
    avg_note_rating = contributor.uploaded_notes.aggregate(
        avg=Avg('rating')
    )['avg'] or 0
    
    avg_video_rating = contributor.uploaded_videos.aggregate(
        avg=Avg('average_rating')
    )['avg'] or 0
    
    # Get total views/downloads
    total_views = contributor.uploaded_videos.aggregate(
        total=Sum('view_count')
    )['total'] or 0
    
    total_downloads = contributor.uploaded_notes.aggregate(
        total=Sum('download_count')
    )['total'] or 0
    
    # Get achievements
    achievements = contributor.achievements.select_related('achievement').all()
    
    # Get recognitions
    recognitions = contributor.recognitions.filter(is_active=True)
    
    # Get badges
    badges = contributor.badges.select_related('badge').all()
    
    # Get top content
    top_notes = contributor.uploaded_notes.filter(
        status='approved'
    ).order_by('-download_count')[:5]
    
    top_videos = contributor.uploaded_videos.filter(
        status='approved'
    ).order_by('-view_count')[:5]
    
    # Monthly contribution trend (last 6 months)
    import calendar
    from django.db.models.functions import TruncMonth
    
    monthly_contributions = []
    for i in range(5, -1, -1):
        month_start = datetime.now().replace(day=1) - timedelta(days=30*i)
        month_end = (month_start + timedelta(days=32)).replace(day=1)
        
        month_notes = contributor.uploaded_notes.filter(
            created_at__gte=month_start,
            created_at__lt=month_end
        ).count()
        
        month_videos = contributor.uploaded_videos.filter(
            created_at__gte=month_start,
            created_at__lt=month_end
        ).count()
        
        monthly_contributions.append({
            'month': month_start.strftime('%b %Y'),
            'notes': month_notes,
            'videos': month_videos,
            'total': month_notes + month_videos,
        })
    
    context = {
        'contributor': contributor,
        'notes_count': notes_count,
        'videos_count': videos_count,
        'avg_note_rating': avg_note_rating,
        'avg_video_rating': avg_video_rating,
        'total_views': total_views,
        'total_downloads': total_downloads,
        'achievements': achievements,
        'recognitions': recognitions,
        'badges': badges,
        'top_notes': top_notes,
        'top_videos': top_videos,
        'monthly_contributions': monthly_contributions,
    }
    return render(request, 'hall_of_fame/contributor_detail.html', context)

@login_required
def achievements_list(request):
    """List all achievements"""
    achievements = Achievement.objects.filter(is_active=True)
    
    # Group by type
    achievements_by_type = {}
    for achievement in achievements:
        type_name = achievement.get_achievement_type_display()
        if type_name not in achievements_by_type:
            achievements_by_type[type_name] = []
        
        # Check if current user has this achievement
        has_achieved = UserAchievement.objects.filter(
            user=request.user,
            achievement=achievement
        ).exists()
        
        achievements_by_type[type_name].append({
            'achievement': achievement,
            'has_achieved': has_achieved,
        })
    
    # User's achievement count
    user_achievement_count = UserAchievement.objects.filter(user=request.user).count()
    total_achievements = achievements.count()
    
    context = {
        'achievements_by_type': achievements_by_type,
        'user_achievement_count': user_achievement_count,
        'total_achievements': total_achievements,
        'progress_percentage': (user_achievement_count / total_achievements * 100) if total_achievements > 0 else 0,
    }
    return render(request, 'hall_of_fame/achievements.html', context)

@login_required
def badges_list(request):
    """List all badges"""
    badges = ContributorBadge.objects.filter(is_active=True).order_by('level', 'min_points')
    
    # Check which badges user has earned
    user_badges = UserBadge.objects.filter(user=request.user).values_list('badge_id', flat=True)
    
    for badge in badges:
        badge.has_earned = badge.id in user_badges
    
    # Group by level
    badges_by_level = {}
    for badge in badges:
        level_name = f"Level {badge.level}"
        if level_name not in badges_by_level:
            badges_by_level[level_name] = []
        
        badges_by_level[level_name].append(badge)
    
    context = {
        'badges_by_level': badges_by_level,
        'user_badges_count': len(user_badges),
        'total_badges': badges.count(),
    }
    return render(request, 'hall_of_fame/badges.html', context)

@login_required
def featured_content_list(request):
    """List all featured content"""
    featured_content = FeaturedContent.objects.filter(
        is_active=True
    ).order_by('-start_date')
    
    # Active vs upcoming
    active_content = []
    upcoming_content = []
    today = datetime.now().date()
    
    for content in featured_content:
        if content.start_date <= today <= content.end_date:
            active_content.append(content)
        elif content.start_date > today:
            upcoming_content.append(content)
    
    # Past content (paginated)
    past_content = FeaturedContent.objects.filter(
        end_date__lt=today,
        is_active=True
    ).order_by('-start_date')
    
    paginator = Paginator(past_content, 10)
    page_number = request.GET.get('page')
    past_page = paginator.get_page(page_number)
    
    context = {
        'active_content': active_content,
        'upcoming_content': upcoming_content,
        'past_content': past_page,
    }
    return render(request, 'hall_of_fame/featured_content.html', context)

@login_required
def stats_dashboard(request):
    """Statistics dashboard"""
    # Overall stats
    total_users = User.objects.count()
    total_contributors = User.objects.filter(
        Q(uploaded_notes__isnull=False) | Q(uploaded_videos__isnull=False)
    ).distinct().count()
    
    total_notes = Note.objects.filter(status='approved').count()
    total_videos = LearningVideo.objects.filter(status='approved').count()
    
    # Quality metrics
    avg_note_rating = Note.objects.filter(status='approved').aggregate(
        avg=Avg('rating')
    )['avg'] or 0
    
    avg_video_rating = LearningVideo.objects.filter(status='approved').aggregate(
        avg=Avg('average_rating')
    )['avg'] or 0
    
    # Recent activity (last 30 days)
    thirty_days_ago = datetime.now() - timedelta(days=30)
    
    recent_notes = Note.objects.filter(
        created_at__gte=thirty_days_ago,
        status='approved'
    ).count()
    
    recent_videos = LearningVideo.objects.filter(
        created_at__gte=thirty_days_ago,
        status='approved'
    ).count()
    
    # Top content
    top_notes = Note.objects.filter(
        status='approved'
    ).order_by('-download_count')[:5]
    
    top_videos = LearningVideo.objects.filter(
        status='approved'
    ).order_by('-view_count')[:5]
    
    # Monthly trends (last 6 months)
    monthly_stats = HallOfFameStats.objects.order_by('-period')[:6]
    
    context = {
        'total_users': total_users,
        'total_contributors': total_contributors,
        'total_notes': total_notes,
        'total_videos': total_videos,
        'avg_note_rating': avg_note_rating,
        'avg_video_rating': avg_video_rating,
        'recent_notes': recent_notes,
        'recent_videos': recent_videos,
        'top_notes': top_notes,
        'top_videos': top_videos,
        'monthly_stats': monthly_stats,
    }
    return render(request, 'hall_of_fame/stats.html', context)

@login_required
def my_recognition(request):
    """User's own recognition page"""
    user = request.user
    
    # Get user's achievements
    achievements = UserAchievement.objects.filter(
        user=user
    ).select_related('achievement').order_by('-earned_at')
    
    # Get user's recognitions
    recognitions = Recognition.objects.filter(
        user=user,
        is_active=True
    ).order_by('-created_at')
    
    # Get user's badges
    badges = UserBadge.objects.filter(
        user=user
    ).select_related('badge').order_by('-badge__level', 'display_order')
    
    # Calculate contribution rank
    user_rank = User.objects.filter(
        contribution_points__gt=user.contribution_points
    ).count() + 1
    
    total_contributors = User.objects.filter(
        Q(uploaded_notes__isnull=False) | Q(uploaded_videos__isnull=False)
    ).distinct().count()
    
    # Contribution statistics
    notes_stats = {
        'total': user.uploaded_notes.count(),
        'approved': user.uploaded_notes.filter(status='approved').count(),
        'total_downloads': user.uploaded_notes.aggregate(
            total=Sum('download_count')
        )['total'] or 0,
        'avg_rating': user.uploaded_notes.aggregate(
            avg=Avg('rating')
        )['avg'] or 0,
    }
    
    videos_stats = {
        'total': user.uploaded_videos.count(),
        'approved': user.uploaded_videos.filter(status='approved').count(),
        'total_views': user.uploaded_videos.aggregate(
            total=Sum('view_count')
        )['total'] or 0,
        'avg_rating': user.uploaded_videos.aggregate(
            avg=Avg('average_rating')
        )['avg'] or 0,
    }
    
    context = {
        'user': user,
        'achievements': achievements,
        'recognitions': recognitions,
        'badges': badges,
        'user_rank': user_rank,
        'total_contributors': total_contributors,
        'notes_stats': notes_stats,
        'videos_stats': videos_stats,
    }
    return render(request, 'hall_of_fame/my_recognition.html', context)