# CampusIQ Frontend Documentation

## Overview
This package contains all the frontend templates, CSS, and JavaScript files for the CampusIQ project.

## Project Structure

```
CampusIQ/
├── templates/
│   ├── base.html                    # Base template with navbar and footer
│   ├── home.html                    # Landing page
│   ├── auth/
│   │   ├── login.html              # Login page
│   │   └── signup.html             # Signup page
│   ├── dashboard/
│   │   └── dashboard.html          # Student dashboard
│   └── notes/
│       └── notes_list.html         # Notes library
│
├── static/
│   ├── css/
│   │   ├── main.css                # Global styles and utilities
│   │   ├── navbar.css              # Navigation bar styles
│   │   ├── footer.css              # Footer styles (to be created)
│   │   ├── auth.css                # Authentication page styles
│   │   ├── home.css                # Home page styles
│   │   ├── dashboard.css           # Dashboard styles (to be created)
│   │   ├── notes.css               # Notes page styles (to be created)
│   │   ├── quizzes.css             # Quiz page styles (to be created)
│   │   └── dsa.css                 # DSA module styles (to be created)
│   │
│   └── js/
│       ├── main.js                 # Core JavaScript utilities
│       ├── auth.js                 # Authentication functionality
│       ├── dashboard.js            # Dashboard interactions (to be created)
│       ├── notes.js                # Notes functionality (to be created)
│       ├── quizzes.js              # Quiz generator (to be created)
│       └── dsa.js                  # DSA module (to be created)
```

## Features Implemented

### 1. Base Template (base.html)
- **Responsive Navigation Bar**
  - Logo and branding
  - Authenticated/unauthenticated menu items
  - Dropdown for user profile
  - Mobile hamburger menu
  - Role-based navigation (Student, Faculty, Admin)

- **Flash Messages**
  - Auto-dismissible alerts
  - Support for success, error, warning, info types
  - Animated slide-in/slide-out

- **Footer**
  - Quick links
  - Social media icons
  - Contact information
  - Copyright notice

### 2. Home Page (home.html)
- **Hero Section**
  - Animated gradient background
  - Floating cards with features
  - CTA buttons
  - Responsive design

- **Features Grid**
  - 6 feature cards with icons
  - Hover effects
  - Link to respective modules

- **Statistics Section**
  - Student count
  - Notes shared
  - Quizzes generated
  - Videos available

- **How It Works**
  - 3-step process
  - Animated arrows
  - Clear call-to-action

### 3. Authentication Pages
- **Login Page (login.html)**
  - Email/password form
  - Remember me checkbox
  - Forgot password link
  - Google OAuth integration (placeholder)
  - Password visibility toggle
  - Real-time validation

- **Signup Page (signup.html)**
  - Full name, email, password fields
  - Semester and branch selection
  - Password strength indicator
  - Password confirmation
  - Terms acceptance checkbox
  - Google OAuth integration (placeholder)
  - Split-screen design with benefits

### 4. Dashboard (dashboard.html)
- **Welcome Section**
  - Personalized greeting
  - User information card
  - Role and semester display

- **Quick Stats**
  - Notes accessed
  - Quizzes attempted
  - Videos watched
  - Contributions made

- **Quick Actions**
  - Upload notes
  - Generate quiz
  - Practice DSA
  - Upload video

- **Recent Activity**
  - Timeline view
  - Activity cards
  - Time stamps

- **Learning Suggestions**
  - Personalized recommendations
  - Continue learning links
  - Subject-based suggestions

### 5. Notes Library (notes_list.html)
- **Search and Filter**
  - Text search
  - Semester filter
  - Subject filter
  - Sort options (latest, popular, downloads)

- **Notes Grid**
  - Card-based layout
  - Verification badges
  - Download/view buttons
  - Author information
  - Tags and metadata

- **Pagination**
  - Previous/next buttons
  - Page numbers
  - First/last page navigation

## CSS Architecture

### Design System (main.css)
```css
/* CSS Variables */
--primary-color: #6366f1
--secondary-color: #ec4899
--success: #10b981
--warning: #f59e0b
--error: #ef4444

/* Typography Scale */
--font-size-xs: 0.75rem
--font-size-sm: 0.875rem
--font-size-base: 1rem
--font-size-lg: 1.125rem
--font-size-xl: 1.25rem
--font-size-2xl: 1.5rem
--font-size-3xl: 1.875rem
--font-size-4xl: 2.25rem

/* Spacing Scale */
--spacing-xs: 0.25rem
--spacing-sm: 0.5rem
--spacing-md: 1rem
--spacing-lg: 1.5rem
--spacing-xl: 2rem
--spacing-2xl: 3rem
--spacing-3xl: 4rem
```

### Component Styles
- **Buttons**: Primary, secondary, outline, social
- **Forms**: Input fields, selects, textareas, validation
- **Cards**: Standard cards with header, body, footer
- **Badges & Tags**: Color-coded status indicators
- **Alerts**: Success, error, warning, info messages

### Utility Classes
- Spacing utilities (mt-1 through mt-5, mb-1 through mb-5)
- Text alignment (text-center, text-right)
- Gradient text effect
- Loading spinner
- Empty states

## JavaScript Features

### Core Utilities (main.js)
```javascript
// Available global functions
window.CampusIQ = {
    showAlert(message, type)         // Display notifications
    validateField(field)              // Form field validation
    togglePassword(inputId)           // Show/hide password
    debounce(func, wait)             // Debounce utility
    formatDate(date)                  // Format dates
    timeAgo(date)                     // Relative time display
    copyToClipboard(text)            // Copy text to clipboard
    setLoadingState(button, bool)    // Button loading state
    smoothScrollTo(target)            // Smooth scrolling
    fetchAPI(url, options)            // AJAX helper
    getCookie(name)                   // Get CSRF token
}
```

