from django.shortcuts import render, redirect
from django.contrib.auth import login
from .forms import StaffRegisterForm

def staff_register(request):
    form = StaffRegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        user.set_password(form.cleaned_data['password'])
        user.is_staff = True
        user.save()
        login(request, user)
        return redirect('staff_hub')
    return render(request, 'users/register.html', {'form': form})
