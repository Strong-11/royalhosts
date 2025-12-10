from django.utils import timezone
from datetime import timedelta
from career.models import Job 

def new_jobs_context(request):
    # Check if user has recently closed the notification
    job_notification_closed = request.COOKIES.get('job_notification_closed')
    job_notification_remind_later = request.COOKIES.get('job_notification_remind_later')
    
    # Only show notification if user hasn't closed it or asked to be reminded later
    show_notification = not (job_notification_closed or job_notification_remind_later)
    
    if show_notification:
        # Get active jobs posted in the last 7 days
        one_week_ago = timezone.now() - timedelta(days=7)
        new_jobs = Job.objects.filter(
            created_at__gte=one_week_ago,
            is_active=True
        ).exists()
    else:
        new_jobs = None
    
    return {
        'new_jobs': new_jobs,
    }