from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, HttpResponseForbidden
from django.core.paginator import Paginator
from django.db.models import Q, Count, Avg
from django.conf import settings
from .models import Note, Subject, NoteRating, NoteComment, DownloadHistory
from .forms import NoteUploadForm, NoteReviewForm
from .ai_tools import ai_processor
from apps.accounts.decorators import role_required
import os

@login_required
def note_list(request):
    """List all approved notes with filtering"""
    notes = Note.objects.filter(status='approved').select_related('subject', 'uploaded_by')
    
    # Filtering
    semester = request.GET.get('semester')
    subject = request.GET.get('subject')
    difficulty = request.GET.get('difficulty')
    search = request.GET.get('search')
    
    if semester:
        notes = notes.filter(semester=semester)
    if subject:
        notes = notes.filter(subject_id=subject)
    if difficulty:
        notes = notes.filter(difficulty=difficulty)
    if search:
        notes = notes.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(tags__icontains=search)
        )
    
    # Ordering
    order = request.GET.get('order', 'newest')
    if order == 'popular':
        notes = notes.order_by('-download_count')
    elif order == 'rating':
        notes = notes.order_by('-rating')
    else:
        notes = notes.order_by('-created_at')
    
    # Subjects for filter
    subjects = Subject.objects.all()
    
    # Pagination
    paginator = Paginator(notes, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'notes': page_obj,
        'subjects': subjects,
        'semesters': range(1, 9),
        'difficulties': Note.DIFFICULTY_CHOICES,
        'filters': {
            'semester': semester,
            'subject': subject,
            'difficulty': difficulty,
            'search': search,
            'order': order,
        }
    }
    return render(request, 'notes/note_list.html', context)

@login_required
def note_detail(request, note_id):
    """View note details"""
    note = get_object_or_404(
        Note.objects.select_related('subject', 'uploaded_by', 'reviewed_by'),
        id=note_id,
        status='approved'
    )
    
    # Increment view count
    note.view_count += 1
    note.save(update_fields=['view_count'])
    
    # Check if user has rated
    user_rating = None
    if request.user.is_authenticated:
        try:
            user_rating = NoteRating.objects.get(note=note, user=request.user)
        except NoteRating.DoesNotExist:
            pass
    
    # Get comments
    comments = note.comments.select_related('user').all()[:50]
    
    # Similar notes
    similar_notes = Note.objects.filter(
        subject=note.subject,
        status='approved'
    ).exclude(id=note.id).order_by('-rating')[:6]
    
    context = {
        'note': note,
        'user_rating': user_rating,
        'comments': comments,
        'similar_notes': similar_notes,
    }
    return render(request, 'notes/note_detail.html', context)

@login_required
def upload_note(request):
    """Upload new note"""
    if request.method == 'POST':
        form = NoteUploadForm(request.POST, request.FILES)
        if form.is_valid():
            note = form.save(commit=False)
            note.uploaded_by = request.user
            note.file_size = note.file.size
            
            # Get AI content
            try:
                ai_content = ai_processor.process_note(note.file.path)
                note.summary = ai_content.get('summary', '')
                note.key_points = ai_content.get('key_points', [])
                note.important_questions = ai_content.get('important_questions', [])
            except Exception as e:
                print(f"AI processing error: {e}")
                messages.warning(request, "Note uploaded but AI features could not be applied.")
            
            note.save()
            
            # Update user stats
            request.user.notes_uploaded += 1
            request.user.add_contribution_points(10)  # 10 points for upload
            request.user.save()
            
            messages.success(request, 'Note uploaded successfully! Waiting for review.')
            return redirect('notes:my_uploads')
    else:
        form = NoteUploadForm()
    
    context = {
        'form': form,
        'max_size': settings.MAX_UPLOAD_SIZE,
        'allowed_types': settings.ALLOWED_FILE_TYPES,
    }
    return render(request, 'notes/upload.html', context)

