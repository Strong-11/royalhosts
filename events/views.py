from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.contrib import messages
from django.db.models import Q
from .models import Event, VideoFeedback, GalleryImage
from .forms import EventForm, VideoFeedbackForm, GalleryImageForm, EventEditForm
from PIL import Image
from io import BytesIO
import subprocess
import tempfile
import os
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

@login_required
def profile_view(request):
    return render(request, 'events/profile.html', {
        'user': request.user
    })

def events_list(request):
    all_events = Event.objects.order_by('-date')
    paginator = Paginator(all_events, 6)
    page_number = request.GET.get('page')
    events = paginator.get_page(page_number)
    return render(request, 'events/events.html', {'events': events})

def event_detail(request, event_id):
    event = get_object_or_404(Event, pk=event_id)
    return render(request, 'events/event_detail.html', {'event': event})

@login_required
def upload_event(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Staff permission required.')
        return redirect('events')

    form = EventForm(request.POST or None, request.FILES or None)

    if request.method == 'POST':
        if form.is_valid():
            try:
                event = form.save(commit=False)
                event.uploaded_by = request.user

                if 'image' in request.FILES:
                    event.image = request.FILES['image']

                event.save()
                messages.success(request, f'Event "{event.title}" uploaded successfully!')
                return redirect('events')
                
            except Exception as e:
                messages.error(request, 'Error saving event. Please try again.')
        else:
            messages.error(request, 'Please fix the form errors below.')

    return render(request, 'events/upload.html', {'form': form})

def staff_check(user):
    return user.is_staff

@user_passes_test(staff_check)
def dashboard(request):
    query = request.GET.get("q")
    date_filter = request.GET.get("date")
    qs = Event.objects.order_by('-date')

    if query:
        qs = qs.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if date_filter:
        qs = qs.filter(date__date=date_filter)

    paginator = Paginator(qs, 10)
    page_number = request.GET.get('page')
    events = paginator.get_page(page_number)

    return render(request, 'events/dashboard.html', {
        'events': events,
        'query': query,
        'date_filter': date_filter,
    })

@user_passes_test(staff_check)
def edit_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    
    if request.method == "POST":
        form = EventEditForm(request.POST, request.FILES, instance=event)
        
        if form.is_valid():
            try:
                updated_event = form.save()
                messages.success(request, f'Event "{updated_event.title}" updated successfully!')
                return redirect('dashboard')
            except Exception as e:
                messages.error(request, 'Error updating event. Please try again.')
        else:
            messages.error(request, 'Please correct the errors below.')
    
    else:
        form = EventEditForm(instance=event)

    return render(request, 'events/edit.html', {'form': form, 'event': event})

@user_passes_test(staff_check)
def delete_event(request, event_id):
    try:
        event = get_object_or_404(Event, id=event_id)
        event_title = event.title
        event.delete()
        messages.success(request, f'Event "{event_title}" has been deleted successfully!')
    except Exception as e:
        messages.error(request, f'Error deleting event: {str(e)}')
    
    return redirect('dashboard')

def is_staff(user):
    return user.is_staff

def home(request):
    video_feedbacks = VideoFeedback.objects.filter(
        is_active=True
    ).order_by('-upload_date')
    
    events = Event.objects.all().order_by('-date')[:4] if Event.objects.exists() else None
    
    context = {
        'events': events,
        'video_feedbacks': video_feedbacks,
    }
    return render(request, 'home.html', context)

@login_required
@user_passes_test(is_staff)
def upload_video_feedback(request):
    if request.method == 'POST':
        form = VideoFeedbackForm(request.POST, request.FILES)
        if form.is_valid():
            video_feedback = form.save(commit=False)
            video_feedback.uploaded_by = request.user
            
            # Save first to get the file path
            video_feedback.save()
            
            try:
                process_video(video_feedback)
                messages.success(request, 'Video feedback uploaded successfully!')
            except Exception as e:
                messages.warning(request, f'Video uploaded but thumbnail generation failed: {str(e)}')
            
            return redirect('home')
    else:
        form = VideoFeedbackForm()
    
    return render(request, 'events/upload_video_feedback.html', {'form': form})


def process_video(video_feedback):
    """
    Process the video - generate thumbnail only
    """
    try:
        # Generate thumbnail from the uploaded video
        thumbnail_path = generate_thumbnail(video_feedback.video_file.path, video_feedback.pk)
        
        if thumbnail_path and os.path.exists(thumbnail_path):
            with open(thumbnail_path, 'rb') as thumb_file:
                video_feedback.thumbnail.save(
                    f'thumbnail_{video_feedback.pk}.jpg', 
                    thumb_file, 
                    save=False
                )
            os.remove(thumbnail_path)
        
        # Mark as processed
        video_feedback.is_processed = True
        video_feedback.save()
        
        return True
        
    except Exception as e:
        print(f"Error processing video {video_feedback.pk}: {str(e)}")
        video_feedback.is_processed = True
        video_feedback.save()
        return False

def generate_thumbnail(video_path, video_id):
    """
    Generate a thumbnail from the video using ffmpeg
    """
    try:
        thumbnail_path = os.path.join(tempfile.gettempdir(), f'thumbnail_{video_id}.jpg')
        
        cmd = [
            'ffmpeg', '-i', video_path, '-ss', '00:00:01', 
            '-vframes', '1', '-q:v', '2', thumbnail_path, '-y'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0 and os.path.exists(thumbnail_path):
            return thumbnail_path
        else:
            return None
            
    except Exception as e:
        print(f"Error generating thumbnail: {str(e)}")
        return None


@login_required
@user_passes_test(is_staff)
def manage_video_feedbacks(request):
    video_feedbacks = VideoFeedback.objects.all()
    return render(request, "events/manage_video_feedbacks.html", {"video_feedbacks": video_feedbacks})


@login_required
@user_passes_test(is_staff)
def toggle_video_feedback(request, pk):
    video_feedback = get_object_or_404(VideoFeedback, pk=pk)
    video_feedback.is_active = not video_feedback.is_active
    video_feedback.save()
    
    action = "activated" if video_feedback.is_active else "deactivated"
    messages.success(request, f'Video feedback {action} successfully!')
    return redirect('manage_video_feedbacks')


@login_required
@user_passes_test(is_staff)
def delete_video_feedback(request, pk):
    video_feedback = get_object_or_404(VideoFeedback, pk=pk)
    
    if request.method == 'POST':
        try:
            # Get file paths before deletion
            video_path = video_feedback.video_file.path if video_feedback.video_file else None
            thumbnail_path = video_feedback.thumbnail.path if video_feedback.thumbnail else None
            
            video_feedback.delete()
            
            if video_path and os.path.exists(video_path):
                try:
                    os.remove(video_path)
                except PermissionError:
                    print(f"Could not delete video file (locked): {video_path}")
            
            if thumbnail_path and os.path.exists(thumbnail_path):
                try:
                    os.remove(thumbnail_path)
                except PermissionError:
                    # File might be locked, schedule for deletion on next restart
                    print(f"Could not delete thumbnail file (locked): {thumbnail_path}")
            
            messages.success(request, 'Video feedback deleted successfully!')
            
        except Exception as e:
            messages.error(request, f'Error deleting video: {str(e)}')
        
        return redirect('manage_video_feedbacks')
    
    return render(request, 'events/confirm_delete.html', {'video_feedback': video_feedback})

def gallery_view(request):
    images = GalleryImage.objects.filter(is_active=True).order_by('-uploaded_at')
    return render(request, 'events/gallery.html', {'images': images})

@login_required
@user_passes_test(lambda u: u.is_staff)
def upload_gallery_image(request):
    if request.method == 'POST':
        form = GalleryImageForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Gallery image uploaded successfully!')
                return redirect('manage_gallery')
            except Exception as e:
                messages.error(request, 'Error uploading image. Please try again.')
        else:
            messages.error(request, 'Please correct the highlighted errors.')
    else:
        form = GalleryImageForm()
    
    return render(request, 'events/upload_image.html', {'form': form})

@login_required
@user_passes_test(lambda u: u.is_staff)
def manage_gallery(request):
    images = GalleryImage.objects.all().order_by('-uploaded_at')
    return render(request, 'events/manage_gallery.html', {'images': images})

@login_required
@user_passes_test(lambda u: u.is_staff)
def delete_gallery_image(request, pk):
    image = get_object_or_404(GalleryImage, pk=pk)
    
    if request.method == 'POST':
        try:
            image_title = image.title
            image.delete()
            messages.success(request, f'Image "{image_title}" deleted successfully!')
        except Exception as e:
            messages.error(request, 'Error deleting image. Please try again.')
        
        return redirect('manage_gallery')
    
    return render(request, 'events/delete_confirm.html', {'image': image})