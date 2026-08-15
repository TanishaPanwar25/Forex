from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from cryptography.hazmat.primitives import hashes, hmac
from django.conf import settings
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from encrypted_fields.fields import EncryptedCharField

from apps.core.models import BaseModel


class UserManager(BaseUserManager):
    """Custom manager for the User model."""

    def create_user(
        self,
        email: str,
        password: str | None = None,
        **extra_fields: dict,
    ) -> "User":
        if not email:
            raise ValueError("The email field must be set.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(
        self,
        email: str,
        password: str,
        **extra_fields: dict,
    ) -> "User":
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if not extra_fields.get("is_staff"):
            raise ValueError("Superuser must have is_staff=True.")
        if not extra_fields.get("is_superuser"):
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin, BaseModel):
    """Custom user model with email-based authentication."""

    class UserType(models.TextChoices):
        CUSTOMER = "customer", "Customer"
        AGENT = "agent", "Agent"
        EMPLOYEE = "employee", "Employee"
        PARTNER = "partner", "Partner"

    class Gender(models.TextChoices):
        MALE = "male", "Male"
        FEMALE = "female", "Female"
        OTHER = "other", "Other"
        PREFER_NOT_TO_SAY = "prefer_not_to_say", "Prefer not to say"

    class AccountStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        ACTIVE = "active", "Active"
        INACTIVE = "inactive", "Inactive"
        SUSPENDED = "suspended", "Suspended"
        BLOCKED = "blocked", "Blocked"

    employee_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20, blank=True)
    middle_name = models.CharField(max_length=255, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=20, choices=Gender.choices, blank=True)
    profile_photo = models.ImageField(upload_to="users/profile_photos/", null=True, blank=True)
    alternate_phone_number = models.CharField(max_length=20, blank=True)
    address_line_1 = models.CharField(max_length=255)
    address_line_2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=255, db_index=True)
    state = models.CharField(max_length=255, blank=True)
    postal_code = models.CharField(max_length=255, blank=True)
    country = models.CharField(max_length=255, default="India")
    account_status = models.CharField(
        max_length=20,
        choices=AccountStatus.choices,
        default=AccountStatus.PENDING,
        db_index=True,
    )
    user_type = models.CharField(
        max_length=20,
        choices=UserType.choices,
        default=UserType.CUSTOMER,
        db_index=True,
    )
    wallet_balance = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    voucher_balance = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    referral_code = models.CharField(max_length=255, unique=True, null=True, blank=True)
    referred_by = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="referred_users",
        db_index=True,
    )
    is_staff = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        db_table = "users"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.email


class UserBankAccount(BaseModel):
    """A bank account associated with a user."""

    class AccountType(models.TextChoices):
        SAVINGS = "savings", "Savings"
        CURRENT = "current", "Current"
        OTHER = "other", "Other"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="bank_accounts")
    account_holder_name = models.CharField(max_length=255)
    bank_name = models.CharField(max_length=255)
    account_number = EncryptedCharField(max_length=255)
    ifsc_code = models.CharField(max_length=255, blank=True)
    branch_name = models.CharField(max_length=255, blank=True)
    account_type = models.CharField(max_length=20, choices=AccountType.choices)
    upi_id = models.CharField(max_length=255, blank=True)
    is_primary = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)

    class Meta:
        ordering = ["-is_primary", "-created_at"]

    def __str__(self) -> str:
        return f"{self.bank_name} ({self.account_holder_name})"


class UserKYC(BaseModel):
    """KYC documents and verification state for a user."""

    class DocumentType(models.TextChoices):
        PAN = "pan", "PAN"
        AADHAAR = "aadhaar", "Aadhaar"
        PASSPORT = "passport", "Passport"
        DRIVING_LICENCE = "driving_licence", "Driving licence"
        VOTER_ID = "voter_id", "Voter ID"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        NOT_SUBMITTED = "not_submitted", "Not submitted"
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        EXPIRED = "expired", "Expired"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="kyc")
    pan_number = EncryptedCharField(max_length=255, null=True, blank=True)
    pan_number_hash = models.CharField(max_length=64, unique=True, null=True, blank=True, editable=False)
    document_type = models.CharField(max_length=20, choices=DocumentType.choices)
    document_number = EncryptedCharField(max_length=255, null=True, blank=True)
    document_front = models.FileField(upload_to="users/kyc/documents/", null=True, blank=True)
    document_back = models.FileField(upload_to="users/kyc/documents/", null=True, blank=True)
    address_proof = models.FileField(upload_to="users/kyc/address_proofs/", null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NOT_SUBMITTED, db_index=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_kycs",
    )
    rejection_reason = models.TextField(blank=True)

    class Meta:
        verbose_name = "user KYC"
        verbose_name_plural = "user KYCs"

    def __str__(self) -> str:
        return f"KYC for {self.user}"

    @staticmethod
    def normalize_pan(pan_number: str) -> str:
        """Normalize PAN consistently before deriving its equality-only digest."""
        return "".join(pan_number.upper().split())

    @classmethod
    def pan_digest(cls, pan_number: str) -> str:
        if not settings.PAN_HASH_KEY:
            raise ValueError("DJANGO_PAN_HASH_KEY must be configured before saving PAN data.")
        digest = hmac.HMAC(settings.PAN_HASH_KEY.encode("utf-8"), hashes.SHA256())
        digest.update(cls.normalize_pan(pan_number).encode("utf-8"))
        return digest.finalize().hex()

    def save(self, *args, **kwargs):
        self.pan_number_hash = self.pan_digest(self.pan_number) if self.pan_number else None
        update_fields = kwargs.get("update_fields")
        if update_fields is not None and "pan_number_hash" not in update_fields:
            kwargs["update_fields"] = set(update_fields) | {"pan_number_hash"}
        super().save(*args, **kwargs)
