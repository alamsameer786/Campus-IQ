// ===========================
// AUTHENTICATION JAVASCRIPT
// ===========================

document.addEventListener('DOMContentLoaded', function() {
    initAuthForms();
});

// ===========================
// FORM INITIALIZATION
// ===========================

function initAuthForms() {
    const loginForm = document.getElementById('loginForm');
    const signupForm = document.getElementById('signupForm');
    
    if (loginForm) {
        handleLoginForm(loginForm);
    }
    
    if (signupForm) {
        handleSignupForm(signupForm);
    }
}

// ===========================
// LOGIN FORM
// ===========================

function handleLoginForm(form) {
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const submitBtn = form.querySelector('#loginBtn');
        const email = form.querySelector('#email').value.trim();
        const password = form.querySelector('#password').value;
        
        // Validate inputs
        if (!email || !password) {
            window.CampusIQ.showAlert('Please fill in all fields', 'error');
            return;
        }
        
        // Set loading state
        window.CampusIQ.setLoadingState(submitBtn, true);
        
        try {
            const formData = new FormData(form);
            const response = await fetch(form.action, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': window.CampusIQ.getCookie('csrftoken')
                }
            });
            
            const data = await response.json();
            
            if (data.success) {
                window.CampusIQ.showAlert('Login successful! Redirecting...', 'success');
                setTimeout(() => {
                    window.location.href = data.redirect_url || '/dashboard/';
                }, 1000);
            } else {
                window.CampusIQ.showAlert(data.message || 'Login failed. Please try again.', 'error');
                window.CampusIQ.setLoadingState(submitBtn, false);
            }
        } catch (error) {
            console.error('Login error:', error);
            window.CampusIQ.showAlert('An error occurred. Please try again.', 'error');
            window.CampusIQ.setLoadingState(submitBtn, false);
        }
    });
}

// ===========================
// SIGNUP FORM
// ===========================

function handleSignupForm(form) {
    const passwordInput = form.querySelector('#password');
    const confirmPasswordInput = form.querySelector('#confirm_password');
    
    // Password strength indicator
    if (passwordInput) {
        passwordInput.addEventListener('input', function() {
            updatePasswordStrength(this.value);
        });
    }
    
    // Form submission
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const submitBtn = form.querySelector('#signupBtn');
        const password = passwordInput.value;
        const confirmPassword = confirmPasswordInput.value;
        
        // Validate passwords match
        if (password !== confirmPassword) {
            window.CampusIQ.showAlert('Passwords do not match', 'error');
            return;
        }
        
        // Validate password strength
        if (password.length < 8) {
            window.CampusIQ.showAlert('Password must be at least 8 characters long', 'error');
            return;
        }
        
        // Check terms acceptance
        const termsCheckbox = form.querySelector('#terms');
        if (termsCheckbox && !termsCheckbox.checked) {
            window.CampusIQ.showAlert('Please accept the terms and conditions', 'error');
            return;
        }
        
        // Set loading state
        window.CampusIQ.setLoadingState(submitBtn, true);
        
        try {
            const formData = new FormData(form);
            const response = await fetch(form.action, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': window.CampusIQ.getCookie('csrftoken')
                }
            });
            
            const data = await response.json();
            
            if (data.success) {
                window.CampusIQ.showAlert('Account created successfully! Redirecting...', 'success');
                setTimeout(() => {
                    window.location.href = data.redirect_url || '/dashboard/';
                }, 1000);
            } else {
                window.CampusIQ.showAlert(data.message || 'Signup failed. Please try again.', 'error');
                window.CampusIQ.setLoadingState(submitBtn, false);
            }
        } catch (error) {
            console.error('Signup error:', error);
            window.CampusIQ.showAlert('An error occurred. Please try again.', 'error');
            window.CampusIQ.setLoadingState(submitBtn, false);
        }
    });
}

// ===========================
// PASSWORD STRENGTH
// ===========================

function updatePasswordStrength(password) {
    const strengthFill = document.getElementById('strengthFill');
    const strengthText = document.getElementById('strengthText');
    
    if (!strengthFill || !strengthText) return;
    
    let strength = 0;
    let label = 'Weak';
    let className = 'weak';
    
    if (password.length >= 8) strength++;
    if (password.match(/[a-z]+/)) strength++;
    if (password.match(/[A-Z]+/)) strength++;
    if (password.match(/[0-9]+/)) strength++;
    if (password.match(/[$@#&!]+/)) strength++;
    
    if (strength >= 4) {
        label = 'Strong';
        className = 'strong';
    } else if (strength >= 2) {
        label = 'Medium';
        className = 'medium';
    }
    
    strengthFill.className = `strength-fill ${className}`;
    strengthText.textContent = `Password strength: ${label}`;
}

// ===========================
// GOOGLE AUTHENTICATION
// ===========================

function googleLogin() {
    window.CampusIQ.showAlert('Google login coming soon!', 'info');
    // TODO: Implement Google OAuth
}

function googleSignup() {
    window.CampusIQ.showAlert('Google signup coming soon!', 'info');
    // TODO: Implement Google OAuth
}

// Export functions
window.googleLogin = googleLogin;
window.googleSignup = googleSignup;