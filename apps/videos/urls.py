from django.urls import path
from . import views

app_name = 'videos'

urlpatterns = [
    # Video listing and viewing
    path('', views.video_list, name='list'),
    path('<uuid:video_id>/', views.video_detail, name='detail'),
    path('<uuid:video_id>/watch/', views.watch_video, name='watch'),
    path('<uuid:video_id>/download/', views.download_video, name='download'),
    
    # Upload and management
    path('upload/', views.upload_video, name='upload'),
    path('my-uploads/', views.my_uploads, name='my_uploads'),
    
    # Review system
    path('approval-list/', views.approval_list, name='approval_list'),
    path('<uuid:video_id>/review/', views.review_video, name='review'),
    
    # Interactions
    path('<uuid:video_id>/rate/', views.rate_video, name='rate'),
    path('<uuid:video_id>/comment/', views.add_comment, name='add_comment'),
    
    # Playlists
    path('playlists/create/', views.create_playlist, name='create_playlist'),
    path('playlists/<uuid:playlist_id>/', views.playlist_detail, name='playlist_detail'),
    path('my-playlists/', views.my_playlists, name='my_playlists'),
    
    # API endpoints
    path('<uuid:video_id>/update-progress/', views.update_view_progress, name='update_progress'),
]