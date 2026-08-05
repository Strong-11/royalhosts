import logging
from decimal import Decimal
from urllib.parse import quote
from urllib.request import urlopen, Request
from urllib.error import URLError

from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail, EmailMultiAlternatives
from django.conf import settings
from django.views.decorators.http import require_POST
from django.template.loader import render_to_string
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone
from django.db.models import Q, Count
from django.core.paginator import Paginator

from events.models import Event
from .models import ContactMessage, Booking, Invoice
from .forms import BookingForm, QuoteForm, InvoiceForm

logger = logging.getLogger(__name__)


def staff_required(user):
    return user.is_staff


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

        contact_message = ContactMessage(
            name=name,
            email=email,
            phone=phone,
            subject=subject,
            message=message
        )
        contact_message.save()

        email_subject = f"New Form Submission: {subject}"
        email_content = render_to_string('email/contact_notification.html', {
            'name': name,
            'email': email,
            'phone': phone,
            'subject': subject,
            'message': message,
        })

        try:
            send_mail(
                email_subject,
                email_content,
                settings.DEFAULT_FROM_EMAIL,
                [getattr(settings, 'BOOKING_NOTIFY_EMAIL', 'samsonsamwel077@gmail.com')],
                fail_silently=False,
                html_message=email_content,
            )
        except Exception:
            logger.exception('Failed to send contact email')
            messages.error(request, 'Message saved, but email notification failed. Please try again later.')
            return redirect('contact')

        messages.success(request, 'Thank you — your message has been received.')
        return redirect('contact')

    return render(request, 'home/contact.html')


def contact_success(request):
    return render(request, 'contact_success.html')


def _booking_message_text(booking):
    event_date = booking.event_date.strftime('%d %b %Y') if booking.event_date else 'TBD'
    lines = [
        f"New Booking — Ticket {booking.ticket_no}",
        f"Name: {booking.full_name}",
        f"Phone: {booking.phone}",
        f"Email: {booking.email}",
        f"Service: {booking.get_service_type_display()}",
        f"Date: {event_date}",
        f"Location: {booking.location or 'N/A'}",
        f"Guests: {booking.guest_count or 'N/A'}",
    ]
    if booking.details:
        lines.append(f"Details: {booking.details}")
    return '\n'.join(lines)


def _is_whatsapp_auto_enabled():
    return bool(getattr(settings, 'WHATSAPP_API_KEY', '') or '')


def _whatsapp_phone_digits():
    phone = getattr(settings, 'WHATSAPP_NUMBER', '255693310234')
    return ''.join(c for c in str(phone) if c.isdigit())


def _booking_whatsapp_manual_url(booking):
    """wa.me link for the client to send booking details to staff manually."""
    text = _booking_message_text(booking)
    return f'https://wa.me/{_whatsapp_phone_digits()}?text={quote(text)}'


def _send_booking_whatsapp(booking):
    api_key = getattr(settings, 'WHATSAPP_API_KEY', '') or ''
    if not api_key:
        return False

    phone = getattr(settings, 'WHATSAPP_NUMBER', '255623113346')
    text = _booking_message_text(booking)
    url = (
        'https://api.callmebot.com/whatsapp.php'
        f'?phone={quote(str(phone))}'
        f'&text={quote(text)}'
        f'&apikey={quote(str(api_key))}'
    )
    try:
        req = Request(url, headers={'User-Agent': 'RoyalHostsBooking/1.0'})
        with urlopen(req, timeout=20) as response:
            return 200 <= response.status < 300
    except (URLError, OSError, TimeoutError, ValueError):
        logger.exception('Failed to send booking WhatsApp for %s', booking.ticket_no)
        return False


def _send_booking_emails(booking):
    staff_email = getattr(settings, 'BOOKING_NOTIFY_EMAIL', 'samsonsamwel077@gmail.com')
    staff_ok = client_ok = False

    staff_html = render_to_string('email/booking_notification.html', {
        'booking': booking,
    })
    try:
        send_mail(
            f"New Booking {booking.ticket_no} — {booking.full_name}",
            _booking_message_text(booking),
            settings.DEFAULT_FROM_EMAIL,
            [staff_email],
            fail_silently=False,
            html_message=staff_html,
        )
        staff_ok = True
    except Exception:
        logger.exception('Failed to send staff booking email for %s', booking.ticket_no)

    client_html = render_to_string('email/booking_confirmation.html', {
        'booking': booking,
    })
    try:
        send_mail(
            f"Booking Received — Ticket {booking.ticket_no}",
            (
                f"Dear {booking.full_name},\n\n"
                f"Thank you for booking with The Royal Hosts.\n"
                f"Your ticket number is {booking.ticket_no}.\n"
                f"Our team will contact you shortly.\n\n"
                f"— The Royal Hosts"
            ),
            settings.DEFAULT_FROM_EMAIL,
            [booking.email],
            fail_silently=False,
            html_message=client_html,
        )
        client_ok = True
    except Exception:
        logger.exception('Failed to send client booking email for %s', booking.ticket_no)

    return staff_ok and client_ok


