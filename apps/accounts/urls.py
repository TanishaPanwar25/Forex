from django.urls import path
from .views import AuthenticationTemplateView, SignInView, SignOutView

app_name = "accounts"
urlpatterns = [
    path("sign-in/", SignInView.as_view(), name="sign_in"),
    path("sign-out/", SignOutView.as_view(), name="sign_out"),
    path("sign-up/", AuthenticationTemplateView.as_view(template_name="authentication/sign-up.html"), name="sign_up"),
    path("forgot-password/", AuthenticationTemplateView.as_view(template_name="authentication/forget-password.html"), name="forgot_password"),
    path("reset-password/", AuthenticationTemplateView.as_view(template_name="authentication/reset-password.html"), name="reset_password"),
    path("otp-verification/", AuthenticationTemplateView.as_view(template_name="authentication/otp-verification.html"), name="otp_verification"),
]
