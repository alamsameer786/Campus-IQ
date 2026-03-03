from django.utils.deprecation import MiddlewareMixin
from django.core.exceptions import PermissionDenied
from django.contrib.auth import logout
import time

class SecurityMiddleware(MiddlewareMixin):
    """Additional security middleware"""
    
    def process_request(self, request):
        # Add security headers
        if not request.path.startswith('/admin/'):
            request.META['HTTP_X_CONTENT_TYPE_OPTIONS'] = 'nosniff'
            request.META['HTTP_X_FRAME_OPTIONS'] = 'DENY'
            request.META['HTTP_X_XSS_PROTECTION'] = '1; mode=block'
        
        # Check for suspicious activity
        if request.user.is_authenticated:
            # Check if user account is active
            if not request.user.is_active:
                logout(request)
                raise PermissionDenied("Account is disabled")
            
            # Rate limiting for authenticated users
            request.session.setdefault('request_count', 0)
            request.session.setdefault('first_request_time', time.time())
            
            current_time = time.time()
            time_diff = current_time - request.session['first_request_time']
            
            if time_diff > 60:  # Reset after 1 minute
                request.session['request_count'] = 0
                request.session['first_request_time'] = current_time
            
            request.session['request_count'] += 1
            
            # Limit to 120 requests per minute
            if request.session['request_count'] > 120:
                raise PermissionDenied("Rate limit exceeded")
    
    def process_response(self, request, response):
        # Add security headers to response
        if not request.path.startswith('/admin/'):
            response['X-Content-Type-Options'] = 'nosniff'
            response['X-Frame-Options'] = 'DENY'
            response['X-XSS-Protection'] = '1; mode=block'
            response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        return response

class ActivityTrackingMiddleware(MiddlewareMixin):
    """Track user activity"""
    
    def process_request(self, request):
        if request.user.is_authenticated:
            # Update last activity
            request.session['last_activity'] = time.time()
            
            # Check session timeout (30 minutes)
            last_activity = request.session.get('last_activity', 0)
            current_time = time.time()
            
            if current_time - last_activity > 1800:  # 30 minutes
                logout(request)
                request.session.flush()
    
    def process_response(self, request, response):
        if request.user.is_authenticated:
            # Update last activity on response
            request.session['last_activity'] = time.time()
        
        return response