def _notify_booking(booking):
    email_ok = _send_booking_emails(booking)
    if _is_whatsapp_auto_enabled():
        _send_booking_whatsapp(booking)
    return email_ok


def book_service(request):
    """Public full-page booking form."""
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save()
            _notify_booking(booking)
            return redirect('book_success', ticket_no=booking.ticket_no)
        messages.error(request, 'Please correct the errors below and try again.')
    else:
        form = BookingForm()

    return render(request, 'home/book.html', {'form': form})


def book_success(request, ticket_no):
    booking = get_object_or_404(Booking, ticket_no=ticket_no)
    whatsapp_auto = _is_whatsapp_auto_enabled()
    return render(request, 'home/book_success.html', {
        'booking': booking,
        'whatsapp_auto_enabled': whatsapp_auto,
        'whatsapp_manual_url': _booking_whatsapp_manual_url(booking) if not whatsapp_auto else '',
    })


def royal_shield_view(request):
    context = {
        'title': 'Royal Shield Security - The Royal Hosts',
        'meta_description': (
            'Premium security solutions for hotels, institutions, and organizations. '
            '24/7 protection with elite security personnel and advanced technology.'
        ),
    }
    return render(request, 'home/royal_shield.html', context)


# ── Staff hub & booking dashboard ────────────────────────────────────

@login_required
@user_passes_test(staff_required)
def staff_hub(request):
    """Staff landing page — management tools only; public site stays in the main nav."""
    counts = Booking.objects.aggregate(
        total=Count('id'),
        pending=Count('id', filter=Q(status=Booking.Status.PENDING)),
        quoted=Count('id', filter=Q(status=Booking.Status.QUOTED)),
        confirmed=Count('id', filter=Q(status=Booking.Status.CONFIRMED)),
        invoiced=Count('id', filter=Q(status=Booking.Status.INVOICED)),
    )
    recent_bookings = Booking.objects.all()[:5]
    return render(request, 'home/staff/staff_hub.html', {
        'counts': counts,
        'recent_bookings': recent_bookings,
    })


@login_required
@user_passes_test(staff_required)
def booking_dashboard(request):
    bookings = Booking.objects.all()
    status_filter = request.GET.get('status', '')

    counts = Booking.objects.aggregate(
        total=Count('id'),
        pending=Count('id', filter=Q(status=Booking.Status.PENDING)),
        quoted=Count('id', filter=Q(status=Booking.Status.QUOTED)),
        confirmed=Count('id', filter=Q(status=Booking.Status.CONFIRMED)),
        invoiced=Count('id', filter=Q(status=Booking.Status.INVOICED)),
        paid=Count('id', filter=Q(status=Booking.Status.PAID)),
    )

    return render(request, 'home/staff/booking_dashboard.html', {
        'bookings': bookings,
        'counts': counts,
        'status_filter': status_filter,
        'status_choices': Booking.Status.choices,
    })


@login_required
@user_passes_test(staff_required)
def booking_detail(request, ticket_no):
    booking = get_object_or_404(Booking, ticket_no=ticket_no)
    invoices = booking.invoices.all()

    quote_form = QuoteForm(instance=booking)
    invoice_form = InvoiceForm(initial={
        'description': (
            f"{booking.get_service_type_display()} — Ticket {booking.ticket_no}"
        ),
        'amount': booking.quoted_amount or Decimal('0.00'),
        'notes': getattr(
            settings,
            'INVOICE_PAYMENT_NOTES',
            'Please pay via bank transfer or M-Pesa. Reference your invoice number.',
        ),
    })

    return render(request, 'home/staff/booking_detail.html', {
        'booking': booking,
        'invoices': invoices,
        'quote_form': quote_form,
        'invoice_form': invoice_form,
    })


@login_required
@user_passes_test(staff_required)
@require_POST
def booking_update_quote(request, ticket_no):
    booking = get_object_or_404(Booking, ticket_no=ticket_no)
    form = QuoteForm(request.POST, instance=booking)
    if form.is_valid():
        updated = form.save(commit=False)
        if updated.quoted_amount and updated.status == Booking.Status.PENDING:
            updated.status = Booking.Status.QUOTED
        updated.save()
        messages.success(request, f'Quote updated for {booking.ticket_no}.')
    else:
        messages.error(request, 'Could not update quote. Check the form values.')
    return redirect('booking_detail', ticket_no=ticket_no)