@login_required
def download_note(request, note_id):
    """Download note file"""
    note = get_object_or_404(Note, id=note_id, status='approved')
    
    # Record download
    DownloadHistory.objects.create(note=note, user=request.user)
    
    # Increment download count
    note.download_count += 1
    note.save(update_fields=['download_count'])
    
    # Give points to uploader
    if note.uploaded_by != request.user:
        note.uploaded_by.add_contribution_points(1)
    
    # Serve file
    response = FileResponse(note.file.open(), as_attachment=True)
    response['Content-Disposition'] = f'attachment; filename="{note.title}{os.path.splitext(note.file.name)[1]}"'
    return response

@login_required
def my_uploads(request):
    """View user's uploaded notes"""
    notes = Note.objects.filter(uploaded_by=request.user).order_by('-created_at')
    return render(request, 'notes/my_uploads.html', {'notes': notes})

@login_required
@role_required(['faculty', 'admin'])
def approval_list(request):
    """List notes pending approval"""
    notes = Note.objects.filter(status='pending').select_related('subject', 'uploaded_by')
    return render(request, 'notes/approval_list.html', {'notes': notes})

@login_required
@role_required(['faculty', 'admin'])
def review_note(request, note_id):
    """Review and approve/reject note"""
    note = get_object_or_404(Note, id=note_id, status='pending')
    
    if request.method == 'POST':
        form = NoteReviewForm(request.POST, instance=note)
        if form.is_valid():
            note = form.save(commit=False)
            note.reviewed_by = request.user
            note.reviewed_at = timezone.now()
            
            if note.status == 'approved':
                # Give bonus points for approval
                note.uploaded_by.add_contribution_points(20)
                messages.success(request, 'Note approved successfully!')
            else:
                messages.info(request, 'Note rejected.')
            
            note.save()
            return redirect('notes:approval_list')
    else:
        form = NoteReviewForm(instance=note)
    
    return render(request, 'notes/review.html', {'form': form, 'note': note})

@login_required
def rate_note(request, note_id):
    """Rate a note"""
    if request.method == 'POST':
        note = get_object_or_404(Note, id=note_id, status='approved')
        rating = int(request.POST.get('rating', 0))
        
        if 1 <= rating <= 5:
            # Update or create rating
            note_rating, created = NoteRating.objects.update_or_create(
                note=note,
                user=request.user,
                defaults={'rating': rating}
            )
            
            # Update note rating stats
            ratings = NoteRating.objects.filter(note=note)
            note.rating_count = ratings.count()
            note.rating = ratings.aggregate(Avg('rating'))['rating__avg'] or 0
            note.save()
            
            messages.success(request, 'Thank you for your rating!')
    
    return redirect('notes:note_detail', note_id=note_id)

@login_required
def add_comment(request, note_id):
    """Add comment to note"""
    if request.method == 'POST':
        note = get_object_or_404(Note, id=note_id, status='approved')
        comment_text = request.POST.get('comment', '').strip()
        
        if comment_text:
            NoteComment.objects.create(
                note=note,
                user=request.user,
                comment=comment_text
            )
            messages.success(request, 'Comment added successfully!')
    
    return redirect('notes:note_detail', note_id=note_id)

@login_required
def ai_tools(request, note_id):
    """Display AI-generated content for note"""
    note = get_object_or_404(Note, id=note_id, status='approved')
    
    # If AI content doesn't exist, generate it
    if not note.summary and note.file:
        try:
            ai_content = ai_processor.process_note(note.file.path)
            note.summary = ai_content.get('summary', '')
            note.key_points = ai_content.get('key_points', [])
            note.important_questions = ai_content.get('important_questions', [])
            note.save()
        except Exception as e:
            messages.error(request, 'Could not generate AI content.')
    
    context = {
        'note': note,
        'summary': note.summary,
        'key_points': note.key_points,
        'questions': note.important_questions,
    }
    return render(request, 'notes/ai_tools.html', context)