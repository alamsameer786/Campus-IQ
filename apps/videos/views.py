from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q, Count, Avg
from django.views.decorators.http import require_POST
import json

from .models import (LearningVideo, VideoCategory, VideoPlaylist, 
                    VideoViewHistory, VideoRating, VideoComment)
from .forms import VideoUploadForm, PlaylistForm, CommentForm
from apps.accounts.decorators import role_required
import os

@login_required
def video_list(request):
    """List all approved videos"""
    videos = LearningVideo.objects.filter(status='approved').select_related('uploaded_by')
    
    # Filters
    semester = request.GET.get('semester')
    subject = request.GET.get('subject')
    category = request.GET.get('category')
    video_type = request.GET.get('type')
    search = request.GET.get('search')
    
    if semester:
        videos = videos.filter(semester=semester)
    if subject:
        videos = videos.filter(subject__icontains=subject)
    if category:
        videos = videos.filter(categories__id=category)
    if video_type:
        videos = videos.filter(video_type=video_type)
    if search:
        videos = videos.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(topic__icontains=search)
        )
    
    # Ordering
    order = request.GET.get('order', 'recent')
    if order == 'popular':
        videos = videos.order_by('-view_count')
    elif order == 'rating':
        videos = videos.order_by('-average_rating')
    elif order == 'duration':
        videos = videos.order_by('duration')
    else:
        videos = videos.order_by('-created_at')
    
    # Get categories for filter
    categories = VideoCategory.objects.all()
    
    # Get unique subjects
    subjects = LearningVideo.objects.filter(status='approved').values_list(
        'subject', flat=True
    ).distinct()
    
    # Pagination
    paginator = Paginator(videos, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'videos': page_obj,
        'categories': categories,
        'subjects': subjects,
        'video_types': LearningVideo.VIDEO_TYPES,
        'filters': {
            'semester': semester,
            'subject': subject,
            'category': category,
            'type': video_type,
            'search': search,
            'order': order,
        }
    }
    return render(request, 'videos/list.html', context)

@login_required
def video_detail(request, video_id):
    """View video details and player"""
    video = get_object_or_404(
        LearningVideo.objects.select_related('uploaded_by'),
        id=video_id,
        status='approved'
    )
    
    # Track view
    session_key = request.session.session_key
    if not session_key:
        request.session.save()
        session_key = request.session.session_key
    
    # Update view history
    view_history, created = VideoViewHistory.objects.get_or_create(
        user=request.user,
        video=video,
        session_id=session_key,
        defaults={'total_seconds': video.duration}
    )
    
    # Increment view count
    video.view_count += 1
    video.save(update_fields=['view_count'])
    
    # Get user rating
    user_rating = None
    if request.user.is_authenticated:
        try:
            user_rating = VideoRating.objects.get(user=request.user, video=video)
        except VideoRating.DoesNotExist:
            pass
    
    # Get comments
    comments = video.videocomment_set.filter(parent=None).select_related('user').order_by('timestamp')
    
    # Get related videos
    related_videos = LearningVideo.objects.filter(
        status='approved',
        subject=video.subject,
        semester=video.semester
    ).exclude(id=video.id).order_by('-view_count')[:6]
    
    # Get playlists containing this video
    playlists = video.playlists.filter(is_public=True).select_related('created_by')
    
    context = {
        'video': video,
        'user_rating': user_rating,
        'comments': comments,
        'related_videos': related_videos,
        'playlists': playlists,
        'view_history': view_history,
    }
    return render(request, 'videos/detail.html', context)

