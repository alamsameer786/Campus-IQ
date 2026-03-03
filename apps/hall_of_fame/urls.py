from django.urls import path
from . import views

app_name = 'hall_of_fame'

urlpatterns = [
    path('', views.hall_of_fame, name='index'),
    path('contributors/', views.top_contributors, name='top_contributors'),
    path('contributors/<uuid:user_id>/', views.contributor_detail, name='contributor_detail'),
    path('achievements/', views.achievements_list, name='achievements'),
    path('badges/', views.badges_list, name='badges'),
    path('featured-content/', views.featured_content_list, name='featured_content'),
    path('stats/', views.stats_dashboard, name='stats'),
    path('my-recognition/', views.my_recognition, name='my_recognition'),
]