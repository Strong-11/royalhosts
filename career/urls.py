from django.urls import path
from . import views

urlpatterns = [
    path('', views.career_home, name='career_home'),
    path('job/<int:job_id>/', views.job_detail, name='job_detail'),
    path('register/', views.job_seeker_register, name='job_seeker_register'),
    path('apply/<int:job_id>/', views.apply_job, name='apply_job'),
    path('dashboard/', views.application_dashboard, name='application_dashboard'),
    path('manage-applications/', views.manage_applications, name='manage_applications'),
    path('update-status/<int:application_id>/', views.update_application_status, name='update_application_status'),
]
