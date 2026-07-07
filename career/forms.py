from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import JobApplication, Job, JobCategory
from django.core.exceptions import ValidationError

class JobSeekerRegistrationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter your email'})
    )
    first_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your first name'})
    )
    last_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your last name'})
    )
    phone = forms.CharField(
        max_length=15,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your phone number'})
    )
    
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 'password1', 'password2']
        widgets = {
            'username': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Your email address'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Email Address'
        self.fields['username'].help_text = 'Enter your email address. This will be your username.'
        self.fields['username'].widget.attrs.update({
            'class': 'form-control', 
            'placeholder': 'Your email address'
        })
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Enter password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm password'})
        
        self.fields['username'].help_text = None
        self.fields['email'].required = False
        self.fields['email'].widget = forms.HiddenInput()
    
    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        if username and not cleaned_data.get('email'):
            cleaned_data['email'] = username
        return cleaned_data
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:

            if User.objects.filter(email=email).exists():
                raise forms.ValidationError('This email address is already registered. Please use a different email or try logging in.')
        return email
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if username:

            from django.core.validators import validate_email
            try:
                validate_email(username)
            except ValidationError:
                raise forms.ValidationError('Please enter a valid email address for username.')
            
            if User.objects.filter(username=username).exists():
                raise forms.ValidationError('This email address is already registered as a username.')
        
        return username
    
    def save(self, commit=True):
        user = super().save(commit=False)

        user.email = self.cleaned_data['email'] or self.cleaned_data['username']
        user.username = self.cleaned_data['username']
        
        if commit:
            user.save()
        return user

class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = ['cover_letter', 'resume', 'additional_documents']
        widgets = {
            'cover_letter': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx,.txt'
            }),
            'resume': forms.FileInput(attrs={'class': 'form-control'}),
            'additional_documents': forms.FileInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['resume'].required = True
        self.fields['cover_letter'].required = True
    
    def clean_cover_letter(self):
        cover_letter = self.cleaned_data.get('cover_letter')
        if cover_letter:

            if cover_letter.size > 5 * 1024 * 1024:
                raise forms.ValidationError('Cover letter file size must be under 5MB.')
            
            valid_extensions = ['.pdf', '.doc', '.docx', '.txt']
            extension = '.' + cover_letter.name.split('.')[-1].lower()
            if extension not in valid_extensions:
                raise forms.ValidationError('Please upload a PDF, DOC, DOCX, or TXT file for cover letter.')
        
        return cover_letter
    
    def clean_resume(self):
        resume = self.cleaned_data.get('resume')
        if resume:

            if resume.size > 5 * 1024 * 1024:
                raise forms.ValidationError('Resume file size must be under 5MB.')
           
            valid_extensions = ['.pdf', '.doc', '.docx']
            extension = '.' + resume.name.split('.')[-1].lower()
            if extension not in valid_extensions:
                raise forms.ValidationError('Please upload a PDF, DOC, or DOCX file for resume.')
        
        return resume
    
    def clean_additional_documents(self):
        additional_documents = self.cleaned_data.get('additional_documents')
        if additional_documents:
          
            if additional_documents.size > 5 * 1024 * 1024:
                raise forms.ValidationError('Additional documents file size must be under 5MB.')
           
            valid_extensions = ['.pdf', '.doc', '.docx', '.jpg', '.jpeg', '.png', '.txt']
            extension = '.' + additional_documents.name.split('.')[-1].lower()
            if extension not in valid_extensions:
                raise forms.ValidationError('Please upload PDF, DOC, DOCX, JPG, JPEG, PNG, or TXT files for additional documents.')
        
        return additional_documents

class JobSearchForm(forms.Form):
    query = forms.CharField(
        required=False, 
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Job title, keywords...'
        })
    )
    category = forms.ModelChoiceField(
        queryset=JobCategory.objects.all(), 
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    job_type = forms.ChoiceField(
        choices=[('', 'All Types')] + Job.JOB_TYPES, 
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    location = forms.CharField(
        required=False, 
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Location...'
        })
    )