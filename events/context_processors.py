from .models import GalleryImage, VideoFeedback, Event

def common_context(request):
    return {
        'gallery_images': GalleryImage.objects.filter(is_active=True).order_by('-uploaded_at')[:12],
        'video_feedbacks': VideoFeedback.objects.filter(is_active=True),
        'events': Event.objects.order_by('-date')[:5]
    }