@login_required
def upload_video(request):
    """Upload new video"""
    if request.method == 'POST':
        form = VideoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            video = form.save(commit=False)
            video.uploaded_by = request.user
            video.file_size = video.video_file.size
            
            # Set duration from form
            duration_minutes = form.cleaned_data.get('duration_minutes', 0)
            duration_seconds = form.cleaned_data.get('duration_seconds', 0)
            video.duration = (duration_minutes * 60) + duration_seconds
            
            # Generate transcript and summary (simulated - in production use AI)
            video.transcript = "Transcript will be generated after processing."
            video.summary = "Summary will be generated after processing."
            
            video.save()
            
            # Save categories
            categories = form.cleaned_data.get('categories')
            if categories:
                video.categories.set(categories)
            
            # Add contribution points
            request.user.add_contribution_points(20)
            request.user.videos_uploaded += 1
            request.user.save()
            
            messages.success(request, 'Video uploaded successfully! Waiting for review.')
            return redirect('videos:my_uploads')
    else:
        form = VideoUploadForm()
    
    context = {
        'form': form,
        'max_size': 100 * 1024 * 1024,  # 100MB
    }
    return render(request, 'videos/upload.html', context)

@login_required
def watch_video(request, video_id):
    """Video player page"""
    video = get_object_or_404(LearningVideo, id=video_id, status='approved')
    
    # Get next video in playlist if applicable
    playlist_id = request.GET.get('playlist')
    next_video = None
    
    if playlist_id:
        try:
            playlist = VideoPlaylist.objects.get(id=playlist_id)
            playlist_videos = playlist.videos.filter(status='approved').order_by('playlistvideo__order')
            video_list = list(playlist_videos)
            
            if video in video_list:
                current_index = video_list.index(video)
                if current_index < len(video_list) - 1:
                    next_video = video_list[current_index + 1]
        except VideoPlaylist.DoesNotExist:
            pass
    
    context = {
        'video': video,
        'next_video': next_video,
        'playlist_id': playlist_id,
    }
    return render(request, 'videos/watch.html', context)

@require_POST
@login_required
def update_view_progress(request, video_id):
    """Update video viewing progress"""
    video = get_object_or_404(LearningVideo, id=video_id)
    
    data = json.loads(request.body)
    watched_seconds = data.get('watched_seconds', 0)
    total_seconds = data.get('total_seconds', video.duration)
    
    session_key = request.session.session_key
    
    # Update view history
    view_history, created = VideoViewHistory.objects.update_or_create(
        user=request.user,
        video=video,
        session_id=session_key,
        defaults={
            'watched_seconds': watched_seconds,
            'total_seconds': total_seconds,
            'percentage_watched': (watched_seconds / total_seconds * 100) if total_seconds > 0 else 0
        }
    )
    
    return JsonResponse({'status': 'success'})

@login_required
def rate_video(request, video_id):
    """Rate a video"""
    if request.method == 'POST':
        video = get_object_or_404(LearningVideo, id=video_id, status='approved')
        rating_value = int(request.POST.get('rating', 0))
        review = request.POST.get('review', '').strip()
        
        if 1 <= rating_value <= 5:
            # Update or create rating
            rating, created = VideoRating.objects.update_or_create(
                user=request.user,
                video=video,
                defaults={
                    'rating': rating_value,
                    'review': review
                }
            )
            
            # Update video rating average
            ratings = VideoRating.objects.filter(video=video)
            avg_rating = ratings.aggregate(Avg('rating'))['rating__avg'] or 0
            video.average_rating = avg_rating
            video.save()
            
            messages.success(request, 'Thank you for your rating!')
    
    return redirect('videos:video_detail', video_id=video_id)

@login_required
def add_comment(request, video_id):
    """Add comment to video"""
    if request.method == 'POST':
        video = get_object_or_404(LearningVideo, id=video_id, status='approved')
        comment_text = request.POST.get('comment', '').strip()
        timestamp = int(request.POST.get('timestamp', 0))
        parent_id = request.POST.get('parent_id')
        
        if comment_text:
            parent = None
            if parent_id:
                try:
                    parent = VideoComment.objects.get(id=parent_id, video=video)
                except VideoComment.DoesNotExist:
                    pass
            
            VideoComment.objects.create(
                user=request.user,
                video=video,
                comment=comment_text,
                timestamp=timestamp,
                parent=parent
            )
            
            messages.success(request, 'Comment added successfully!')
    
    return redirect('videos:video_detail', video_id=video_id)

