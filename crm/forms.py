#forms.py
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Profile
from django import forms
from .models import Video
from .models import Doubt
from .models import Feedback
from .models import Material
from .models import Assignment, AssignmentSubmission
from django.utils import timezone
from django.forms.widgets import PasswordInput, TextInput


# - Create/Register a user (Model Form)

class CreateUserForm(UserCreationForm):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('staff', 'Staff'),
    )
    role = forms.ChoiceField(choices=ROLE_CHOICES)
    profile_pic = forms.ImageField(required=False)

    class Meta:

        model = User
        fields = ['username', 'email', 'password1', 'password2', 'role','profile_pic']
        
    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            Profile.objects.create(user=user,role=self.cleaned_data['role'],profile_pic=self.cleaned_data.get('profile_pic')
            )
        return user

# - Authenticate a user (Model Form)

class LoginForm(AuthenticationForm):

    username = forms.CharField(widget=TextInput())
    password = forms.CharField(widget=PasswordInput())



class VideoUploadForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ['title', 'file']


class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ['title', 'description', 'file', 'due_date']
        # Temporarily remove 'course' from fields until model is fixed
        widgets = {
            'due_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

class AssignmentSubmissionForm(forms.ModelForm):
    class Meta:
        model = AssignmentSubmission
        fields = ['submission_file']


class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = ['title', 'description', 'subject', 'file']


class DoubtForm(forms.ModelForm):
    class Meta:
        model = Doubt
        fields = ['question']
        widgets = {
            'question': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Enter your doubt here...'}),
        }

class StaffReplyForm(forms.ModelForm):
    class Meta:
        model = Doubt
        fields = ['reply']
        widgets = {
            'reply': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Enter your reply...'})
        }




class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter your feedback here...'
            }),
        }

