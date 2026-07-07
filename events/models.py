import os
import uuid
from django.db import models
from django.contrib.auth.models import User
from django.core.files.storage import FileSystemStorage
from django.conf import settings

# Remove the temp_storage and use default storage
def video_upload_path(instance, filename):
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join('video_feedbacks', filename)

class VideoFeedback(models.Model):
    title = models.CharField(max_length=200)
    video_file = models.FileField(upload_to=video_upload_path)
    thumbnail = models.ImageField(upload_to='video_thumbnails/', blank=True, null=True)
    customer_name = models.CharField(max_length=100)
    customer_position = models.CharField(max_length=100)
    upload_date = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    is_active = models.BooleanField(default=True)
    is_processed = models.BooleanField(default=False) 

    def __str__(self):
        return self.title
    
    def delete(self, *args, **kwargs):
        try:
            storage = self.video_file.storage
            
            if self.video_file:
                try:
                    storage.delete(self.video_file.name)
                except Exception as e:
                    print(f"Error deleting video file {self.video_file.name}: {e}")
            
            if self.thumbnail:
                try:
                    storage.delete(self.thumbnail.name)
                except Exception as e:
                    print(f"Error deleting thumbnail {self.thumbnail.name}: {e}")
                    
        except Exception as e:
            print(f"Error in delete method: {e}")
        
        super().delete(*args, **kwargs)

    def has_thumbnail(self):
        return bool(self.thumbnail) and hasattr(self.thumbnail, 'url')
    
    def get_thumbnail_url(self):
        if self.has_thumbnail():
            return self.thumbnail.url
        return '/static/images/video_placeholder.jpg'
    
class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=200, blank=True, help_text='City, venue, or country where the event took place')
    image = models.ImageField(upload_to='events/')
    date = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.title
    
class GalleryImage(models.Model):
    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to='gallery/')
    description = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title