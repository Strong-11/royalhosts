from django.shortcuts import render, get_object_or_404, redirect
from django.http import Http404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Job, JobApplication, JobCategory
from .forms import JobSeekerRegistrationForm, JobApplicationForm, JobSearchForm
import logging
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.urls import reverse
from django.conf import settings
from django.utils import timezone
from datetime import timedelta

logger = logging.getLogger(__name__)

def career_home(request):
    # Get jobs that should be displayed (open OR closed within last 3 days)
    jobs = Job.objects.filter(
        Q(is_active=True, application_deadline__gte=timezone.now().date()) |
        Q(is_active=False, closed_date__gte=timezone.now() - timedelta(days=3))
    ).order_by('-created_at')
    
    categories = JobCategory.objects.all()
    
    # Search functionality
    form = JobSearchForm(request.GET or None)
    if form.is_valid():
        query = form.cleaned_data.get('query')
        category = form.cleaned_data.get('category')
        job_type = form.cleaned_data.get('job_type')
        location = form.cleaned_data.get('location')
        
        if query:
            jobs = jobs.filter(
                Q(title__icontains=query) | 
                Q(description__icontains=query) |
                Q(requirements__icontains=query)
            )
        if category:
            jobs = jobs.filter(category=category)
        if job_type:
            jobs = jobs.filter(job_type=job_type)
        if location:
            jobs = jobs.filter(location__icontains=location)
    
    # Pagination
    paginator = Paginator(jobs, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Count only truly open jobs for the badge (not recently closed ones)
    open_jobs_count = Job.objects.filter(
        is_active=True, 
        application_deadline__gte=timezone.now().date()
    ).count()
    
    context = {
        'jobs': page_obj,
        'categories': categories,
        'form': form,
        'total_jobs': open_jobs_count,
    }
    return render(request, 'career/career_home.html', context)

def job_detail(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if not job.should_display():
        raise Http404
    has_applied = False
    
    if request.user.is_authenticated:
        has_applied = JobApplication.objects.filter(job=job, applicant=request.user).exists()
    
    context = {
        'job': job,
        'has_applied': has_applied,
    }
    return render(request, 'career/job_detail.html', context)

def job_seeker_register(request):
    if request.method == 'POST':
        form = JobSeekerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully! You can now apply for jobs.')
            return redirect('career_home')
    else:
        form = JobSeekerRegistrationForm()
    
    return render(request, 'career/job_seeker_register.html', {'form': form})

@login_required
def apply_job(request, job_id):
    job = get_object_or_404(Job, id=job_id, is_active=True)
    
    # Check if user has already applied
    if JobApplication.objects.filter(job=job, applicant=request.user).exists():
        messages.warning(request, 'You have already applied for this job.')
        return redirect('job_detail', job_id=job_id)
    
    # Check if job is still open
    if not job.is_open():
        messages.error(request, 'This job is no longer accepting applications.')
        return redirect('job_detail', job_id=job_id)
    
    if request.method == 'POST':
        form = JobApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.applicant = request.user
            application.save()
            messages.success(request, 'Your application has been submitted successfully!')
            return redirect('application_dashboard')
    else:
        form = JobApplicationForm()
    
    context = {
        'form': form,
        'job': job,
    }
    return render(request, 'career/apply_job.html', context)

@login_required
def application_dashboard(request):
    applications = JobApplication.objects.filter(applicant=request.user).order_by('-applied_date')
    
    # Get status filter from URL
    status_filter = request.GET.get('status')
    if status_filter:
        applications = applications.filter(status=status_filter)
    
    # Calculate status counts
    total_count = JobApplication.objects.filter(applicant=request.user).count()
    pending_count = JobApplication.objects.filter(applicant=request.user, status='pending').count()
    shortlisted_count = JobApplication.objects.filter(applicant=request.user, status='shortlisted').count()
    interview_count = JobApplication.objects.filter(applicant=request.user, status='interview').count()
    accepted_count = JobApplication.objects.filter(applicant=request.user, status='accepted').count()
    rejected_count = JobApplication.objects.filter(applicant=request.user, status='rejected').count()
    
    context = {
        'applications': applications,
        'status_filter': status_filter,
        'total_count': total_count,
        'pending_count': pending_count,
        'shortlisted_count': shortlisted_count,
        'interview_count': interview_count,
        'accepted_count': accepted_count,
        'rejected_count': rejected_count,
    }
    
    return render(request, 'career/application_dashboard.html', context)

def staff_required(user):
    return user.is_staff

@login_required
@user_passes_test(staff_required)
def manage_applications(request):
    applications = JobApplication.objects.all().order_by('-applied_date')
    
    # Get counts for each status
    total_applications = JobApplication.objects.count()
    pending_count = JobApplication.objects.filter(status='pending').count()
    shortlisted_count = JobApplication.objects.filter(status='shortlisted').count()
    accepted_count = JobApplication.objects.filter(status='accepted').count()
    rejected_count = JobApplication.objects.filter(status='rejected').count()
    interview_count = JobApplication.objects.filter(status='interview').count()
    
    # Filter by status
    status_filter = request.GET.get('status')
    if status_filter:
        applications = applications.filter(status=status_filter)
    
    context = {
        'applications': applications,
        'total_applications': total_applications,
        'pending_count': pending_count,
        'shortlisted_count': shortlisted_count,
        'accepted_count': accepted_count,
        'rejected_count': rejected_count,
        'interview_count': interview_count,
        'status_choices': JobApplication.APPLICATION_STATUS,
        'status_filter': status_filter,
    }
    return render(request, 'career/manage_applications.html', context)

@login_required
@user_passes_test(staff_required)
def update_application_status(request, application_id):
    if request.method == 'POST':
        try:
            application = get_object_or_404(JobApplication, id=application_id)
            old_status = application.status
            new_status = request.POST.get('status')
            feedback = request.POST.get('feedback', '')
            notes = request.POST.get('notes', '')
            
            # Update application
            application.status = new_status
            application.feedback = feedback
            application.notes = notes
            application.save()
            
            # Send email notification if status changed
            if old_status != new_status:
                email_sent = send_application_status_email(application, feedback, request)
                
                if email_sent:
                    messages.success(request, f'Application status updated and notification sent to {application.applicant.email}')
                else:
                    messages.warning(request, f'Application status updated but failed to send email notification')
            else:
                messages.success(request, f'Application details updated successfully')
                
        except Exception as e:
            logger.error(f"Error updating application status: {e}")
            messages.error(request, 'Error updating application status')
        
        return redirect('manage_applications')
    
    messages.error(request, 'Invalid request')
    return redirect('manage_applications')

def send_application_status_email(application, feedback, request):
    """Send email notification to applicant about status update"""
    try:
        subject = f'Application Status Update - {application.job.title} - The Royal Hosts'
        
        context = {
            'applicant_name': application.applicant.get_full_name() or application.applicant.username,
            'job_title': application.job.title,
            'company_name': 'The Royal Hosts',
            'new_status': application.get_status_display(),
            'feedback': feedback,
            'applied_date': application.applied_date,
            'career_portal_url': f"{request.scheme}://{request.get_host()}{reverse('career_home')}",
        }
        
        # Render HTML email template
        html_message = render_to_string('career/application_status_email.html', context)
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[application.applicant.email],
            html_message=html_message,
            fail_silently=False,
        )
        
        logger.info(f"Status update email sent to {application.applicant.email} for application {application.id}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send status update email to {application.applicant.email}: {e}")
        return False