@login_required
def my_uploads(request):
    """View user's uploaded videos"""
    videos = LearningVideo.objects.filter(uploaded_by=request.user).order_by('-created_at')
    return render(request, 'videos/my_uploads.html', {'videos': videos})

@login_required
@role_required(['faculty', 'admin'])
def approval_list(request):
    """List videos pending approval"""
    videos = LearningVideo.objects.filter(status='pending').select_related('uploaded_by')
    return render(request, 'videos/approval_list.html', {'videos': videos})

@login_required
@role_required(['faculty', 'admin'])
def review_video(request, video_id):
    """Review and approve/reject video"""
    video = get_object_or_404(LearningVideo, id=video_id, status='pending')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        reason = request.POST.get('reason', '').strip()
        
        if action == 'approve':
            video.status = 'approved'
            video.reviewed_by = request.user
            video.reviewed_at = timezone.now()
            
            # Give bonus points for approval
            video.uploaded_by.add_contribution_points(30)
            
            messages.success(request, 'Video approved successfully!')
        elif action == 'reject':
            video.status = 'rejected'
            video.rejection_reason = reason
            video.reviewed_by = request.user
            video.reviewed_at = timezone.now()
            
            messages.info(request, 'Video rejected.')
        
        video.save()
        return redirect('videos:approval_list')
    
    return render(request, 'videos/review.html', {'video': video})

@login_required
def create_playlist(request):
    """Create new playlist"""
    if request.method == 'POST':
        form = PlaylistForm(request.POST)
        if form.is_valid():
            playlist = form.save(commit=False)
            playlist.created_by = request.user
            playlist.save()
            
            # Add videos if provided
            video_ids = request.POST.getlist('videos')
            if video_ids:
                videos = LearningVideo.objects.filter(
                    id__in=video_ids,
                    status='approved'
                )
                for i, video in enumerate(videos):
                    playlist.videos.add(video, through_defaults={'order': i})
            
            messages.success(request, 'Playlist created successfully!')
            return redirect('videos:playlist_detail', playlist_id=playlist.id)
    else:
        form = PlaylistForm()
    
    # Get user's recent videos for quick selection
    recent_videos = LearningVideo.objects.filter(
        uploaded_by=request.user,
        status='approved'
    ).order_by('-created_at')[:10]
    
    context = {
        'form': form,
        'recent_videos': recent_videos,
    }
    return render(request, 'videos/create_playlist.html', context)

@login_required
def playlist_detail(request, playlist_id):
    """View playlist details"""
    playlist = get_object_or_404(
        VideoPlaylist.objects.select_related('created_by'),
        id=playlist_id
    )
    
    # Check if user can view playlist
    if not playlist.is_public and playlist.created_by != request.user:
        messages.error(request, 'You do not have permission to view this playlist.')
        return redirect('videos:list')
    
    # Get videos with order
    playlist_videos = playlist.videos.filter(status='approved').order_by('playlistvideo__order')
    
    context = {
        'playlist': playlist,
        'videos': playlist_videos,
        'total_duration': sum(v.duration for v in playlist_videos),
    }
    return render(request, 'videos/playlist_detail.html', context)

@login_required
def my_playlists(request):
    """View user's playlists"""
    playlists = VideoPlaylist.objects.filter(created_by=request.user).order_by('-created_at')
    return render(request, 'videos/my_playlists.html', {'playlists': playlists})

@login_required
def download_video(request, video_id):
    """Download video file"""
    video = get_object_or_404(LearningVideo, id=video_id, status='approved')
    
    # Check if user has permission to download
    # (Add any restrictions here if needed)
    
    # Increment download count
    video.download_count += 1
    video.save(update_fields=['download_count'])
    
    # Give points to uploader
    if video.uploaded_by != request.user:
        video.uploaded_by.add_contribution_points(2)
    
    # Serve file
    response = FileResponse(video.video_file.open(), as_attachment=True)
    response['Content-Disposition'] = f'attachment; filename="{video.title}{os.path.splitext(video.video_file.name)[1]}"'
    return response