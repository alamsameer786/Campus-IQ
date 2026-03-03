from django.urls import path
from . import views

app_name = 'dsa'

urlpatterns = [
    # Topics
    path('topics/', views.topic_list, name='topics'),
    path('topics/<slug:slug>/', views.topic_detail, name='topic_detail'),
    
    # Learning Paths
    path('paths/<uuid:path_id>/', views.learning_path_detail, name='learning_path_detail'),
    path('paths/<uuid:path_id>/start/', views.start_learning_path, name='start_learning_path'),
    
    # Practice Problems
    path('problems/', views.practice_problems, name='practice_problems'),
    path('problems/<uuid:problem_id>/', views.problem_detail, name='problem_detail'),
    path('problems/<uuid:problem_id>/submit/', views.submit_solution, name='submit_solution'),
    path('attempts/<uuid:attempt_id>/', views.attempt_detail, name='attempt_detail'),
    
    # Video Tutorials
    path('videos/', views.video_tutorials, name='video_tutorials'),
    
    # Progress Tracking
    path('my-progress/', views.my_progress, name='my_progress'),
    
    # Submission
    path('submit-problem/', views.submit_problem, name='submit_problem'),
    
    # API
    path('execute-code/', views.execute_code, name='execute_code'),
]