from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.db.models import Q
import json

from .models import QuizTemplate, QuestionBank, GeneratedQuiz, QuizAttempt
from .forms import (QuizGenerationForm, QuestionSubmissionForm, 
                   MCQForm, TrueFalseForm, ShortAnswerForm, QuizTemplateForm)
from .generator import QuizGenerator
from apps.accounts.decorators import role_required

@login_required
def quiz_home(request):
    """Quiz generator home page"""
    templates = QuizTemplate.objects.filter(is_active=True)[:6]
    recent_quizzes = GeneratedQuiz.objects.filter(
        generated_by=request.user
    ).order_by('-generated_at')[:5]
    
    context = {
        'templates': templates,
        'recent_quizzes': recent_quizzes,
    }
    return render(request, 'quizzes/home.html', context)

@login_required
def generate_quiz(request):
    """Generate a new quiz"""
    if request.method == 'POST':
        form = QuizGenerationForm(request.POST)
        if form.is_valid():
            params = {
                'semester': int(form.cleaned_data['semester']),
                'subject': form.cleaned_data['subject'],
                'topic': form.cleaned_data['topic'],
                'difficulty': form.cleaned_data['difficulty'],
                'total_questions': form.cleaned_data['question_count'],
                'time_limit': form.cleaned_data['time_limit'],
            }
            
            # Generate quiz
            generator = QuizGenerator()
            quiz = generator.generate_quiz(request.user, params)
            
            messages.success(request, 'Quiz generated successfully!')
            return redirect('quizzes:take_quiz', quiz_id=quiz.id)
    else:
        form = QuizGenerationForm()
    
    context = {
        'form': form,
        'subjects': QuestionBank.objects.values_list('subject', flat=True).distinct(),
    }
    return render(request, 'quizzes/generate.html', context)

@login_required
def take_quiz(request, quiz_id):
    """Take a generated quiz"""
    quiz = get_object_or_404(GeneratedQuiz, id=quiz_id)
    
    # Check if user has already attempted
    attempt, created = QuizAttempt.objects.get_or_create(
        quiz=quiz,
        user=request.user,
        defaults={'answers': {}}
    )
    
    if request.method == 'POST':
        # Handle answer submission
        question_index = int(request.POST.get('question_index', 0))
        answer = request.POST.get('answer', '')
        question_id = request.POST.get('question_id')
        
        if question_id and answer:
            # Save answer
            answers = attempt.answers
            answers[question_id] = answer
            attempt.answers = answers
            attempt.save()
            
            # Move to next question or complete
            total_questions = len(quiz.questions)
            if question_index < total_questions - 1:
                attempt.current_question = question_index + 1
                attempt.save()
            else:
                attempt.is_completed = True
                attempt.completed_at = timezone.now()
                attempt.save()
                
                # Update quiz stats
                quiz.is_completed = True
                quiz.save()
                
                messages.success(request, 'Quiz completed!')
                return redirect('quizzes:quiz_results', quiz_id=quiz.id)
        
        return redirect('quizzes:take_quiz', quiz_id=quiz.id)
    
    # Get current question
    question_index = attempt.current_question
    if question_index >= len(quiz.questions):
        # Quiz already completed
        return redirect('quizzes:quiz_results', quiz_id=quiz.id)
    
    # Get question details
    generator = QuizGenerator()
    questions_data = generator.get_question_details(quiz.questions)
    current_question = questions_data[question_index]
    
    context = {
        'quiz': quiz,
        'attempt': attempt,
        'current_question': current_question,
        'question_index': question_index,
        'total_questions': len(quiz.questions),
        'progress': ((question_index + 1) / len(quiz.questions)) * 100,
    }
    return render(request, 'quizzes/take_quiz.html', context)

@login_required
def quiz_results(request, quiz_id):
    """Show quiz results with feedback"""
    quiz = get_object_or_404(GeneratedQuiz, id=quiz_id)
    attempt = get_object_or_404(QuizAttempt, quiz=quiz, user=request.user)
    
    if not attempt.is_completed:
        return redirect('quizzes:take_quiz', quiz_id=quiz.id)
    
    # Get questions with user answers and feedback
    generator = QuizGenerator()
    questions_data = generator.get_question_details(quiz.questions)
    
    results = []
    for q in questions_data:
        user_answer = attempt.answers.get(str(q['id']), '')
        validation = generator.validate_answer(q['id'], user_answer)
        
        results.append({
            'question': q,
            'user_answer': user_answer,
            'feedback': validation['feedback'],
            'explanation': validation['explanation'],
            'is_correct': validation['is_correct'],
        })
    
    context = {
        'quiz': quiz,
        'attempt': attempt,
        'results': results,
        'correct_count': sum(1 for r in results if r['is_correct']),
    }
    return render(request, 'quizzes/results.html', context)

@login_required
def submit_question(request):
    """Submit a new question to the bank"""
    if request.method == 'POST':
        form = QuestionSubmissionForm(request.POST)
        
        if form.is_valid():
            question = form.save(commit=False)
            question.created_by = request.user
            
            # Handle different question types
            if question.question_type == 'mcq':
                mcq_form = MCQForm(request.POST)
                if mcq_form.is_valid():
                    question.option_a = mcq_form.cleaned_data['option_a']
                    question.option_b = mcq_form.cleaned_data['option_b']
                    question.option_c = mcq_form.cleaned_data.get('option_c', '')
                    question.option_d = mcq_form.cleaned_data.get('option_d', '')
                    question.correct_answer = mcq_form.cleaned_data['correct_answer']
            
            elif question.question_type == 'tf':
                tf_form = TrueFalseForm(request.POST)
                if tf_form.is_valid():
                    question.is_true = (tf_form.cleaned_data['is_true'] == 'true')
            
            elif question.question_type == 'short':
                short_form = ShortAnswerForm(request.POST)
                if short_form.is_valid():
                    question.expected_answer = short_form.cleaned_data.get('expected_answer', '')
                    keywords = short_form.cleaned_data.get('keywords', '')
                    question.keywords = [k.strip() for k in keywords.split(',') if k.strip()]
            
            question.save()
            
            # Add contribution points
            request.user.add_contribution_points(5)
            
            messages.success(request, 'Question submitted for review!')
            return redirect('quizzes:question_bank')
    else:
        form = QuestionSubmissionForm()
        mcq_form = MCQForm()
        tf_form = TrueFalseForm()
        short_form = ShortAnswerForm()
    
    context = {
        'form': form,
        'mcq_form': mcq_form,
        'tf_form': tf_form,
        'short_form': short_form,
    }
    return render(request, 'quizzes/submit_question.html', context)

@login_required
@role_required(['faculty', 'admin'])
def review_questions(request):
    """Review pending questions"""
    pending_questions = QuestionBank.objects.filter(
        is_approved=False
    ).select_related('created_by').order_by('-created_at')
    
    if request.method == 'POST':
        question_id = request.POST.get('question_id')
        action = request.POST.get('action')
        
        try:
            question = QuestionBank.objects.get(id=question_id)
            
            if action == 'approve':
                question.is_approved = True
                question.approved_by = request.user
                question.save()
                
                # Give points to creator
                question.created_by.add_contribution_points(10)
                
                messages.success(request, 'Question approved!')
            elif action == 'reject':
                question.delete()
                messages.info(request, 'Question rejected.')
        
        except QuestionBank.DoesNotExist:
            messages.error(request, 'Question not found.')
    
    return render(request, 'quizzes/review_questions.html', {
        'questions': pending_questions
    })

@login_required
def question_bank(request):
    """Browse question bank"""
    questions = QuestionBank.objects.filter(is_approved=True)
    
    # Filters
    semester = request.GET.get('semester')
    subject = request.GET.get('subject')
    difficulty = request.GET.get('difficulty')
    q_type = request.GET.get('type')
    search = request.GET.get('search')
    
    if semester:
        questions = questions.filter(semester=semester)
    if subject:
        questions = questions.filter(subject__icontains=subject)
    if difficulty:
        questions = questions.filter(difficulty=difficulty)
    if q_type:
        questions = questions.filter(question_type=q_type)
    if search:
        questions = questions.filter(
            Q(question_text__icontains=search) |
            Q(topic__icontains=search)
        )
    
    # Pagination
    paginator = Paginator(questions, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'questions': page_obj,
        'subjects': QuestionBank.objects.values_list('subject', flat=True).distinct(),
        'filters': {
            'semester': semester,
            'subject': subject,
            'difficulty': difficulty,
            'type': q_type,
            'search': search,
        }
    }
    return render(request, 'quizzes/question_bank.html', context)

@login_required
def my_quizzes(request):
    """View user's quiz history"""
    quizzes = GeneratedQuiz.objects.filter(
        generated_by=request.user
    ).order_by('-generated_at')
    
    context = {
        'quizzes': quizzes,
    }
    return render(request, 'quizzes/my_quizzes.html', context)

@login_required
def generate_from_notes(request):
    """Generate quiz from notes content"""
    if request.method == 'POST':
        note_content = request.POST.get('note_content', '')
        num_questions = int(request.POST.get('num_questions', 10))
        
        if note_content:
            generator = QuizGenerator()
            questions = generator.generate_quiz_from_notes(note_content, num_questions)
            
            # Store in session for display
            request.session['generated_questions'] = questions
            
            return redirect('quizzes:preview_generated')
    
    return render(request, 'quizzes/generate_from_notes.html')

@login_required
def preview_generated_questions(request):
    """Preview AI-generated questions"""
    questions = request.session.get('generated_questions', [])
    
    if not questions:
        messages.warning(request, 'No questions generated. Please try again.')
        return redirect('quizzes:generate_from_notes')
    
    if request.method == 'POST':
        # Save selected questions
        selected_indices = request.POST.getlist('selected_questions')
        
        for idx in selected_indices:
            idx = int(idx)
            if idx < len(questions):
                q_data = questions[idx]
                
                # Create question in bank (pending approval)
                question = QuestionBank(
                    question_text=q_data['question'],
                    question_type=q_data['type'],
                    difficulty='medium',
                    semester=request.user.semester or 1,
                    subject='AI Generated',
                    created_by=request.user,
                )
                
                if q_data['type'] == 'mcq':
                    question.option_a = q_data['options'][0]
                    question.option_b = q_data['options'][1]
                    question.option_c = q_data['options'][2] if len(q_data['options']) > 2 else ''
                    question.option_d = q_data['options'][3] if len(q_data['options']) > 3 else ''
                    question.correct_answer = q_data['correct_answer']
                elif q_data['type'] == 'tf':
                    question.is_true = q_data['is_true']
                elif q_data['type'] == 'short':
                    question.keywords = q_data['keywords']
                
                question.save()
        
        messages.success(request, f'{len(selected_indices)} questions submitted for review!')
        return redirect('quizzes:question_bank')
    
    context = {
        'questions': questions,
    }
    return render(request, 'quizzes/preview_questions.html', context)

@require_POST
@login_required
def validate_answer_api(request):
    """API endpoint for real-time answer validation"""
    data = json.loads(request.body)
    question_id = data.get('question_id')
    answer = data.get('answer')
    
    generator = QuizGenerator()
    result = generator.validate_answer(question_id, answer)
    
    return JsonResponse(result)