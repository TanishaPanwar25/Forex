from django import forms
from django.contrib.auth import authenticate, get_user_model
from django.core.exceptions import ValidationError
from django.db.models import Q


class EmployeeAuthenticationForm(forms.Form):
    """Authenticate a user by their assigned employee ID or email address."""

    identifier = forms.CharField(
        label="Employee ID or email",
        max_length=254,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "autocomplete": "username",
                "autofocus": True,
            }
        ),
    )
    password = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control fakePassword",
                "autocomplete": "current-password",
            }
        ),
    )
    remember_me = forms.BooleanField(required=False)

    error_messages = {
        "invalid_login": "Enter a valid employee ID or email and password.",
        "inactive": "This account is inactive.",
    }

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user_cache = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        identifier = cleaned_data.get("identifier")
        password = cleaned_data.get("password")

        if not identifier or not password:
            return cleaned_data

        user_model = get_user_model()
        user = user_model.objects.filter(
            Q(email__iexact=identifier) | Q(employee_id__iexact=identifier)
        ).first()
        if user is None:
            raise ValidationError(self.error_messages["invalid_login"])

        self.user_cache = authenticate(
            self.request,
            username=user.email,
            password=password,
        )
        if self.user_cache is None:
            raise ValidationError(self.error_messages["invalid_login"])
        if not self.user_cache.is_active:
            raise ValidationError(self.error_messages["inactive"])

        return cleaned_data

    def get_user(self):
        return self.user_cache
