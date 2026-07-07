import os
import re
from django import forms
from .models import Event
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import VideoFeedback
from .models import GalleryImage

class VideoFeedbackForm(forms.ModelForm):
    class Meta:
        model = VideoFeedback
        fields = ['title', 'video_file', 'thumbnail', 'customer_name', 'customer_position']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'video_file': forms.FileInput(attrs={
                'class': 'form-control', 
                'accept': 'video/*',
                'id': 'video-file-input'
            }),
            'thumbnail': forms.FileInput(attrs={
                'class': 'form-control', 
                'accept': 'image/*',
                'id': 'thumbnail-input'
            }),
            'customer_name': forms.TextInput(attrs={'class': 'form-control'}),
            'customer_position': forms.TextInput(attrs={'class': 'form-control'}),
        }
    
    def clean_video_file(self):
        video_file = self.cleaned_data.get('video_file')
        if video_file:
            if video_file.size > 100 * 1024 * 1024:
                raise forms.ValidationError("Video file too large ( > 100MB )")
            
            valid_extensions = ['.mp4', '.mov', '.avi', '.wmv', '.webm']
            ext = os.path.splitext(video_file.name)[1].lower()
            if ext not in valid_extensions:
                raise forms.ValidationError("Unsupported file format. Supported formats: MP4, MOV, AVI, WMV, WEBM")
        
        return video_file

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'description', 'location', 'image']
        widgets = {
            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Dar es Salaam, Tanzania',
            }),
        }

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image:
            # 5 MB limit
            max_size = 5 * 1024 * 1024
            if image.size > max_size:
                raise ValidationError("Image file too large ( > 5MB ).")
            valid_types = ['image/jpeg', 'image/png']
            content_type = getattr(image, 'content_type', None)
            if content_type not in valid_types:
                raise ValidationError("Only JPEG and PNG images are allowed.")
        return image

# ADD THIS CUSTOM FORM FOR EDITING
class EventEditForm(forms.ModelForm):
    remove_image = forms.BooleanField(
        required=False, 
        label='Remove current image',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    keep_image = forms.BooleanField(
        required=False, 
        label='Keep current image',
        initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    class Meta:
        model = Event
        fields = ['title', 'description', 'location', 'image']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['image'].required = False
        self.fields['location'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'e.g. Dar es Salaam, Tanzania',
        })
    
    def clean(self):
        cleaned_data = super().clean()
        remove_image = cleaned_data.get('remove_image')
        keep_image = cleaned_data.get('keep_image')
        
        # Validate that both remove and keep are not checked at the same time
        if remove_image and keep_image:
            raise ValidationError("Cannot both remove and keep the current image.")
        
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        
        remove_image = self.cleaned_data.get('remove_image')
        keep_image = self.cleaned_data.get('keep_image')
        
        if remove_image:
            # Remove current image
            if instance.image:
                instance.image.delete(save=False)
            instance.image = None
        elif keep_image:
            # Keep the original image - don't change anything
            if self.instance.pk:  # If editing existing instance
                original = Event.objects.get(pk=self.instance.pk)
                instance.image = original.image
        
        if commit:
            instance.save()
        
        return instance

class GalleryImageForm(forms.ModelForm):
    class Meta:
        model = GalleryImage
        fields = ['title', 'image', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

class SecurePasswordResetForm(PasswordResetForm):
    email = forms.EmailField(
        label="Email Address",
        max_length=254,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your registered email address',
            'autocomplete': 'email'
        })
    )
    
    def clean_email(self):
        email = self.cleaned_data.get('email').strip().lower()
        
        # Basic email format validation
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            raise ValidationError("Please enter a valid email address.")
        
        # Check if user exists and is active
        try:
            user = User.objects.get(email__iexact=email, is_active=True)
        except User.DoesNotExist:
            # Don't reveal whether the email exists or not
            # For security, we show the same message regardless
            raise ValidationError(
                "If this email is registered, you will receive password reset instructions shortly."
            )
        
        return email
    
    def save(self, domain_override=None,
             subject_template_name='events/registration/password_reset_subject.txt',
             email_template_name='events/registration/password_reset_email.html',
             use_https=False, token_generator=None,
             from_email=None, request=None, html_email_template_name=None,
             extra_email_context=None):
        """
        Override save to only send email if user exists
        """
        email = self.cleaned_data["email"]
        
        # Only send email if user exists and is active
        active_users = User.objects.filter(
            email__iexact=email, 
            is_active=True
        )
        
        for user in active_users:
            # Send email only to valid, active users
            super().save(
                domain_override=domain_override,
                subject_template_name=subject_template_name,
                email_template_name=email_template_name,
                use_https=use_https,
                token_generator=token_generator,
                from_email=from_email,
                request=request,
                html_email_template_name=html_email_template_name,
                extra_email_context=extra_email_context
            )