// ===========================
// MAIN JAVASCRIPT
// ===========================

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initNavbar();
    initAlerts();
    initFormValidation();
    initLazyLoading();
});

// ===========================
// NAVBAR FUNCTIONALITY
// ===========================

function initNavbar() {
    const navToggle = document.getElementById('navToggle');
    const navMenu = document.getElementById('navMenu');
    
    if (navToggle && navMenu) {
        navToggle.addEventListener('click', function() {
            navToggle.classList.toggle('active');
            navMenu.classList.toggle('active');
        });
        
        // Close mobile menu when clicking outside
        document.addEventListener('click', function(event) {
            if (!event.target.closest('.nav-container')) {
                navToggle.classList.remove('active');
                navMenu.classList.remove('active');
            }
        });
        
        // Close mobile menu when clicking on a link
        const navLinks = navMenu.querySelectorAll('.nav-link');
        navLinks.forEach(link => {
            link.addEventListener('click', function() {
                if (window.innerWidth <= 968) {
                    navToggle.classList.remove('active');
                    navMenu.classList.remove('active');
                }
            });
        });
    }
    
    // Navbar scroll effect
    let lastScroll = 0;
    const navbar = document.querySelector('.navbar');
    
    if (navbar) {
        window.addEventListener('scroll', function() {
            const currentScroll = window.pageYOffset;
            
            if (currentScroll > 100) {
                navbar.style.boxShadow = '0 4px 20px rgba(0, 0, 0, 0.1)';
            } else {
                navbar.style.boxShadow = '0 2px 10px rgba(0, 0, 0, 0.05)';
            }
            
            lastScroll = currentScroll;
        });
    }
}

// ===========================
// ALERTS & NOTIFICATIONS
// ===========================

function initAlerts() {
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.animation = 'slideOutRight 0.3s ease-out forwards';
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    });
}

