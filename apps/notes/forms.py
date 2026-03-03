from django import forms
from .models import Note, Subject

class NoteUploadForm(forms.ModelForm):
    """Form for uploading notes"""
    subject = forms.ModelChoiceField(
        queryset=Subject.objects.all(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        required=True
    )
    
    class Meta:
        model = Note
        fields = ['title', 'description', 'file', 'difficulty', 'tags']
        
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Note title...'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Description of the note content...'
            }),
            'file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx,.pptx,.txt'
            }),
            'difficulty': forms.Select(attrs={'class': 'form-select'}),
            'tags': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter tags separated by commas'
            }),
        }
    
    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            # Check file size (10MB limit)
            max_size = 10 * 1024 * 1024
            if file.size > max_size:
                raise forms.ValidationError(f"File size must be under 10MB. Current size: {file.size / (1024*1024):.2f}MB")
            
            # Check file extension
            allowed_extensions = ['pdf', 'doc', 'docx', 'pptx', 'txt']
            ext = file.name.split('.')[-1].lower()
            if ext not in allowed_extensions:
                raise forms.ValidationError(f"Only {', '.join(allowed_extensions)} files are allowed.")
        
        return file
    
    def clean_tags(self):
        tags = self.cleaned_data.get('tags', '')
        if tags:
            # Convert comma-separated tags to list
            tag_list = [tag.strip() for tag in tags.split(',') if tag.strip()]
            return tag_list
        return []

class NoteReviewForm(forms.ModelForm):
    """Form for reviewing notes"""
    class Meta:
        model = Note
        fields = ['status', 'rejection_reason']
        
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'rejection_reason': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Reason for rejection (if applicable)...'
            }),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get('status')
        rejection_reason = cleaned_data.get('rejection_reason')
        
        if status == 'rejected' and not rejection_reason:
            self.add_error('rejection_reason', 'Please provide a reason for rejection.')
        
        return cleaned_data