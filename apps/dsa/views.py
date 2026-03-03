from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Count, Avg
from django.core.paginator import Paginator
import json

from .models import (DSATopic, DSAProblem, LearningPath, UserProgress, 
                    ProblemAttempt, CodeExecution, VideoTutorial)
from .forms import ProblemSubmissionForm, CodeExecutionForm
from apps.accounts.decorators import role_required

@login_required
def topic_list(request):
    """List all DSA topics"""
    topics = DSATopic.objects.filter(is_published=True).prefetch_related('prerequisites')
    
    # Filter by category or difficulty
    category = request.GET.get('category')
    difficulty = request.GET.get('difficulty')
    
    if category:
        topics = topics.filter(category=category)
    if difficulty:
        topics = topics.filter(difficulty=difficulty)
    
    # Get user progress
    user_progress = {
        str(p.topic_id): p.status 
        for p in UserProgress.objects.filter(user=request.user)
    }
    
    # Group by category
    topics_by_category = {}
    for topic in topics:
        category_name = topic.get_category_display()
        if category_name not in topics_by_category:
            topics_by_category[category_name] = []
        
        topic_data = {
            'topic': topic,
            'status': user_progress.get(str(topic.id), 'not_started'),
            'progress': UserProgress.objects.filter(
                user=request.user, topic=topic
            ).first()
        }
        topics_by_category[category_name].append(topic_data)
    
    context = {
        'topics_by_category': topics_by_category,
        'categories': DSATopic.TOPIC_CATEGORIES,
        'difficulties': DSATopic.DIFFICULTY_LEVELS,
    }
    return render(request, 'dsa/topics.html', context)

@login_required
def topic_detail(request, slug):
    """Detailed view of a DSA topic"""
    topic = get_object_or_404(DSATopic, slug=slug, is_published=True)
    
    # Get or create user progress
    progress, created = UserProgress.objects.get_or_create(
        user=request.user,
        topic=topic,
        defaults={'status': 'in_progress'}
    )
    
    if created:
        # First time viewing - mark as started
        progress.started_at = timezone.now()
        progress.save()
    
    # Get related problems
    problems = topic.problems.filter(is_published=True).order_by('difficulty')
    
    # Get video tutorials
    videos = topic.videos.filter(is_approved=True)
    
    # Get learning paths containing this topic
    learning_paths = topic.learning_paths.filter(is_recommended=True)
    
    # Get user attempts on problems
    user_attempts = {
        str(attempt.problem_id): attempt.status
        for attempt in ProblemAttempt.objects.filter(
            user=request.user,
            problem__in=problems
        )
    }
    
    context = {
        'topic': topic,
        'progress': progress,
        'problems': problems,
        'videos': videos,
        'learning_paths': learning_paths,
        'user_attempts': user_attempts,
        'prerequisites': topic.prerequisites.all(),
    }
    return render(request, 'dsa/topic_detail.html', context)

@login_required
def start_learning_path(request, path_id):
    """Start a learning path"""
    learning_path = get_object_or_404(LearningPath, id=path_id)
    
    # Initialize progress for all topics in path
    topics = learning_path.topics.all().order_by('learningpathtopic__order')
    
    for topic in topics:
        UserProgress.objects.get_or_create(
            user=request.user,
            topic=topic,
            defaults={
                'status': 'not_started',
                'learning_path': learning_path
            }
        )
    
    # Mark first topic as in progress
    if topics:
        first_topic = topics.first()
        progress = UserProgress.objects.get(user=request.user, topic=first_topic)
        progress.status = 'in_progress'
        progress.started_at = timezone.now()
        progress.save()
    
    messages.success(request, f'Started learning path: {learning_path.name}')
    return redirect('dsa:learning_path_detail', path_id=path_id)

@login_required
def learning_path_detail(request, path_id):
    """View learning path details"""
    learning_path = get_object_or_404(LearningPath, id=path_id)
    
    # Get topics with order
    path_topics = learning_path.topics.all().order_by('learningpathtopic__order')
    
    # Get user progress for each topic
    topics_with_progress = []
    for topic in path_topics:
        progress = UserProgress.objects.filter(
            user=request.user,
            topic=topic
        ).first()
        
        topics_with_progress.append({
            'topic': topic,
            'progress': progress,
            'order': topic.learningpathtopic_set.get(
                learning_path=learning_path
            ).order
        })
    
    # Calculate overall progress
    total_topics = len(topics_with_progress)
    completed_topics = sum(1 for t in topics_with_progress 
                          if t['progress'] and t['progress'].status == 'completed')
    progress_percentage = (completed_topics / total_topics * 100) if total_topics > 0 else 0
    
    context = {
        'learning_path': learning_path,
        'topics_with_progress': topics_with_progress,
        'total_topics': total_topics,
        'completed_topics': completed_topics,
        'progress_percentage': progress_percentage,
    }
    return render(request, 'dsa/learning_path.html', context)

@login_required
def practice_problems(request):
    """Practice problems list"""
    problems = DSAProblem.objects.filter(is_published=True).select_related('created_by')
    
    # Filters
    difficulty = request.GET.get('difficulty')
    topic = request.GET.get('topic')
    problem_type = request.GET.get('type')
    search = request.GET.get('search')
    
    if difficulty:
        problems = problems.filter(difficulty=difficulty)
    if topic:
        problems = problems.filter(topics__slug=topic)
    if problem_type:
        problems = problems.filter(problem_type=problem_type)
    if search:
        problems = problems.filter(
            Q(title__icontains=search) |
            Q(problem_text__icontains=search)
        )
    
    # Get topics for filter
    topics = DSATopic.objects.filter(is_published=True)
    
    # Pagination
    paginator = Paginator(problems, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get user attempt status
    user_attempts = {
        str(attempt.problem_id): attempt.status
        for attempt in ProblemAttempt.objects.filter(
            user=request.user,
            problem__in=page_obj.object_list
        )
    }
    
    context = {
        'problems': page_obj,
        'topics': topics,
        'difficulties': DSAProblem._meta.get_field('difficulty').choices,
        'problem_types': DSAProblem._meta.get_field('problem_type').choices,
        'user_attempts': user_attempts,
        'filters': {
            'difficulty': difficulty,
            'topic': topic,
            'type': problem_type,
            'search': search,
        }
    }
    return render(request, 'dsa/practice_problems.html', context)

@login_required
def problem_detail(request, problem_id):
    """Detailed view of a practice problem"""
    problem = get_object_or_404(DSAProblem, id=problem_id, is_published=True)
    
    # Get user attempts
    user_attempts = ProblemAttempt.objects.filter(
        user=request.user,
        problem=problem
    ).order_by('-attempt_number')
    
    current_attempt = user_attempts.first()
    
    # Get related topics
    topics = problem.topics.all()
    
    context = {
        'problem': problem,
        'topics': topics,
        'user_attempts': user_attempts,
        'current_attempt': current_attempt,
        'languages': {
            'python': 'Python',
            'java': 'Java',
            'cpp': 'C++',
            'javascript': 'JavaScript',
        }
    }
    return render(request, 'dsa/problem_detail.html', context)

@login_required
def submit_solution(request, problem_id):
    """Submit solution for a problem"""
    problem = get_object_or_404(DSAProblem, id=problem_id, is_published=True)
    
    if request.method == 'POST':
        form = ProblemSubmissionForm(request.POST)
        if form.is_valid():
            # Create problem attempt
            attempt = ProblemAttempt.objects.create(
                user=request.user,
                problem=problem,
                user_code=form.cleaned_data.get('code', ''),
                language=form.cleaned_data.get('language', ''),
                user_answer=form.cleaned_data.get('answer', ''),
                attempt_number=ProblemAttempt.objects.filter(
                    user=request.user,
                    problem=problem
                ).count() + 1,
            )
            
            # Handle different problem types
            if problem.problem_type == 'mcq':
                # Check MCQ answer
                user_answer = form.cleaned_data.get('answer', '')
                correct_index = problem.correct_option
                
                if correct_index is not None and user_answer.isdigit():
                    if int(user_answer) == correct_index:
                        attempt.status = 'solved'
                        attempt.is_correct = True
                    else:
                        attempt.status = 'failed'
                        attempt.is_correct = False
                
            elif problem.problem_type == 'coding':
                # For coding problems, we'll evaluate later
                pass
            
            attempt.save()
            
            # Update user progress for related topics
            for topic in problem.topics.all():
                progress, _ = UserProgress.objects.get_or_create(
                    user=request.user,
                    topic=topic,
                    defaults={'status': 'in_progress'}
                )
                
                progress.problems_attempted += 1
                if attempt.status == 'solved':
                    progress.problems_solved += 1
                
                # Mark as completed if enough problems solved
                if progress.problems_solved >= 3:
                    progress.status = 'completed'
                    progress.completed_at = timezone.now()
                
                progress.save()
            
            messages.success(request, 'Solution submitted!')
            return redirect('dsa:attempt_detail', attempt_id=attempt.id)
    else:
        form = ProblemSubmissionForm()
    
    context = {
        'problem': problem,
        'form': form,
        'starter_code': problem.starter_code,
    }
    return render(request, 'dsa/submit_solution.html', context)

@login_required
def attempt_detail(request, attempt_id):
    """View details of a problem attempt"""
    attempt = get_object_or_404(ProblemAttempt, id=attempt_id, user=request.user)
    
    context = {
        'attempt': attempt,
        'problem': attempt.problem,
    }
    return render(request, 'dsa/attempt_detail.html', context)

@login_required
def execute_code(request):
    """Execute code for practice"""
    if request.method == 'POST':
        form = CodeExecutionForm(request.POST)
        if form.is_valid():
            # Create code execution record
            execution = CodeExecution.objects.create(
                user=request.user,
                code=form.cleaned_data['code'],
                language=form.cleaned_data['language'],
                stdin=form.cleaned_data.get('stdin', ''),
                status='pending'
            )
            
            # In a real implementation, this would call a code execution service
            # For now, simulate execution
            import subprocess, tempfile, os, time
            
            try:
                # Create temporary file
                with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                    f.write(form.cleaned_data['code'])
                    temp_file = f.name
                
                # Execute code with timeout
                start_time = time.time()
                
                # For security, in production use containerized execution
                # This is a simplified example
                if form.cleaned_data['language'] == 'python':
                    result = subprocess.run(
                        ['python', temp_file],
                        input=form.cleaned_data.get('stdin', ''),
                        capture_output=True,
                        text=True,
                        timeout=5  # 5 second timeout
                    )
                
                execution_time = time.time() - start_time
                
                # Update execution record
                execution.stdout = result.stdout
                execution.stderr = result.stderr
                execution.execution_time = execution_time
                execution.status = 'success' if result.returncode == 0 else 'error'
                
            except subprocess.TimeoutExpired:
                execution.stderr = "Execution timeout (5 seconds)"
                execution.status = 'timeout'
            except Exception as e:
                execution.stderr = str(e)
                execution.status = 'error'
            finally:
                # Clean up
                if 'temp_file' in locals():
                    os.unlink(temp_file)
                
                execution.save()
            
            return JsonResponse({
                'stdout': execution.stdout,
                'stderr': execution.stderr,
                'execution_time': execution.execution_time,
                'status': execution.status,
            })
    
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
def my_progress(request):
    """View user's DSA learning progress"""
    # Get all progress records
    progress_records = UserProgress.objects.filter(
        user=request.user
    ).select_related('topic').order_by('-updated_at')
    
    # Statistics
    total_topics = DSATopic.objects.filter(is_published=True).count()
    completed_topics = progress_records.filter(status='completed').count()
    in_progress_topics = progress_records.filter(status='in_progress').count()
    
    # Problems solved
    problems_solved = ProblemAttempt.objects.filter(
        user=request.user,
        status='solved'
    ).count()
    
    # Time spent
    total_time = progress_records.aggregate(total=Sum('time_spent'))['total'] or 0
    
    # Recent activity
    recent_attempts = ProblemAttempt.objects.filter(
        user=request.user
    ).select_related('problem').order_by('-started_at')[:10]
    
    # Topic-wise progress
    topic_stats = []
    for progress in progress_records[:10]:
        topic_stats.append({
            'topic': progress.topic,
            'status': progress.status,
            'problems_solved': progress.problems_solved,
            'problems_attempted': progress.problems_attempted,
            'time_spent': progress.time_spent,
        })
    
    context = {
        'progress_records': progress_records,
        'total_topics': total_topics,
        'completed_topics': completed_topics,
        'in_progress_topics': in_progress_topics,
        'problems_solved': problems_solved,
        'total_time': total_time,
        'recent_attempts': recent_attempts,
        'topic_stats': topic_stats,
    }
    return render(request, 'dsa/my_progress.html', context)

@login_required
def video_tutorials(request):
    """List video tutorials"""
    videos = VideoTutorial.objects.filter(is_approved=True)
    
    # Filters
    topic = request.GET.get('topic')
    quality = request.GET.get('quality')
    search = request.GET.get('search')
    
    if topic:
        videos = videos.filter(topics__slug=topic)
    if quality:
        videos = videos.filter(quality=quality)
    if search:
        videos = videos.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(instructor__icontains=search)
        )
    
    # Get topics for filter
    topics = DSATopic.objects.filter(is_published=True)
    
    # Pagination
    paginator = Paginator(videos, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'videos': page_obj,
        'topics': topics,
        'qualities': VideoTutorial._meta.get_field('quality').choices,
        'filters': {
            'topic': topic,
            'quality': quality,
            'search': search,
        }
    }
    return render(request, 'dsa/video_tutorials.html', context)

