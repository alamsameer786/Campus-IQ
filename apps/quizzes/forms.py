from django import forms
from .models import QuizTemplate, QuestionBank

class QuizGenerationForm(forms.Form):
    """Form for generating quizzes"""
    SEMESTER_CHOICES = [(i, f"Semester {i}") for i in range(1, 9)]
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]
    
    semester = forms.ChoiceField(
        choices=SEMESTER_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    subject = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., Data Structures, Calculus'
        })
    )
    
    topic = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Optional: Specific topic'
        })
    )
    
    difficulty = forms.ChoiceField(
        choices=DIFFICULTY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    question_count = forms.IntegerField(
        min_value=5,
        max_value=50,
        initial=10,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Number of questions'
        })
    )
    
    time_limit = forms.IntegerField(
        min_value=5,
        max_value=180,
        initial=30,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Time limit in minutes'
        })
    )

class QuestionSubmissionForm(forms.ModelForm):
    """Form for submitting new questions"""
    class Meta:
        model = QuestionBank
        fields = ['question_text', 'question_type', 'difficulty', 
                 'semester', 'subject', 'topic', 'explanation']
        
        widgets = {
            'question_text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter your question here...'
            }),
            'question_type': forms.Select(attrs={'class': 'form-select'}),
            'difficulty': forms.Select(attrs={'class': 'form-select'}),
            'semester': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '8'
            }),
            'subject': forms.TextInput(attrs={'class': 'form-control'}),
            'topic': forms.TextInput(attrs={'class': 'form-control'}),
            'explanation': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Optional: Explanation of the answer'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['question_type'].widget.attrs.update({
            'onchange': 'toggleQuestionFields(this.value)'
        })

class MCQForm(forms.Form):
    """Form for MCQ options"""
    option_a = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Option A'})
    )
    option_b = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Option B'})
    )
    option_c = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Option C (optional)'})
    )
    option_d = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Option D (optional)'})
    )
    correct_answer = forms.ChoiceField(
        choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')],
        widget=forms.Select(attrs={'class': 'form-select'})
    )

class TrueFalseForm(forms.Form):
    """Form for True/False questions"""
    is_true = forms.ChoiceField(
        choices=[('true', 'True'), ('false', 'False')],
        widget=forms.Select(attrs={'class': 'form-select'})
    )

class ShortAnswerForm(forms.Form):
    """Form for Short Answer questions"""
    expected_answer = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2,
            'placeholder': 'Expected answer (optional)'
        })
    )
    keywords = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Keywords separated by commas'
        }),
        help_text="Important keywords that should appear in the answer"
    )

class QuizTemplateForm(forms.ModelForm):
    """Form for creating quiz templates"""
    class Meta:
        model = QuizTemplate
        fields = ['name', 'description', 'semester', 'subject', 'topic',
                 'difficulty', 'total_questions', 'time_limit',
                 'mcq_count', 'tf_count', 'short_count']
        
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2
            }),
            'semester': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '8'
            }),
            'subject': forms.TextInput(attrs={'class': 'form-control'}),
            'topic': forms.TextInput(attrs={'class': 'form-control'}),
            'difficulty': forms.Select(attrs={'class': 'form-select'}),
            'total_questions': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '5',
                'max': '50'
            }),
            'time_limit': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '5',
                'max': '180'
            }),
            'mcq_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'tf_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'short_count': forms.NumberInput(attrs={'class': 'form-control'}),
        }