from django.urls import path
from . import views

app_name = 'quizzes'

urlpatterns = [
    path('', views.quiz_home, name='home'),
    path('generate/', views.generate_quiz, name='generate'),
    path('generate/from-notes/', views.generate_from_notes, name='generate_from_notes'),
    path('generate/preview/', views.preview_generated_questions, name='preview_generated'),
    
    path('quiz/<uuid:quiz_id>/', views.take_quiz, name='take_quiz'),
    path('quiz/<uuid:quiz_id>/results/', views.quiz_results, name='quiz_results'),
    
    path('questions/submit/', views.submit_question, name='submit_question'),
    path('questions/bank/', views.question_bank, name='question_bank'),
    path('questions/review/', views.review_questions, name='review_questions'),
    
    path('my-quizzes/', views.my_quizzes, name='my_quizzes'),
    
    # API endpoints
    path('api/validate-answer/', views.validate_answer_api, name='validate_answer_api'),
]