from django.urls import path
from . import views

urlpatterns = [
    path('', views.homepage, name='home'),
    path('services/', views.services, name='services'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('contact/success/', views.contact_success, name='contact_success'),
    path('book/', views.book_service, name='book_service'),
    path('book/success/<str:ticket_no>/', views.book_success, name='book_success'),
    path('royal_shield_view/', views.royal_shield_view, name='royal_shield'),

    # Staff area (staff/admin only)
    path('staff/', views.staff_hub, name='staff_hub'),
    path('staff/bookings/', views.booking_dashboard, name='booking_dashboard'),
    path('staff/bookings/<str:ticket_no>/', views.booking_detail, name='booking_detail'),
    path('staff/bookings/<str:ticket_no>/quote/', views.booking_update_quote, name='booking_update_quote'),
    path('staff/bookings/<str:ticket_no>/confirm-price/', views.booking_confirm_price, name='booking_confirm_price'),
    path('staff/bookings/<str:ticket_no>/invoice/', views.booking_generate_invoice, name='booking_generate_invoice'),
    path('staff/invoices/<str:invoice_no>/', views.invoice_detail, name='invoice_detail'),
    path('staff/invoices/<str:invoice_no>/send/', views.invoice_send, name='invoice_send'),
    path('staff/invoices/<str:invoice_no>/mark-paid/', views.invoice_mark_paid, name='invoice_mark_paid'),
]
