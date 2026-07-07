from django.shortcuts import render, redirect
from django.core.mail import send_mail
from django.conf import settings
from .models import ContactMessage
from django.template.loader import render_to_string
from django.contrib import messages
from events.models import Event, GalleryImage
from .forms import ContactForm


def homepage(request):
    latest_events = Event.objects.order_by('-date')[:6]
    return render(request, 'home/index.html', {
        'events': latest_events
    })
def services(request):
    return render(request, 'home/services.html')

def about(request):
    return render(request, 'home/about.html')

def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        # Save to database
        contact_message = ContactMessage(
            name=name,
            email=email,
            phone=phone, 
            subject=subject,
            message=message
        )
        contact_message.save()
        
        # Send email notification
        email_subject = f"New Form Submission: {subject}"
        
        # Create email content 
        email_content = render_to_string('email/contact_notification.html', {
            'name': name,
            'email': email,
            'phone': phone,
            'subject': subject,
            'message': message,
        })
        
        # Send email
        send_mail(
            email_subject,
            email_content,
            settings.DEFAULT_FROM_EMAIL,
            ['theroyalhosts@gmail.com'],
            fail_silently=False,
            html_message=email_content
        )
        
        messages.success(request, 'Thank you — your message has been received.')
        return redirect('contact')
    
    return render(request, 'home/contact.html')

def contact_success(request):
    return render(request, 'contact_success.html')


def royal_shield_view(request):
    """View for Royal Shield Security page"""
    context = {
        'title': 'Royal Shield Security - The Royal Hosts',
        'meta_description': 'Premium security solutions for hotels, institutions, and organizations. 24/7 protection with elite security personnel and advanced technology.',
    }
    return render(request, 'home/royal_shield.html', context)