@login_required
@user_passes_test(staff_required)
@require_POST
def booking_confirm_price(request, ticket_no):
    booking = get_object_or_404(Booking, ticket_no=ticket_no)
    if not booking.quoted_amount:
        messages.error(request, 'Set a quoted amount before confirming the price.')
        return redirect('booking_detail', ticket_no=ticket_no)

    booking.price_confirmed = True
    booking.price_confirmed_at = timezone.now()
    if booking.status in (Booking.Status.PENDING, Booking.Status.QUOTED):
        booking.status = Booking.Status.CONFIRMED
    booking.save(update_fields=['price_confirmed', 'price_confirmed_at', 'status', 'updated_at'])
    messages.success(request, f'Price confirmed for {booking.ticket_no}. You can generate an invoice.')
    return redirect('booking_detail', ticket_no=ticket_no)


@login_required
@user_passes_test(staff_required)
@require_POST
def booking_generate_invoice(request, ticket_no):
    booking = get_object_or_404(Booking, ticket_no=ticket_no)
    form = InvoiceForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Please fill in the invoice details correctly.')
        return redirect('booking_detail', ticket_no=ticket_no)

    if not booking.price_confirmed and not booking.quoted_amount:
        messages.error(request, 'Add and confirm a quote before generating an invoice.')
        return redirect('booking_detail', ticket_no=ticket_no)

    invoice = form.save(commit=False)
    invoice.booking = booking
    invoice.created_by = request.user
    invoice.status = Invoice.Status.DRAFT
    invoice.save()

    booking.status = Booking.Status.INVOICED
    booking.quoted_amount = invoice.amount
    booking.save(update_fields=['status', 'quoted_amount', 'updated_at'])

    messages.success(request, f'Invoice {invoice.invoice_no} created. Review and send it to the customer.')
    return redirect('invoice_detail', invoice_no=invoice.invoice_no)


@login_required
@user_passes_test(staff_required)
def invoice_detail(request, invoice_no):
    invoice = get_object_or_404(Invoice.objects.select_related('booking', 'created_by'), invoice_no=invoice_no)
    return render(request, 'home/staff/invoice_detail.html', {
        'invoice': invoice,
        'booking': invoice.booking,
    })


@login_required
@user_passes_test(staff_required)
@require_POST
def invoice_send(request, invoice_no):
    invoice = get_object_or_404(Invoice.objects.select_related('booking'), invoice_no=invoice_no)
    booking = invoice.booking

    html = render_to_string('email/invoice_email.html', {
        'invoice': invoice,
        'booking': booking,
    })
    text = (
        f"Dear {booking.full_name},\n\n"
        f"Please find your invoice {invoice.invoice_no} for ticket {booking.ticket_no}.\n"
        f"Amount due: TZS {invoice.total:,.2f}\n\n"
        f"— The Royal Hosts"
    )

    try:
        email = EmailMultiAlternatives(
            subject=f"Invoice {invoice.invoice_no} — The Royal Hosts",
            body=text,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[booking.email],
        )
        email.attach_alternative(html, 'text/html')
        email.send(fail_silently=False)

        invoice.status = Invoice.Status.SENT
        invoice.sent_at = timezone.now()
        invoice.save(update_fields=['status', 'sent_at', 'updated_at'])

        if booking.status != Booking.Status.PAID:
            booking.status = Booking.Status.INVOICED
            booking.save(update_fields=['status', 'updated_at'])

        messages.success(request, f'Invoice {invoice.invoice_no} sent to {booking.email}.')
    except Exception:
        logger.exception('Failed to send invoice %s', invoice.invoice_no)
        messages.error(request, 'Could not send the invoice email. Check SMTP settings and try again.')

    return redirect('invoice_detail', invoice_no=invoice.invoice_no)


@login_required
@user_passes_test(staff_required)
@require_POST
def invoice_mark_paid(request, invoice_no):
    invoice = get_object_or_404(Invoice.objects.select_related('booking'), invoice_no=invoice_no)
    invoice.status = Invoice.Status.PAID
    invoice.save(update_fields=['status', 'updated_at'])

    booking = invoice.booking
    booking.status = Booking.Status.PAID
    booking.save(update_fields=['status', 'updated_at'])

    messages.success(request, f'Invoice {invoice.invoice_no} and booking {booking.ticket_no} marked as paid.')
    return redirect('invoice_detail', invoice_no=invoice.invoice_no)
