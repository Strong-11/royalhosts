from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.events_list, name='events'),
    path('detail/<int:event_id>/', views.event_detail, name='event_detail'),
    path('upload/', views.upload_event, name='upload_event'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('edit/<int:event_id>/', views.edit_event, name='edit_event'),
    path('delete/<int:event_id>/', views.delete_event, name='delete_event'),
    path('upload_video_feedback/', views.upload_video_feedback, name='upload_video_feedback'),
    path('manage_video_feedbacks/', views.manage_video_feedbacks, name='manage_video_feedbacks'),
    path('toggle_video_feedback/<int:pk>/', views.toggle_video_feedback, name='toggle_video_feedback'),
    path('delete_video_feedback/<int:pk>/', views.delete_video_feedback, name='delete_video_feedback'),
    path('gallery/', views.gallery_view, name='gallery'),
    path('upload-gallery-image/', views.upload_gallery_image, name='upload_gallery_image'),
    path('manage-gallery/', views.manage_gallery, name='manage_gallery'),
    path('delete-gallery-image/<int:pk>/', views.delete_gallery_image, name='delete_gallery_image'),
    path('profile/', views.profile_view, name='profile'),
    
    # Password change (for logged-in users)
    path('password-change/', auth_views.PasswordChangeView.as_view(
        template_name='events/password_change.html',
        success_url='/events/profile/'
    ), name='password_change'),
    
    # Password reset (for forgotten passwords)
    path('forgot-password/', auth_views.PasswordResetView.as_view(
        template_name='events/registration/forgot_password.html',
        email_template_name='events/registration/password_reset_email.html',
        subject_template_name='events/registration/password_reset_subject.txt',
        success_url='/events/forgot-password/done/'
    ), name='forgot_password'),
    
    path('forgot-password/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='events/registration/forgot_password_done.html'
    ), name='forgot_password_done'),
    
    path('reset-password/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='events/registration/reset_password_confirm.html',
        success_url='/events/reset-password/complete/'
    ), name='reset_password_confirm'),
    
    path('reset-password/complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='events/registration/reset_password_complete.html'
    ), name='reset_password_complete'),
    
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)