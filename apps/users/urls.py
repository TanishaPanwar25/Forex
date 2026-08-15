from django.urls import path
from . import views

app_name = "users"
urlpatterns = [
    path("", views.UserListView.as_view(), name="list"),
    path("create/", views.UserCreateView.as_view(), name="create"),
    path("<uuid:pk>/", views.UserDetailView.as_view(), name="detail"),
    path("<uuid:pk>/edit/", views.UserUpdateView.as_view(), name="edit"),
    path("<uuid:user_pk>/bank-accounts/create/", views.BankAccountCreateView.as_view(), name="bank_account_create"),
    path("bank-accounts/<uuid:pk>/edit/", views.BankAccountUpdateView.as_view(), name="bank_account_edit"),
    path("<uuid:user_pk>/kyc/create/", views.KYCCreateView.as_view(), name="kyc_create"),
    path("kyc/<uuid:pk>/edit/", views.KYCUpdateView.as_view(), name="kyc_edit"),
    path("sign-in/", views.sign_in, name="sign_in"),
    path("sign-up/", views.sign_up, name="sign_up"),
    path("forget-password/", views.forget_password, name="forget_password"),
    path("reset-password/", views.reset_password, name="reset_password"),
    path("otp-varification/", views.otp_varification, name="otp_varification"),
]
