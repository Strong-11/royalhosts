from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class JobCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name

class Job(models.Model):
    JOB_TYPES = [
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('contract', 'Contract'),
        ('internship', 'Internship'),
        ('remote', 'Remote'),
    ]
    
    title = models.CharField(max_length=200)
    category = models.ForeignKey(JobCategory, on_delete=models.CASCADE)
    job_type = models.CharField(max_length=20, choices=JOB_TYPES)
    location = models.CharField(max_length=100)
    description = models.TextField()
    requirements = models.TextField()
    responsibilities = models.TextField()
    salary_range = models.CharField(max_length=100, blank=True)
    application_deadline = models.DateField()
    is_active = models.BooleanField(default=True)
    closed_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        # Automatically set closed_date when job is deactivated
        if not self.is_active and not self.closed_date:
            self.closed_date = timezone.now()
        # Clear closed_date if job is reactivated
        elif self.is_active and self.closed_date:
            self.closed_date = None
        super().save(*args, **kwargs)
    
    def is_open(self):
        """Check if job is currently open for applications"""
        return self.is_active and self.application_deadline >= timezone.now().date()
    
    def should_display(self):
        """
        Check if job should be displayed on the careers page.
        Jobs are displayed if they are either:
        1. Currently open (active and deadline not passed), OR
        2. Were closed less than 3 days ago
        """
        if self.is_open():
            return True
        
        # If job is closed, check if it was closed within last 3 days
        if self.closed_date:
            three_days_ago = timezone.now() - timezone.timedelta(days=3)
            return self.closed_date >= three_days_ago
        
        return False

class JobApplication(models.Model):
    APPLICATION_STATUS = [
        ('pending', 'Pending Review'),
        ('shortlisted', 'Shortlisted'),
        ('rejected', 'Rejected'),
        ('accepted', 'Accepted'),
        ('interview', 'Called for Interview'),
    ]
    
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    applicant = models.ForeignKey(User, on_delete=models.CASCADE)
    cover_letter = models.FileField(upload_to='cover_letters/')
    resume = models.FileField(upload_to='resumes/')
    additional_documents = models.FileField(upload_to='application_docs/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=APPLICATION_STATUS, default='pending')
    applied_date = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    feedback = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['job', 'applicant']
    
    def __str__(self):
        return f"{self.applicant.username} - {self.job.title}"