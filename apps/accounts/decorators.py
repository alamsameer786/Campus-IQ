from django.core.exceptions import PermissionDenied
from functools import wraps

def role_required(allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if request.user.is_authenticated:
                if request.user.role in allowed_roles or request.user.is_superuser:
                    return view_func(request, *args, **kwargs)
            raise PermissionDenied
        return _wrapped_view
    return decorator

def student_required(view_func):
    return role_required(['student'])(view_func)

def contributor_required(view_func):
    return role_required(['contributor'])(view_func)

def faculty_required(view_func):
    return role_required(['faculty'])(view_func)

def admin_required(view_func):
    return role_required(['admin'])(view_func)