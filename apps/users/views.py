from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from .forms import UserBankAccountForm, UserCreateForm, UserForm, UserKYCForm
from .mixins import UsersPermissionMixin
from .models import User, UserBankAccount, UserKYC


def sign_in(request):
    return render(request, "authentication/sign-in.html")


def sign_up(request):
    return render(request, "authentication/sign-up.html")


def forget_password(request):
    return render(request, "authentication/forget-password.html")


def reset_password(request):
    return render(request, "authentication/reset-password.html")


def otp_varification(request):
    return render(request, "authentication/otp-verification.html")


class UserListView(UsersPermissionMixin, ListView):
    model = User
    template_name = "users/user_list.html"
    context_object_name = "users"
    paginate_by = 20
    permission_required = "users.view_user"

    def get_queryset(self):
        queryset = User.objects.select_related("kyc").order_by("-created_at")
        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = queryset.filter(Q(employee_id__icontains=query) | Q(email__icontains=query) | Q(first_name__icontains=query) | Q(middle_name__icontains=query) | Q(last_name__icontains=query) | Q(phone_number__icontains=query))
        for field in ("account_status", "user_type", "city"):
            value = self.request.GET.get(field, "").strip()
            if value:
                queryset = queryset.filter(**{field: value})
        verification = self.request.GET.get("verification", "")
        if verification == "verified":
            queryset = queryset.filter(is_verified=True)
        elif verification == "unverified":
            queryset = queryset.filter(is_verified=False)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cities"] = User.objects.exclude(city="").order_by("city").values_list("city", flat=True).distinct()
        context["account_status_choices"] = User.AccountStatus.choices
        context["user_type_choices"] = User.UserType.choices
        return context


class UserDetailView(UsersPermissionMixin, DetailView):
    model = User
    template_name = "users/user_detail.html"
    context_object_name = "user_record"
    permission_required = "users.view_user"

    def get_queryset(self):
        return User.objects.select_related("referred_by", "kyc", "kyc__verified_by").prefetch_related("groups", "bank_accounts")


class UserCreateView(UsersPermissionMixin, CreateView):
    model = User
    form_class = UserCreateForm
    template_name = "users/user_form.html"
    permission_required = "users.add_user"

    def form_valid(self, form):
        messages.success(self.request, "User created successfully.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("users:detail", kwargs={"pk": self.object.pk})


class UserUpdateView(UsersPermissionMixin, UpdateView):
    model = User
    form_class = UserForm
    template_name = "users/user_form.html"
    permission_required = "users.change_user"

    def form_valid(self, form):
        messages.success(self.request, "User updated successfully.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("users:detail", kwargs={"pk": self.object.pk})


class BankAccountCreateView(UsersPermissionMixin, CreateView):
    model = UserBankAccount
    form_class = UserBankAccountForm
    template_name = "users/bank_account_form.html"
    permission_required = "users.add_userbankaccount"

    def dispatch(self, request, *args, **kwargs):
        self.user_record = get_object_or_404(User, pk=kwargs["user_pk"])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.user = self.user_record
        messages.success(self.request, "Bank account saved successfully.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("users:detail", kwargs={"pk": self.user_record.pk})


class BankAccountUpdateView(UsersPermissionMixin, UpdateView):
    model = UserBankAccount
    form_class = UserBankAccountForm
    template_name = "users/bank_account_form.html"
    permission_required = "users.change_userbankaccount"

    def get_success_url(self):
        return reverse("users:detail", kwargs={"pk": self.object.user_id})


class KYCUpdateView(UsersPermissionMixin, UpdateView):
    model = UserKYC
    form_class = UserKYCForm
    template_name = "users/kyc_form.html"
    permission_required = "users.change_userkyc"

    def get_success_url(self):
        return reverse("users:detail", kwargs={"pk": self.object.user_id})


class KYCCreateView(UsersPermissionMixin, CreateView):
    model = UserKYC
    form_class = UserKYCForm
    template_name = "users/kyc_form.html"
    permission_required = "users.add_userkyc"

    def dispatch(self, request, *args, **kwargs):
        self.user_record = get_object_or_404(User, pk=kwargs["user_pk"])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.user = self.user_record
        messages.success(self.request, "KYC information saved successfully.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("users:detail", kwargs={"pk": self.user_record.pk})
