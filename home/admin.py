from django.contrib import admin
from .models import ContactMessage, Booking, Invoice


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_at')
    search_fields = ('name', 'email', 'subject')
    list_filter = ('created_at',)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'ticket_no',
        'full_name',
        'service_type',
        'event_date',
        'status',
        'quoted_amount',
        'price_confirmed',
        'created_at',
    )
    list_filter = ('status', 'service_type', 'price_confirmed', 'created_at')
    search_fields = ('ticket_no', 'full_name', 'email', 'phone')
    readonly_fields = ('ticket_no', 'created_at', 'updated_at', 'price_confirmed_at')
    ordering = ('-created_at',)


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = (
        'invoice_no',
        'booking',
        'amount',
        'tax_amount',
        'status',
        'sent_at',
        'created_at',
    )
    list_filter = ('status', 'created_at')
    search_fields = ('invoice_no', 'booking__ticket_no', 'booking__full_name')
    readonly_fields = ('invoice_no', 'created_at', 'updated_at', 'sent_at')
    ordering = ('-created_at',)
