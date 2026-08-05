from django import forms
from .models import ContactMessage, Booking, Invoice


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'phone', 'subject', 'message']


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = [
            'full_name',
            'email',
            'phone',
            'service_type',
            'event_date',
            'location',
            'guest_count',
            'details',
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your full name',
                'required': True,
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'your@email.com',
                'required': True,
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. +255 6XX XXX XXX',
                'required': True,
            }),
            'service_type': forms.Select(attrs={
                'class': 'form-select',
                'required': True,
            }),
            'event_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Venue or city',
            }),
            'guest_count': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Approx. number of guests',
                'min': 1,
            }),
            'details': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Tell us briefly about your event or service needs',
            }),
        }
        labels = {
            'full_name': 'Full Name',
            'phone': 'Phone / WhatsApp',
            'service_type': 'Service',
            'event_date': 'Preferred Date',
            'location': 'Location / Venue',
            'guest_count': 'Number of Guests',
            'details': 'Additional Details',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['service_type'].empty_label = 'Select a service'


class QuoteForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['quoted_amount', 'quote_notes', 'status']
        widgets = {
            'quoted_amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00',
            }),
            'quote_notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Notes for the client about this quote',
            }),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'quoted_amount': 'Quoted Amount (TZS)',
            'quote_notes': 'Quote Notes',
            'status': 'Status',
        }


class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ['description', 'amount', 'tax_amount', 'due_date', 'notes']
        widgets = {
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Service description for the invoice',
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
            }),
            'tax_amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
            }),
            'due_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Bank / M-Pesa payment details, terms, etc.',
            }),
        }
        labels = {
            'description': 'Description',
            'amount': 'Amount (TZS)',
            'tax_amount': 'Tax / VAT (TZS)',
            'due_date': 'Due Date',
            'notes': 'Payment Notes',
        }