### Authentication (auth.js)
- Form validation
- Password strength meter
- AJAX form submission
- Error handling
- Success redirects
- Google OAuth integration (placeholder)

### Navigation
- Mobile menu toggle
- Dropdown menus
- Scroll effects
- Active link highlighting

## Responsive Design

### Breakpoints
```css
/* Tablet */
@media (max-width: 968px) {
    /* Styles for tablets and below */
}

/* Mobile */
@media (max-width: 480px) {
    /* Styles for mobile phones */
}
```

### Mobile Optimizations
- Hamburger menu for navigation
- Stacked form layouts
- Touch-friendly buttons (min 44x44px)
- Reduced font sizes
- Single-column grids
- Simplified animations

## Browser Support
- Chrome (latest 2 versions)
- Firefox (latest 2 versions)
- Safari (latest 2 versions)
- Edge (latest 2 versions)

## Dependencies

### External Libraries
```html
<!-- Font Awesome 6.4.0 -->
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">

<!-- Google Fonts - Inter -->
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
```

## Color Palette

### Primary Colors
- Primary: #6366f1 (Indigo)
- Primary Dark: #4f46e5
- Primary Light: #818cf8
- Secondary: #ec4899 (Pink)

### Gradients
- Gradient 1: #667eea → #764ba2
- Gradient 2: #f093fb → #f5576c
- Gradient 3: #4facfe → #00f2fe
- Gradient 4: #43e97b → #38f9d7

### Semantic Colors
- Success: #10b981 (Green)
- Warning: #f59e0b (Amber)
- Error: #ef4444 (Red)
- Info: #3b82f6 (Blue)

## Animations

### Keyframe Animations
- `fadeIn` - Fade in effect
- `fadeInUp` - Fade in with upward motion
- `slideInRight` - Slide in from right
- `slideOutRight` - Slide out to right
- `float` - Floating effect
- `float-card` - Card floating animation
- `spin` - Loading spinner rotation
- `rotate` - 360° rotation

### Transitions
- Fast: 150ms
- Base: 300ms
- Slow: 500ms
- Easing: cubic-bezier(0.4, 0, 0.2, 1)

## Best Practices

### Performance
1. Use CSS variables for consistency
2. Minimize DOM manipulation
3. Debounce scroll/resize events
4. Lazy load images
5. Minimize repaints/reflows

### Accessibility
1. Semantic HTML5 elements
2. ARIA labels where needed
3. Keyboard navigation support
4. Focus indicators
5. Sufficient color contrast (WCAG AA)

### Code Organization
1. Modular CSS files by feature
2. Consistent naming conventions
3. Comments for complex sections
4. Reusable utility classes
5. Mobile-first approach

## Integration with Django

### URL Configuration Required
```python
# In your Django urls.py
urlpatterns = [
    path('', views.home, name='home'),
    path('accounts/login/', views.login_view, name='accounts:login'),
    path('accounts/signup/', views.signup_view, name='accounts:signup'),
    path('accounts/logout/', views.logout_view, name='accounts:logout'),
    path('accounts/profile/', views.profile_view, name='accounts:profile'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('notes/', views.notes_list, name='notes:list'),
    path('notes/upload/', views.notes_upload, name='notes:upload'),
    path('notes/<id>/', views.notes_detail, name='notes:detail'),
    # ... more URLs
]
```

### Context Variables Needed
```python
# For dashboard.html
context = {
    'user': request.user,
    'notes_count': 0,
    'quizzes_taken': 0,
    'videos_watched': 0,
    'contributions': 0,
    'recent_notes': [],
    'recent_activities': [],
    'user_contributions': {
        'notes': 0,
        'videos': 0,
        'downloads': 0,
    }
}
```

## Next Steps

### Templates to Create
1. ✅ Base template
2. ✅ Home page
3. ✅ Login page
4. ✅ Signup page
5. ✅ Dashboard
6. ✅ Notes list
7. ⏳ Notes detail page
8. ⏳ Notes upload page
9. ⏳ Quiz generator page
10. ⏳ Quiz taking page
11. ⏳ DSA topics page
12. ⏳ DSA learning page
13. ⏳ Video list page
14. ⏳ Video player page
15. ⏳ Hall of Fame page
16. ⏳ Profile page

### CSS Files to Create
1. ✅ main.css
2. ✅ navbar.css
3. ✅ auth.css
4. ✅ home.css
5. ⏳ footer.css
6. ⏳ dashboard.css
7. ⏳ notes.css
8. ⏳ quizzes.css
9. ⏳ dsa.css
10. ⏳ videos.css

### JS Files to Create
1. ✅ main.js
2. ✅ auth.js
3. ⏳ dashboard.js
4. ⏳ notes.js
5. ⏳ quizzes.js
6. ⏳ dsa.js
7. ⏳ videos.js

## Customization Guide

### Changing Colors
Edit the CSS variables in `static/css/main.css`:
```css
:root {
    --primary-color: #YOUR_COLOR;
    --gradient-1: linear-gradient(135deg, #COLOR1 0%, #COLOR2 100%);
}
```

### Changing Fonts
Update the Google Fonts import in `templates/base.html`:
```html
<link href="https://fonts.googleapis.com/css2?family=YOUR_FONT:wght@...&display=swap" rel="stylesheet">
```

### Adding New Components
1. Create HTML structure
2. Add CSS in appropriate file or create new file
3. Add JavaScript if needed
4. Test responsive behavior
5. Document in this README

## Support
For issues or questions, contact: support@campusiq.com

## License
© 2024 CampusIQ. All rights reserved.