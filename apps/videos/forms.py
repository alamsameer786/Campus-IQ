from django import forms
from .models import LearningVideo, VideoPlaylist, VideoCategory

class VideoUploadForm(forms.ModelForm):
    """Form for uploading videos"""
    duration_minutes = forms.IntegerField(
        min_value=0,
        max_value=180,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Minutes'
        })
    )
    duration_seconds = forms.IntegerField(
        min_value=0,
        max_value=59,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Seconds'
        })
    )
    
    class Meta:
        model = LearningVideo
        fields = ['title', 'description', 'video_file', 'thumbnail',
                 'video_type', 'quality', 'semester', 'subject', 'topic', 'instructor']
        
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Video title...'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe the video content...'
            }),
            'video_file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'video/*'
            }),
            'thumbnail': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'video_type': forms.Select(attrs={'class': 'form-select'}),
            'quality': forms.Select(attrs={'class': 'form-select'}),
            'semester': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '8'
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Data Structures, Calculus'
            }),
            'topic': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Specific topic (optional)'
            }),
            'instructor': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Name of instructor (optional)'
            }),
        }
    
    categories = forms.ModelMultipleChoiceField(
        queryset=VideoCategory.objects.all(),
        widget=forms.SelectMultiple(attrs={'class': 'form-select'}),
        required=False
    )
    
    def clean_video_file(self):
        video_file = self.cleaned_data.get('video_file')
        if video_file:
            # Check file size (100MB limit)
            max_size = 100 * 1024 * 1024  # 100MB
            if video_file.size > max_size:
                raise forms.ValidationError(f"Video file too large. Maximum size is 100MB.")
            
            # Check file extension
            allowed_extensions = ['mp4', 'avi', 'mov', 'wmv', 'flv', 'mkv', 'webm']
            ext = video_file.name.split('.')[-1].lower()
            if ext not in allowed_extensions:
                raise forms.ValidationError(f"Unsupported file format. Allowed: {', '.join(allowed_extensions)}")
        
        return video_file

class PlaylistForm(forms.ModelForm):
    """Form for creating playlists"""
    class Meta:
        model = VideoPlaylist
        fields = ['name', 'description', 'is_public']
        
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Playlist name...'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Playlist description...'
            }),
            'is_public': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

class CommentForm(forms.ModelForm):
    """Form for adding comments"""
    class Meta:
        model = VideoComment
        fields = ['comment', 'timestamp']
        
        widgets = {
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Add a comment...'
            }),
            'timestamp': forms.HiddenInput(),
        }