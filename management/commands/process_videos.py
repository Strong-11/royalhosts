from django.core.management.base import BaseCommand
from events.models import VideoFeedback
from events.views import process_video

class Command(BaseCommand):
    help = 'Process pending videos that need thumbnails'
    
    def handle(self, *args, **options):
        pending_videos = VideoFeedback.objects.filter(is_processed=False)
        
        for video in pending_videos:
            self.stdout.write(f'Processing video: {video.title}')
            try:
                if process_video(video):
                    self.stdout.write(f'✓ Successfully processed: {video.title}')
                else:
                    self.stdout.write(f'✗ Failed to process: {video.title}')
            except Exception as e:
                self.stdout.write(f'✗ Error processing {video.title}: {str(e)}')