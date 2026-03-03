from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import CreateView, UpdateView
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.core.exceptions import PermissionDenied
from .models import User, UserActivity
from .forms import UserRegistrationForm, UserLoginForm, UserProfileForm, PasswordChangeCustomForm
from .decorators import role_required
import uuid

def track_activity(user, activity_type, description, request=None):
    """Track user activity"""
    ip_address = request.META.get('REMOTE_ADDR') if request else None
    user_agent = request.META.get('HTTP_USER_AGENT') if request else None
    
    UserActivity.objects.create(
        user=user,
        activity_type=activity_type,
        description=description,
        ip_address=ip_address,
        user_agent=user_agent
    )

class RegisterView(CreateView):
    model = User
    form_class = UserRegistrationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('accounts:login')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Registration successful! Please login.')
        track_activity(self.object, 'registration', 'User registered', self.request)
        return response
    
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('dashboard:home')
        return super().dispatch(request, *args, **kwargs)

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, email=email, password=password)
            
            if user is not None:
                login(request, user)
                track_activity(user, 'login', 'User logged in', request)
                messages.success(request, f'Welcome back, {user.get_full_name()}!')
                
                # Redirect based on role
                if user.is_faculty():
                    return redirect('notes:approval_list')
                elif user.is_admin_role():
                    return redirect('admin:index')
                else:
                    return redirect('dashboard:home')
        else:
            messages.error(request, 'Invalid email or password.')
    else:
        form = UserLoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})

@login_required
def logout_view(request):
    track_activity(request.user, 'logout', 'User logged out', request)
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('accounts:login')

@method_decorator(login_required, name='dispatch')
class ProfileUpdateView(UpdateView):
    model = User
    form_class = UserProfileForm
    template_name = 'accounts/profile.html'
    success_url = reverse_lazy('accounts:profile')
    
    def get_object(self):
        return self.request.user
    
    def form_valid(self, form):
        messages.success(self.request, 'Profile updated successfully!')
        track_activity(self.request.user, 'profile_update', 'Profile updated', self.request)
        return super().form_valid(form)

@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeCustomForm(request.user, request.POST)
        if form.is_valid():
            user = request.user
            user.set_password(form.cleaned_data['new_password'])
            user.save()
            update_session_auth_hash(request, user)
            track_activity(user, 'password_change', 'Password changed', request)
            messages.success(request, 'Password changed successfully!')
            return redirect('accounts:profile')
    else:
        form = PasswordChangeCustomForm(request.user)
    
    return render(request, 'accounts/change_password.html', {'form': form})

@login_required
@role_required(['admin'])
def user_list(request):
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'accounts/user_list.html', {'users': users})

@login_required
@role_required(['admin'])
def user_detail(request, user_id):
    try:
        user = User.objects.get(id=user_id)
        activities = UserActivity.objects.filter(user=user).order_by('-created_at')[:50]
    except User.DoesNotExist:
        raise PermissionDenied
    
    return render(request, 'accounts/user_detail.html', {
        'user': user,
        'activities': activities
    })

@login_required
@role_required(['admin'])
def change_user_role(request, user_id):
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        raise PermissionDenied
    
    if request.method == 'POST':
        new_role = request.POST.get('role')
        if new_role in dict(User.ROLE_CHOICES):
            old_role = user.role
            user.role = new_role
            user.save()
            
            # Update staff/superuser status for admin role
            if new_role == 'admin':
                user.is_staff = True
                user.is_superuser = True
                user.save()
            
            track_activity(request.user, 'role_change', 
                         f'Changed role of {user.email} from {old_role} to {new_role}', request)
            messages.success(request, f'Role changed to {user.get_role_display()}')
    
    return redirect('accounts:user_detail', user_id=user_id)

@login_required
def my_activity(request):
    activities = UserActivity.objects.filter(user=request.user).order_by('-created_at')[:100]
    return render(request, 'accounts/my_activity.html', {'activities': activities})