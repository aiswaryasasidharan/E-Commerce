from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from datetime import timedelta


class User(AbstractUser):
    email = models.EmailField(unique=True)
    # OTP fields
    otp_code = models.CharField(max_length=6, blank=True, null=True)
    otp_created_at = models.DateTimeField(blank=True, null=True)
    otp_attempts = models.PositiveIntegerField(default=0)

    REQUIRED_FIELDS = ['email']  # username stays, email required

    OTP_EXPIRY_MINUTES = 10
    OTP_RESEND_COOLDOWN_SECONDS = 60
    OTP_MAX_ATTEMPTS = 5

    def otp_is_valid(self, code: str) -> bool:
        if not self.otp_code or not code:
            return False
        if self.otp_attempts >= self.OTP_MAX_ATTEMPTS:
            return False
        if not self.otp_created_at:
            return False
        if timezone.now() > self.otp_created_at + timedelta(minutes=self.OTP_EXPIRY_MINUTES):
            return False
        return self.otp_code == code

    def can_resend_otp(self) -> bool:
        if not self.otp_created_at:
            return True
        return timezone.now() >= self.otp_created_at + timedelta(seconds=self.OTP_RESEND_COOLDOWN_SECONDS)

