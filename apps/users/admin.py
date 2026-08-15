from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm

from .models import User


class CustomUserCreationForm(UserCreationForm):
    """Creation form that exposes the custom user's identity fields."""

    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            "employee_id",
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "is_verified",
        )


class CustomUserChangeForm(UserChangeForm):
    """Change form bound to the project's custom User model."""

    class Meta(UserChangeForm.Meta):
        model = User
        fields = "__all__"


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Production administration for the email-authenticated User model."""

    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    list_display = (
        "employee_id",
        "email",
        "first_name",
        "last_name",
        "is_active",
        "is_staff",
        "is_superuser",
        "is_verified",
    )
    list_filter = ("is_active", "is_staff", "is_superuser", "is_verified")
    search_fields = ("employee_id", "email", "first_name", "last_name", "phone_number")
    ordering = ("email",)
    readonly_fields = ("created_at", "updated_at", "last_login")

    fieldsets = (
        (None, {"fields": ("email", "password")} ),
        (
            "Personal information",
            {
                "fields": (
                    "employee_id",
                    "first_name",
                    "last_name",
                    "phone_number",
                    "is_verified",
                )
            },
        ),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Important dates", {"fields": ("last_login", "created_at", "updated_at")} ),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "employee_id",
                    "email",
                    "first_name",
                    "last_name",
                    "phone_number",
                    "is_verified",
                    "password1",
                    "password2",
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
    )
