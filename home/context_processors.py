def staff_area_context(request):
    """True when a staff user is in the staff dashboard or management area."""
    url_name = getattr(getattr(request, 'resolver_match', None), 'url_name', None)
    staff_management_urls = {
        'staff_hub', 'booking_dashboard', 'booking_detail', 'invoice_detail',
        'booking_update_quote', 'booking_confirm_price', 'booking_generate_invoice',
        'invoice_send', 'invoice_mark_paid',
        'dashboard', 'upload_event', 'edit_event', 'delete_event',
        'manage_gallery', 'upload_gallery_image', 'delete_gallery_image',
        'manage_video_feedbacks', 'upload_video_feedback', 'delete_video_feedback',
        'toggle_video_feedback', 'manage_applications', 'update_application_status',
        'profile', 'password_change',
    }
    is_staff_area = (
        request.user.is_authenticated
        and getattr(request.user, 'is_staff', False)
        and (
            request.path.startswith('/staff/')
            or url_name in staff_management_urls
        )
    )
    return {'is_staff_area': is_staff_area}
