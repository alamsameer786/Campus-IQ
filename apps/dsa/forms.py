from django import forms
from .models import DSAProblem, DSATopic, VideoTutorial

class ProblemSubmissionForm(forms.ModelForm):
    """Form for submitting DSA problems"""
    class Meta:
        model = DSAProblem
        fields = ['title', 'problem_text', 'problem_type', 'difficulty',
                 'solution_explanation', 'complexity_analysis', 'hints']
        
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'problem_text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe the problem...'
            }),
            'problem_type': forms.Select(attrs={
                'class': 'form-select',
                'onchange': 'toggleProblemFields(this.value)'
            }),
            'difficulty': forms.Select(attrs={'class': 'form-select'}),
            'solution_explanation': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Explain the solution...'
            }),
            'complexity_analysis': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Time and space complexity...'
            }),
            'hints': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Enter hints separated by new lines...'
            }),
        }

class CodeExecutionForm(forms.Form):
    """Form for code execution"""
    language = forms.ChoiceField(
        choices=[
            ('python', 'Python'),
            ('java', 'Java'),
            ('cpp', 'C++'),
            ('javascript', 'JavaScript'),
        ],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    code = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control code-editor',
            'rows': 10,
            'placeholder': 'Write your code here...'
        })
    )
    stdin = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Input (optional)...'
        })
    )

class VideoSubmissionForm(forms.ModelForm):
    """Form for submitting video tutorials"""
    class Meta:
        model = VideoTutorial
        fields = ['title', 'description', 'youtube_url', 'duration',
                 'instructor', 'language', 'quality']
        
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'youtube_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://youtube.com/watch?v=...'
            }),
            'duration': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Duration in seconds'
            }),
            'instructor': forms.TextInput(attrs={'class': 'form-control'}),
            'language': forms.TextInput(attrs={
                'class': 'form-control',
                'value': 'English'
            }),
            'quality': forms.Select(attrs={'class': 'form-select'}),
        }

class LearningPathForm(forms.Form):
    """Form for creating learning paths"""
    name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    description = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3
        })
    )
    difficulty = forms.ChoiceField(
        choices=DSATopic.DIFFICULTY_LEVELS,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    topics = forms.ModelMultipleChoiceField(
        queryset=DSATopic.objects.filter(is_published=True),
        widget=forms.SelectMultiple(attrs={
            'class': 'form-select',
            'size': 10
        })
    )
    estimated_hours = forms.IntegerField(
        min_value=1,
        max_value=100,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )