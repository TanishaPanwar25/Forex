# Generated manually to safely introduce the approved Users schema for existing data.

import uuid

from django.db import migrations, models
import django.db.models.deletion
import encrypted_fields.fields


def prepare_existing_users(apps, schema_editor):
    """Use an empty value only where existing records have no value to preserve."""
    User = apps.get_model("users", "User")
    User.objects.filter(address_line_1__isnull=True).update(address_line_1="")
    User.objects.filter(city__isnull=True).update(city="")
    User.objects.filter(user_type="regular").update(user_type="customer")


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0002_user_city_user_referred_by_user_user_type"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="account_status",
            field=models.CharField(
                choices=[
                    ("pending", "Pending"), ("active", "Active"),
                    ("inactive", "Inactive"), ("suspended", "Suspended"),
                    ("blocked", "Blocked"),
                ],
                db_index=True,
                default="pending",
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name="user",
            name="address_line_1",
            field=models.CharField(max_length=255, null=True),
        ),
        migrations.AddField(model_name="user", name="address_line_2", field=models.CharField(blank=True, max_length=255)),
        migrations.AddField(model_name="user", name="alternate_phone_number", field=models.CharField(blank=True, max_length=20)),
        migrations.AddField(model_name="user", name="country", field=models.CharField(default="India", max_length=255)),
        migrations.AddField(model_name="user", name="date_of_birth", field=models.DateField(blank=True, null=True)),
        migrations.AddField(model_name="user", name="gender", field=models.CharField(blank=True, choices=[("male", "Male"), ("female", "Female"), ("other", "Other"), ("prefer_not_to_say", "Prefer not to say")], max_length=20)),
        migrations.AddField(model_name="user", name="middle_name", field=models.CharField(blank=True, max_length=255)),
        migrations.AddField(model_name="user", name="postal_code", field=models.CharField(blank=True, max_length=255)),
        migrations.AddField(model_name="user", name="profile_photo", field=models.ImageField(blank=True, null=True, upload_to="users/profile_photos/")),
        migrations.AddField(model_name="user", name="referral_code", field=models.CharField(blank=True, max_length=255, null=True, unique=True)),
        migrations.AddField(model_name="user", name="state", field=models.CharField(blank=True, max_length=255)),
        migrations.AddField(model_name="user", name="voucher_balance", field=models.DecimalField(decimal_places=2, default=0, max_digits=14)),
        migrations.AddField(model_name="user", name="wallet_balance", field=models.DecimalField(decimal_places=2, default=0, max_digits=14)),
        # The legacy user-type conversion is intentionally irreversible: a
        # reverse mapping cannot distinguish converted legacy users from new
        # customer records without corrupting data.
        migrations.RunPython(prepare_existing_users),
        migrations.AlterField(model_name="user", name="address_line_1", field=models.CharField(max_length=255)),
        migrations.AlterField(model_name="user", name="city", field=models.CharField(db_index=True, max_length=255)),
        migrations.AlterField(
            model_name="user",
            name="user_type",
            field=models.CharField(
                choices=[
                    ("customer", "Customer"), ("agent", "Agent"),
                    ("employee", "Employee"), ("partner", "Partner"),
                ],
                db_index=True,
                default="customer",
                max_length=20,
            ),
        ),
        migrations.CreateModel(
            name="UserBankAccount",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_active", models.BooleanField(default=True)),
                ("account_holder_name", models.CharField(max_length=255)),
                ("bank_name", models.CharField(max_length=255)),
                ("account_number", encrypted_fields.fields.EncryptedCharField(max_length=255)),
                ("ifsc_code", models.CharField(blank=True, max_length=255)),
                ("branch_name", models.CharField(blank=True, max_length=255)),
                ("account_type", models.CharField(choices=[("savings", "Savings"), ("current", "Current"), ("other", "Other")], max_length=20)),
                ("upi_id", models.CharField(blank=True, max_length=255)),
                ("is_primary", models.BooleanField(default=False)),
                ("is_verified", models.BooleanField(default=False)),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="bank_accounts", to="users.user")),
            ],
            options={"ordering": ["-is_primary", "-created_at"]},
        ),
        migrations.CreateModel(
            name="UserKYC",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_active", models.BooleanField(default=True)),
                ("pan_number", encrypted_fields.fields.EncryptedCharField(blank=True, max_length=255, null=True)),
                ("pan_number_hash", models.CharField(blank=True, editable=False, max_length=64, null=True, unique=True)),
                ("document_type", models.CharField(choices=[("pan", "PAN"), ("aadhaar", "Aadhaar"), ("passport", "Passport"), ("driving_licence", "Driving licence"), ("voter_id", "Voter ID"), ("other", "Other")], max_length=20)),
                ("document_number", encrypted_fields.fields.EncryptedCharField(blank=True, max_length=255, null=True)),
                ("document_front", models.FileField(blank=True, null=True, upload_to="users/kyc/documents/")),
                ("document_back", models.FileField(blank=True, null=True, upload_to="users/kyc/documents/")),
                ("address_proof", models.FileField(blank=True, null=True, upload_to="users/kyc/address_proofs/")),
                ("status", models.CharField(choices=[("not_submitted", "Not submitted"), ("pending", "Pending"), ("approved", "Approved"), ("rejected", "Rejected"), ("expired", "Expired")], db_index=True, default="not_submitted", max_length=20)),
                ("submitted_at", models.DateTimeField(blank=True, null=True)),
                ("verified_at", models.DateTimeField(blank=True, null=True)),
                ("rejection_reason", models.TextField(blank=True)),
                ("user", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="kyc", to="users.user")),
                ("verified_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="verified_kycs", to="users.user")),
            ],
            options={"verbose_name": "user KYC", "verbose_name_plural": "user KYCs"},
        ),
    ]
