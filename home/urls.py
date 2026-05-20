from django.urls import path
from . import views

urlpatterns = [
    path('', views.homepage, name='home'),
    path('services/', views.services, name='services'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('contact/success/', views.contact_success, name='contact_success'),
    path('royal_shield_view/', views.royal_shield_view, name='royal_shield'),
]