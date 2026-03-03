from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.ProfileUpdateView.as_view(), name='profile'),
    path('change-password/', views.change_password, name='change_password'),
    path('my-activity/', views.my_activity, name='my_activity'),
    
    # Admin only routes
    path('users/', views.user_list, name='user_list'),
    path('users/<uuid:user_id>/', views.user_detail, name='user_detail'),
    path('users/<uuid:user_id>/change-role/', views.change_user_role, name='change_role'),
]