from django.urls import path
from .views import staff_register

urlpatterns = [
    path('register/', staff_register, name='staff_register'),
]
