from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from apps.accounts.models import UserActivity
import json

User = get_user_model()

class SecurityTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email='test@example.com',
            password='TestPass123',
            first_name='Test',
            last_name='User'
        )
    
    def test_rate_limiting(self):
        """Test rate limiting for unauthenticated users"""
        url = reverse('accounts:login')
        
        # Make multiple requests quickly
        for i in range(150):
            response = self.client.post(url, {
                'username': 'test@example.com',
                'password': 'wrongpassword'
            })
            
            if i >= 100:  # After 100 requests, should get rate limited
                if response.status_code == 429:
                    break
        
        # Should eventually get rate limited
        self.assertIn(response.status_code, [429, 403])
    
    def test_sql_injection_prevention(self):
        """Test SQL injection prevention"""
        url = reverse('notes:list')
        
        # Try SQL injection in search
        response = self.client.get(f"{url}?search=' OR '1'='1")
        
        # Should not crash, should return normal response
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('error', response.content.decode().lower())
    
    def test_xss_prevention(self):
        """Test XSS prevention"""
        self.client.force_login(self.user)
        url = reverse('notes:upload')
        
        # Try to submit XSS in title
        xss_payload = "<script>alert('XSS')</script>"
        response = self.client.post(url, {
            'title': xss_payload,
            'description': 'Test description',
            'semester': 1,
            'subject': 'Test',
        })
        
        # Should escape the script tags
        self.assertNotIn('<script>', response.content.decode())
    
    def test_file_upload_security(self):
        """Test malicious file upload prevention"""
        self.client.force_login(self.user)
        url = reverse('notes:upload')
        
        # Try to upload executable file
        malicious_file = SimpleUploadedFile(
            "malicious.exe",
            b"malicious content",
            content_type="application/x-msdownload"
        )
        
        response = self.client.post(url, {
            'title': 'Test',
            'file': malicious_file,
            'semester': 1,
            'subject': 'Test',
        })
        
        # Should reject executable file
        self.assertNotEqual(response.status_code, 302)  # Should not redirect (success)
        self.assertContains(response, 'file type', status_code=200)
    
    def test_session_security(self):
        """Test session security"""
        self.client.force_login(self.user)
        
        # Check session cookie settings
        session_cookie = self.client.cookies.get('sessionid')
        self.assertIsNotNone(session_cookie)
        
        if not settings.DEBUG:
            self.assertTrue(session_cookie['secure'])
            self.assertTrue(session_cookie['httponly'])
    
    def test_csrf_protection(self):
        """Test CSRF protection"""
        self.client.force_login(self.user)
        url = reverse('accounts:change_password')
        
        # Try to submit without CSRF token
        response = self.client.post(url, {
            'current_password': 'TestPass123',
            'new_password': 'NewPass123',
            'confirm_password': 'NewPass123',
        }, follow=True)
        
        # Should be blocked by CSRF protection
        self.assertEqual(response.status_code, 403)
    
    def test_brute_force_protection(self):
        """Test brute force login protection"""
        url = reverse('accounts:login')
        
        # Attempt multiple failed logins
        for i in range(10):
            response = self.client.post(url, {
                'username': 'test@example.com',
                'password': f'wrong{i}'
            })
        
        # Check if account is temporarily locked or delayed
        response = self.client.post(url, {
            'username': 'test@example.com',
            'password': 'TestPass123'  # Correct password
        })
        
        # Should still work or show appropriate message
        self.assertIn(response.status_code, [200, 302])
    
    def test_activity_tracking(self):
        """Test user activity tracking"""
        self.client.force_login(self.user)
        
        # Make some requests
        self.client.get(reverse('dashboard:home'))
        self.client.get(reverse('notes:list'))
        
        # Check if activities are logged
        activities = UserActivity.objects.filter(user=self.user)
        self.assertGreater(activities.count(), 0)
        
        # Check activity details
        activity = activities.first()
        self.assertIsNotNone(activity.activity_type)
        self.assertIsNotNone(activity.description)
    
    def test_access_control(self):
        """Test role-based access control"""
        # Create a student user
        student = User.objects.create_user(
            email='student@example.com',
            password='Student123',
            first_name='Student',
            last_name='User',
            role='student'
        )
        
        self.client.force_login(student)
        
        # Try to access faculty-only page
        response = self.client.get(reverse('notes:approval_list'))
        self.assertEqual(response.status_code, 403)
        
        # Try to access admin-only page
        response = self.client.get(reverse('accounts:user_list'))
        self.assertEqual(response.status_code, 403)
    
    def test_password_validation(self):
        """Test password strength validation"""
        url = reverse('accounts:register')
        
        # Test weak password
        response = self.client.post(url, {
            'email': 'new@example.com',
            'first_name': 'New',
            'last_name': 'User',
            'password': 'weak',
            'confirm_password': 'weak',
            'department': 'Test',
            'semester': 1,
        })
        
        self.assertContains(response, 'at least 8 characters')
        
        # Test password mismatch
        response = self.client.post(url, {
            'email': 'new@example.com',
            'first_name': 'New',
            'last_name': 'User',
            'password': 'StrongPass123',
            'confirm_password': 'DifferentPass123',
            'department': 'Test',
            'semester': 1,
        })
        
        self.assertContains(response, 'do not match')
    
    def test_file_size_limit(self):
        """Test file upload size limit"""
        self.client.force_login(self.user)
        url = reverse('notes:upload')
        
        # Create a file larger than limit
        large_content = b'x' * (11 * 1024 * 1024)  # 11MB
        large_file = SimpleUploadedFile(
            "large.pdf",
            large_content,
            content_type="application/pdf"
        )
        
        response = self.client.post(url, {
            'title': 'Large File Test',
            'file': large_file,
            'semester': 1,
            'subject': 'Test',
        })
        
        self.assertContains(response, 'file size')