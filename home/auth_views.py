from django.contrib.auth.views import LoginView
from django.urls import reverse


class StaffAwareLoginView(LoginView):
    """Staff/admin go to Staff Panel; everyone else goes to Home."""

    template_name = 'login.html'

    def get_success_url(self):
        user = self.request.user
        if user.is_authenticated and user.is_staff:
            return reverse('staff_hub')
        return reverse('home')
