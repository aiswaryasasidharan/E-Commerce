import random
from django.core.mail import send_mail
from django.utils import timezone

def generate_otp() -> str:
    return f"{random.randint(100000, 999999)}"

def set_and_send_otp(user, purpose="Password Reset"):
    from django.conf import settings
    code = generate_otp()
    user.otp_code = code
    user.otp_created_at = timezone.now()
    user.otp_attempts = 0
    user.save(update_fields=["otp_code", "otp_created_at", "otp_attempts"])
    subject = f"{purpose} OTP"
    message = f"Your OTP is {code}. It expires in 10 minutes."
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])