@login_required
@role_required(['faculty', 'admin', 'contributor'])
def submit_problem(request):
    """Submit a new DSA problem"""
    if request.method == 'POST':
        form = ProblemSubmissionForm(request.POST)
        if form.is_valid():
            problem = form.save(commit=False)
            problem.created_by = request.user
            
            # Handle different problem types
            if problem.problem_type == 'mcq':
                # Process MCQ options
                options = request.POST.getlist('options[]')
                problem.options = options
                
                correct_index = request.POST.get('correct_option')
                if correct_index is not None:
                    problem.correct_option = int(correct_index)
            
            elif problem.problem_type == 'coding':
                # Process test cases
                test_cases = []
                for i in range(int(request.POST.get('test_case_count', 0))):
                    input_data = request.POST.get(f'test_case_{i}_input', '')
                    output_data = request.POST.get(f'test_case_{i}_output', '')
                    if input_data and output_data:
                        test_cases.append({
                            'input': input_data,
                            'output': output_data,
                            'hidden': request.POST.get(f'test_case_{i}_hidden') == 'true'
                        })
                problem.test_cases = test_cases
                
                # Process starter code
                starter_code = {}
                for lang in ['python', 'java', 'cpp', 'javascript']:
                    code = request.POST.get(f'starter_code_{lang}', '')
                    if code:
                        starter_code[lang] = code
                problem.starter_code = starter_code
            
            problem.save()
            
            # Add topics
            topic_ids = request.POST.getlist('topics')
            topics = DSATopic.objects.filter(id__in=topic_ids)
            problem.topics.set(topics)
            
            # Add contribution points
            request.user.add_contribution_points(15)
            
            messages.success(request, 'Problem submitted for review!')
            return redirect('dsa:practice_problems')
    else:
        form = ProblemSubmissionForm()
    
    context = {
        'form': form,
        'topics': DSATopic.objects.filter(is_published=True),
    }
    return render(request, 'dsa/submit_problem.html', context)