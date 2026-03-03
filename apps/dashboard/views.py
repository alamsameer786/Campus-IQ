from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum, Q
from apps.notes.models import Note, DownloadHistory
from apps.quizzes.models import QuizAttempt
from apps.videos.models import Video
from apps.hall_of_fame.models import ContributorRank
import datetime

@login_required
def dashboard_home(request):
    """Main dashboard view"""
    user = request.user
    
    # Recent notes
    recent_notes = Note.objects.filter(status='approved').order_by('-created_at')[:8]
    
    # User's recent downloads
    recent_downloads = DownloadHistory.objects.filter(
        user=user
    ).select_related('note').order_by('-downloaded_at')[:5]
    
    # Popular notes
    popular_notes = Note.objects.filter(status='approved').order_by('-download_count')[:6]
    
    # User stats
    if user.is_student():
        # Student-specific stats
        user_notes = Note.objects.filter(uploaded_by=user).count()
        user_downloads = DownloadHistory.objects.filter(user=user).count()
        
        # Recommended notes based on semester
        recommended_notes = Note.objects.filter(
            status='approved',
            semester=user.semester
        ).exclude(
            Q(downloadhistory__user=user) | Q(uploaded_by=user)
        ).order_by('?')[:4]
        
        context = {
            'user': user,
            'recent_notes': recent_notes,
            'recent_downloads': recent_downloads,
            'popular_notes': popular_notes,
            'recommended_notes': recommended_notes,
            'user_notes': user_notes,
            'user_downloads': user_downloads,
            'contribution_points': user.contribution_points,
            'is_student': True,
        }
    
    elif user.is_faculty():
        # Faculty-specific stats
        pending_reviews = Note.objects.filter(status='pending').count()
        reviewed_notes = Note.objects.filter(reviewed_by=user).count()
        
        context = {
            'user': user,
            'recent_notes': recent_notes,
            'pending_reviews': pending_reviews,
            'reviewed_notes': reviewed_notes,
            'is_faculty': True,
        }
    
    else:
        # Admin/Contributor view
        total_notes = Note.objects.count()
        total_users = User.objects.count()
        recent_users = User.objects.order_by('-date_joined')[:5]
        
        context = {
            'user': user,
            'recent_notes': recent_notes,
            'total_notes': total_notes,
            'total_users': total_users,
            'recent_users': recent_users,
            'is_admin': user.is_admin_role(),
        }
    
    return render(request, 'dashboard/home.html', context)

@login_required
def learning_progress(request):
    """Track learning progress"""
    user = request.user
    
    # Calculate progress for each semester
    semesters = {}
    for sem in range(1, 9):
        notes_count = Note.objects.filter(
            status='approved',
            semester=sem
        ).count()
        
        downloads_count = DownloadHistory.objects.filter(
            user=user,
            note__semester=sem
        ).count()
        
        if notes_count > 0:
            progress = min(100, (downloads_count / max(notes_count, 1)) * 100)
        else:
            progress = 0
        
        semesters[sem] = {
            'total_notes': notes_count,
            'downloaded': downloads_count,
            'progress': progress,
        }
    
    # Subject-wise progress
    subjects = {}
    user_downloads = DownloadHistory.objects.filter(user=user).values(
        'note__subject__name'
    ).annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    for item in user_downloads:
        subjects[item['note__subject__name']] = item['count']
    
    context = {
        'semesters': semesters,
        'subjects': subjects,
        'total_downloads': DownloadHistory.objects.filter(user=user).count(),
    }
    return render(request, 'dashboard/progress.html', context)

@login_required
def contribution_stats(request):
    """User contribution statistics"""
    user = request.user
    
    # Monthly contribution breakdown
    import calendar
    from django.db.models.functions import TruncMonth
    
    monthly_contributions = Note.objects.filter(
        uploaded_by=user
    ).annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        count=Count('id')
    ).order_by('month')
    
    # Prepare monthly data
    monthly_data = []
    for item in monthly_contributions:
        monthly_data.append({
            'month': item['month'].strftime('%b %Y'),
            'count': item['count']
        })
    
    # Note statistics
    note_stats = {
        'total': Note.objects.filter(uploaded_by=user).count(),
        'approved': Note.objects.filter(uploaded_by=user, status='approved').count(),
        'pending': Note.objects.filter(uploaded_by=user, status='pending').count(),
        'rejected': Note.objects.filter(uploaded_by=user, status='rejected').count(),
    }
    
    # Popularity stats
    total_downloads = Note.objects.filter(
        uploaded_by=user
    ).aggregate(
        total=Sum('download_count')
    )['total'] or 0
    
    top_notes = Note.objects.filter(
        uploaded_by=user,
        status='approved'
    ).order_by('-download_count')[:5]
    
    context = {
        'user': user,
        'monthly_data': monthly_data,
        'note_stats': note_stats,
        'total_downloads': total_downloads,
        'top_notes': top_notes,
        'contribution_points': user.contribution_points,
    }
    return render(request, 'dashboard/contributions.html', context)