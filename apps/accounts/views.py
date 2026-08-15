from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LogoutView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import FormView, TemplateView

from .forms import EmployeeAuthenticationForm


class AuthenticationTemplateView(TemplateView):
    template_name = ""


class SignInView(FormView):
    """Create an authenticated session for a valid employee account."""

    template_name = "authentication/sign-in.html"
    form_class = EmployeeAuthenticationForm
    success_url = reverse_lazy("dashboard:home")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["request"] = self.request
        return kwargs

    def form_valid(self, form):
        login(self.request, form.get_user())
        if not form.cleaned_data["remember_me"]:
            self.request.session.set_expiry(0)
        messages.success(self.request, "You have signed in successfully.")
        return super().form_valid(form)


class SignOutView(LogoutView):
    """End the authenticated session and return the user to sign in."""

    next_page = reverse_lazy("accounts:sign_in")

    def dispatch(self, request, *args, **kwargs):
        messages.success(request, "You have signed out successfully.")
        return super().dispatch(request, *args, **kwargs)
