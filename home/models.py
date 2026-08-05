from django.conf import settings
from django.db import models
from django.utils import timezone


class ContactMessage(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=50, blank=True)
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.subject or 'No subject'}"


class Booking(models.Model):
    class ServiceType(models.TextChoices):
        EVENT_PLANNING = 'event_planning', 'Event Planning & Coordination'
        CORPORATE = 'corporate', 'Corporate Services'
        SPECIAL_OCCASIONS = 'special_occasions', 'Special Occasions & Public Events'
        SOCIAL_PERSONAL = 'social_personal', 'Social & Personal Event Planning'
        LAUNCH = 'launch', 'Launch Events'
        OTHER_EVENTS = 'other_events', 'Other Event Types'
        ROYAL_SHIELD = 'royal_shield', 'Royal Shield Security'
        OTHER = 'other', 'Other'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        QUOTED = 'quoted', 'Quoted'
        CONFIRMED = 'confirmed', 'Confirmed'
        INVOICED = 'invoiced', 'Invoiced'
        PAID = 'paid', 'Paid'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    ticket_no = models.CharField(max_length=20, unique=True, editable=False)
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=50, help_text='Phone or WhatsApp number')
    service_type = models.CharField(max_length=50, choices=ServiceType.choices)
    event_date = models.DateField(null=True, blank=True)
    location = models.CharField(max_length=255, blank=True)
    guest_count = models.PositiveIntegerField(null=True, blank=True)
    details = models.TextField(blank=True, help_text='Brief details about the event or service')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    quoted_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    quote_notes = models.TextField(blank=True)
    price_confirmed = models.BooleanField(default=False)
    price_confirmed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.ticket_no} — {self.full_name}"

    def save(self, *args, **kwargs):
        if not self.ticket_no:
            self.ticket_no = self._generate_ticket_no()
        super().save(*args, **kwargs)

    @classmethod
    def _generate_ticket_no(cls):
        year = timezone.now().year
        prefix = f'RH-{year}-'
        last = (
            cls.objects.filter(ticket_no__startswith=prefix)
            .order_by('-ticket_no')
            .first()
        )
        if last:
            try:
                seq = int(last.ticket_no.split('-')[-1]) + 1
            except (ValueError, IndexError):
                seq = 1
        else:
            seq = 1
        return f'{prefix}{seq:04d}'

    @property
    def latest_invoice(self):
        return self.invoices.order_by('-created_at').first()


class Invoice(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        SENT = 'sent', 'Sent'
        PAID = 'paid', 'Paid'
        CANCELLED = 'cancelled', 'Cancelled'

    invoice_no = models.CharField(max_length=20, unique=True, editable=False)
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='invoices')
    description = models.TextField(help_text='Service / line item description')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    due_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True, help_text='Payment instructions, bank details, etc.')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_invoices',
    )
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.invoice_no} — {self.booking.ticket_no}"

    @property
    def total(self):
        return (self.amount or 0) + (self.tax_amount or 0)

    def save(self, *args, **kwargs):
        if not self.invoice_no:
            self.invoice_no = self._generate_invoice_no()
        super().save(*args, **kwargs)

    @classmethod
    def _generate_invoice_no(cls):
        year = timezone.now().year
        prefix = f'INV-{year}-'
        last = (
            cls.objects.filter(invoice_no__startswith=prefix)
            .order_by('-invoice_no')
            .first()
        )
        if last:
            try:
                seq = int(last.invoice_no.split('-')[-1]) + 1
            except (ValueError, IndexError):
                seq = 1
        else:
            seq = 1
        return f'{prefix}{seq:04d}'
