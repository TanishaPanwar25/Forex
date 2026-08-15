from django import forms
from django.contrib.auth.forms import ReadOnlyPasswordHashField

from .models import User, UserBankAccount, UserKYC


class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = (
            "employee_id", "email", "first_name", "middle_name", "last_name", "date_of_birth", "gender",
            "profile_photo", "phone_number", "alternate_phone_number", "address_line_1", "address_line_2",
            "city", "state", "postal_code", "country", "account_status", "user_type", "wallet_balance",
            "voucher_balance", "referral_code", "referred_by", "is_verified", "is_active", "groups",
        )
        widgets = {"date_of_birth": forms.DateInput(attrs={"type": "date"})}


class UserCreateForm(UserForm):
    password1 = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)

    class Meta(UserForm.Meta):
        fields = UserForm.Meta.fields + ("password1", "password2")

    def clean_password2(self):
        password2 = self.cleaned_data["password2"]
        if self.cleaned_data.get("password1") != password2:
            raise forms.ValidationError("The passwords do not match.")
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
            self.save_m2m()
        return user


class UserBankAccountForm(forms.ModelForm):
    class Meta:
        model = UserBankAccount
        fields = ("account_holder_name", "bank_name", "account_number", "ifsc_code", "branch_name", "account_type", "upi_id", "is_primary", "is_verified", "is_active")
        widgets = {"account_number": forms.PasswordInput(render_value=False)}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["account_number"].required = False

    def save(self, commit=True):
        instance = super().save(commit=False)
        if not self.cleaned_data.get("account_number") and self.instance.pk:
            instance.account_number = UserBankAccount.objects.get(pk=self.instance.pk).account_number
        if commit:
            instance.save()
        return instance


class UserKYCForm(forms.ModelForm):
    class Meta:
        model = UserKYC
        fields = ("pan_number", "document_type", "document_number", "document_front", "document_back", "address_proof", "status", "submitted_at", "verified_at", "verified_by", "rejection_reason", "is_active")
        widgets = {
            "pan_number": forms.PasswordInput(render_value=False),
            "document_number": forms.PasswordInput(render_value=False),
            "submitted_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "verified_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["pan_number"].required = False
            self.fields["document_number"].required = False

    def clean_pan_number(self):
        pan_number = self.cleaned_data.get("pan_number")
        if not pan_number:
            return pan_number
        pan_number_hash = UserKYC.pan_digest(pan_number)
        duplicates = UserKYC.objects.filter(pan_number_hash=pan_number_hash)
        if self.instance.pk:
            duplicates = duplicates.exclude(pk=self.instance.pk)
        if duplicates.exists():
            raise forms.ValidationError("A KYC record already exists for this PAN.")
        return pan_number

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.instance.pk:
            stored = None
            if self.instance.pk:
                stored = UserKYC.objects.filter(pk=self.instance.pk).first()
            if not self.cleaned_data.get("pan_number"):
                instance.pan_number = stored.pan_number
            if not self.cleaned_data.get("document_number"):
                instance.document_number = stored.document_number
        if commit:
            instance.save()
        return instance