function showAlert(message, type = 'info') {
    const messagesContainer = document.querySelector('.messages-container') || createMessagesContainer();
    
    const alert = document.createElement('div');
    alert.className = `alert alert-${type} alert-dismissible`;
    alert.innerHTML = `
        <span>${message}</span>
        <button type="button" class="close-alert" onclick="this.parentElement.remove()">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    messagesContainer.appendChild(alert);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        alert.style.animation = 'slideOutRight 0.3s ease-out forwards';
        setTimeout(() => alert.remove(), 300);
    }, 5000);
}

function createMessagesContainer() {
    const container = document.createElement('div');
    container.className = 'messages-container';
    document.body.appendChild(container);
    return container;
}

// ===========================
// FORM VALIDATION
// ===========================

function initFormValidation() {
    const forms = document.querySelectorAll('form[data-validate]');
    
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!validateForm(form)) {
                e.preventDefault();
            }
        });
        
        // Real-time validation
        const inputs = form.querySelectorAll('input, textarea, select');
        inputs.forEach(input => {
            input.addEventListener('blur', function() {
                validateField(input);
            });
        });
    });
}

function validateForm(form) {
    let isValid = true;
    const inputs = form.querySelectorAll('[required]');
    
    inputs.forEach(input => {
        if (!validateField(input)) {
            isValid = false;
        }
    });
    
    return isValid;
}

function validateField(field) {
    const value = field.value.trim();
    const fieldName = field.name;
    let errorMessage = '';
    
    // Clear previous errors
    clearFieldError(field);
    
    // Required field validation
    if (field.hasAttribute('required') && !value) {
        errorMessage = 'This field is required';
    }
    
    // Email validation
    else if (field.type === 'email' && value) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(value)) {
            errorMessage = 'Please enter a valid email address';
        }
    }
    
    // Password validation
    else if (field.type === 'password' && field.name === 'password' && value) {
        if (value.length < 8) {
            errorMessage = 'Password must be at least 8 characters long';
        }
    }
    
    // Confirm password validation
    else if (field.name === 'confirm_password' && value) {
        const password = document.querySelector('input[name="password"]');
        if (password && value !== password.value) {
            errorMessage = 'Passwords do not match';
        }
    }
    
    if (errorMessage) {
        showFieldError(field, errorMessage);
        return false;
    }
    
    return true;
}

function showFieldError(field, message) {
    field.classList.add('is-invalid');
    const errorElement = field.parentElement.querySelector('.error-message') || 
                         createErrorElement(field);
    errorElement.textContent = message;
    errorElement.style.display = 'block';
}

function clearFieldError(field) {
    field.classList.remove('is-invalid');
    const errorElement = field.parentElement.querySelector('.error-message');
    if (errorElement) {
        errorElement.textContent = '';
        errorElement.style.display = 'none';
    }
}

function createErrorElement(field) {
    const errorElement = document.createElement('span');
    errorElement.className = 'error-message';
    errorElement.id = `${field.name}Error`;
    field.parentElement.appendChild(errorElement);
    return errorElement;
}

// ===========================
// PASSWORD TOGGLE
// ===========================

function togglePassword(inputId) {
    const input = document.getElementById(inputId);
    const button = input.nextElementSibling;
    const icon = button.querySelector('i');
    
    if (input.type === 'password') {
        input.type = 'text';
        icon.classList.remove('fa-eye');
        icon.classList.add('fa-eye-slash');
    } else {
        input.type = 'password';
        icon.classList.remove('fa-eye-slash');
        icon.classList.add('fa-eye');
    }
}

// ===========================
// LAZY LOADING
// ===========================

function initLazyLoading() {
    const images = document.querySelectorAll('img[data-src]');
    
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.removeAttribute('data-src');
                    imageObserver.unobserve(img);
                }
            });
        });
        
        images.forEach(img => imageObserver.observe(img));
    } else {
        // Fallback for browsers that don't support IntersectionObserver
        images.forEach(img => {
            img.src = img.dataset.src;
            img.removeAttribute('data-src');
        });
    }
}

// ===========================
// UTILITY FUNCTIONS
// ===========================

// Debounce function for search/filter
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Format date
function formatDate(date) {
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    return new Date(date).toLocaleDateString('en-US', options);
}

// Format time ago
function timeAgo(date) {
    const seconds = Math.floor((new Date() - new Date(date)) / 1000);
    
    let interval = seconds / 31536000;
    if (interval > 1) return Math.floor(interval) + ' years ago';
    
    interval = seconds / 2592000;
    if (interval > 1) return Math.floor(interval) + ' months ago';
    
    interval = seconds / 86400;
    if (interval > 1) return Math.floor(interval) + ' days ago';
    
    interval = seconds / 3600;
    if (interval > 1) return Math.floor(interval) + ' hours ago';
    
    interval = seconds / 60;
    if (interval > 1) return Math.floor(interval) + ' minutes ago';
    
    return 'Just now';
}

// Copy to clipboard
function copyToClipboard(text) {
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(() => {
            showAlert('Copied to clipboard!', 'success');
        }).catch(() => {
            showAlert('Failed to copy', 'error');
        });
    } else {
        // Fallback for older browsers
        const textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.style.position = 'fixed';
        textarea.style.opacity = 0;
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);
        showAlert('Copied to clipboard!', 'success');
    }
}

// Loading state
function setLoadingState(button, isLoading) {
    const spinner = button.querySelector('.spinner');
    const text = button.querySelector('span:not(.spinner)') || button.childNodes[0];
    
    if (isLoading) {
        button.disabled = true;
        if (spinner) spinner.style.display = 'inline-block';
        if (text && text.nodeType === Node.TEXT_NODE) {
            button.dataset.originalText = text.textContent;
        }
    } else {
        button.disabled = false;
        if (spinner) spinner.style.display = 'none';
        if (button.dataset.originalText && text && text.nodeType === Node.TEXT_NODE) {
            text.textContent = button.dataset.originalText;
        }
    }
}

// Smooth scroll
function smoothScrollTo(target, duration = 800) {
    const targetElement = typeof target === 'string' ? document.querySelector(target) : target;
    if (!targetElement) return;
    
    const targetPosition = targetElement.getBoundingClientRect().top + window.pageYOffset - 80;
    const startPosition = window.pageYOffset;
    const distance = targetPosition - startPosition;
    let startTime = null;
    
    function animation(currentTime) {
        if (startTime === null) startTime = currentTime;
        const timeElapsed = currentTime - startTime;
        const run = ease(timeElapsed, startPosition, distance, duration);
        window.scrollTo(0, run);
        if (timeElapsed < duration) requestAnimationFrame(animation);
    }
    
    function ease(t, b, c, d) {
        t /= d / 2;
        if (t < 1) return c / 2 * t * t + b;
        t--;
        return -c / 2 * (t * (t - 2) - 1) + b;
    }
    
    requestAnimationFrame(animation);
}

// AJAX helper
async function fetchAPI(url, options = {}) {
    try {
        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            }
        };
        
        const response = await fetch(url, { ...defaultOptions, ...options });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('Fetch error:', error);
        showAlert('An error occurred. Please try again.', 'error');
        throw error;
    }
}

// Get CSRF token
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Export functions for use in other scripts
window.CampusIQ = {
    showAlert,
    validateField,
    togglePassword,
    debounce,
    formatDate,
    timeAgo,
    copyToClipboard,
    setLoadingState,
    smoothScrollTo,
    fetchAPI,
    getCookie
};

// Main JavaScript for CampusIQ

$(document).ready(function() {
    // Initialize tooltips
    $('[data-bs-toggle="tooltip"]').tooltip();
    
    // Initialize popovers
    $('[data-bs-toggle="popover"]').popover();
    
    // Auto-dismiss alerts after 5 seconds
    setTimeout(function() {
        $('.alert').alert('close');
    }, 5000);
    
    // File upload preview
    $('input[type="file"]').change(function() {
        const file = this.files[0];
        if (file) {
            const preview = $('#file-preview');
            const fileSize = (file.size / (1024 * 1024)).toFixed(2);
            const fileName = file.name;
            
            preview.html(`
                <div class="alert alert-info">
                    <strong>Selected File:</strong> ${fileName}<br>
                    <strong>Size:</strong> ${fileSize} MB<br>
                    <strong>Type:</strong> ${file.type || 'Unknown'}
                </div>
            `);
        }
    });
    
    // Toggle question fields based on type
    $('select[name="question_type"]').change(function() {
        const type = $(this).val();
        $('.question-fields').hide();
        $(`#${type}-fields`).show();
    });
    
    // Quiz timer
    if ($('#quiz-timer').length) {
        let timeLeft = parseInt($('#quiz-timer').data('time'));
        const timerElement = $('#quiz-timer');
        
        const timerInterval = setInterval(function() {
            if (timeLeft <= 0) {
                clearInterval(timerInterval);
                alert('Time\'s up! Submitting quiz...');
                $('#quiz-form').submit();
                return;
            }
            
            const minutes = Math.floor(timeLeft / 60);
            const seconds = timeLeft % 60;
            timerElement.text(`${minutes}:${seconds.toString().padStart(2, '0')}`);
            timeLeft--;
        }, 1000);
    }
    
    // Code execution
    $('#execute-code').click(function() {
        const code = $('#code-editor').val();
        const language = $('#language-select').val();
        const stdin = $('#stdin-input').val();
        
        if (!code.trim()) {
            alert('Please write some code first!');
            return;
        }
        
        $(this).prop('disabled', true).html('<span class="spinner-border spinner-border-sm"></span> Running...');
        
        $.ajax({
            url: '/dsa/execute-code/',
            type: 'POST',
            data: {
                code: code,
                language: language,
                stdin: stdin,
                csrfmiddlewaretoken: $('input[name="csrfmiddlewaretoken"]').val()
            },
            success: function(response) {
                $('#output-result').html(`
                    <div class="alert ${response.status === 'success' ? 'alert-success' : 'alert-danger'}">
                        <strong>Status:</strong> ${response.status}<br>
                        <strong>Output:</strong><br>
                        <pre class="mt-2">${response.stdout || response.stderr}</pre>
                        ${response.execution_time ? `<strong>Execution Time:</strong> ${response.execution_time.toFixed(2)}s` : ''}
                    </div>
                `);
            },
            error: function() {
                $('#output-result').html(`
                    <div class="alert alert-danger">
                        An error occurred while executing the code. Please try again.
                    </div>
                `);
            },
            complete: function() {
                $('#execute-code').prop('disabled', false).text('Run Code');
            }
        });
    });
    
    // Video progress tracking
    if ($('#video-player').length) {
        const video = $('#video-player')[0];
        const videoId = $('#video-player').data('video-id');
        
        // Send progress every 30 seconds
        setInterval(function() {
            if (!video.paused) {
                $.ajax({
                    url: `/videos/${videoId}/update-progress/`,
                    type: 'POST',
                    data: JSON.stringify({
                        watched_seconds: Math.floor(video.currentTime),
                        total_seconds: Math.floor(video.duration)
                    }),
                    contentType: 'application/json',
                    headers: {
                        'X-CSRFToken': $('input[name="csrfmiddlewaretoken"]').val()
                    }
                });
            }
        }, 30000);
    }
    
    // Note rating stars
    $('.star-rating .star').click(function() {
        const rating = $(this).data('value');
        $('.star-rating .star').each(function() {
            if ($(this).data('value') <= rating) {
                $(this).addClass('text-warning').removeClass('text-muted');
            } else {
                $(this).addClass('text-muted').removeClass('text-warning');
            }
        });
        $('#rating-value').val(rating);
    });
    
    // Search functionality
    $('#search-input').keyup(function() {
        const searchTerm = $(this).val().toLowerCase();
        $('.searchable-item').each(function() {
            const text = $(this).text().toLowerCase();
            if (text.includes(searchTerm)) {
                $(this).show();
            } else {
                $(this).hide();
            }
        });
    });
    
    // Load more content
    $('.load-more').click(function() {
        const button = $(this);
        const url = button.data('url');
        const page = button.data('page') || 2;
        
        button.prop('disabled', true).html('<span class="spinner-border spinner-border-sm"></span> Loading...');
        
        $.ajax({
            url: url,
            data: { page: page },
            success: function(data) {
                $('#content-container').append(data.html);
                button.data('page', page + 1);
                
                if (!data.has_next) {
                    button.hide();
                }
            },
            complete: function() {
                button.prop('disabled', false).text('Load More');
            }
        });
    });
    
    // Smooth scroll for anchor links
    $('a[href^="#"]').click(function(e) {
        e.preventDefault();
        const target = $(this).attr('href');
        if (target !== '#') {
            $('html, body').animate({
                scrollTop: $(target).offset().top - 70
            }, 500);
        }
    });
    
    // Auto-save notes
    let saveTimeout;
    $('.auto-save').keyup(function() {
        clearTimeout(saveTimeout);
        saveTimeout = setTimeout(function() {
            // Implement auto-save logic here
            console.log('Auto-saving...');
        }, 2000);
    });
    
    // Initialize Select2 for multiple select
    if ($.fn.select2) {
        $('.select2').select2({
            theme: 'bootstrap5',
            placeholder: 'Select options',
            allowClear: true
        });
    }
    
    // Confirm before delete
    $('.confirm-delete').click(function(e) {
        if (!confirm('Are you sure you want to delete this item?')) {
            e.preventDefault();
        }
    });
    
    // Copy to clipboard
    $('.copy-btn').click(function() {
        const text = $(this).data('text');
        navigator.clipboard.writeText(text).then(function() {
            const originalText = $(this).html();
            $(this).html('<i class="fas fa-check"></i> Copied!');
            setTimeout(() => $(this).html(originalText), 2000);
        }.bind(this));
    });
    
    // Theme switcher (light/dark mode)
    $('#theme-switch').change(function() {
        if ($(this).is(':checked')) {
            $('body').addClass('dark-mode');
            localStorage.setItem('theme', 'dark');
        } else {
            $('body').removeClass('dark-mode');
            localStorage.setItem('theme', 'light');
        }
    });
    
    // Load saved theme
    if (localStorage.getItem('theme') === 'dark') {
        $('#theme-switch').prop('checked', true);
        $('body').addClass('dark-mode');
    }
});

// Utility functions
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function formatDuration(seconds) {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    if (hours > 0) {
        return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    } else {
        return `${minutes}:${secs.toString().padStart(2, '0')}`;
    }
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Dark mode styles
$(document).ready(function() {
    const darkModeStyles = `
        <style>
            body.dark-mode {
                background-color: #121212;
                color: #ffffff;
            }
            
            body.dark-mode .card {
                background-color: #1e1e1e;
                color: #ffffff;
                border-color: #333;
            }
            
            body.dark-mode .table {
                background-color: #1e1e1e;
                color: #ffffff;
            }
            
            body.dark-mode .form-control,
            body.dark-mode .form-select {
                background-color: #2d2d2d;
                border-color: #444;
                color: #ffffff;
            }
            
            body.dark-mode .modal-content {
                background-color: #1e1e1e;
                color: #ffffff;
            }
        </style>
    `;
    $('head').append(darkModeStyles);
});