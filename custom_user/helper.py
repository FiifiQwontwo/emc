from django.conf import settings
from django.core.signing import TimestampSigner, BadSignature, SignatureExpired
from django.core.mail import send_mail
from django.core.cache import cache
from django.urls import reverse

signer = TimestampSigner()


class AccountLockHelper:
    def __init__(self, timeout_hours=12):
        self.timeout_seconds = timeout_hours * 3600

    def is_locked(self, email):
        """Check if account is locked"""
        return cache.get(f'blacklist_{email}') is not None

    def record_failed_attempt(self, email, max_attempts=5):
        """Increment failed attempts and lock if max reached"""
        attempts = cache.get(f'login_attempts_{email}', 0) + 1
        cache.set(f'login_attempts_{email}', attempts, timeout=self.timeout_seconds)

        if attempts >= max_attempts:
            cache.set(f'blacklist_{email}', True, timeout=self.timeout_seconds)
            return True, attempts
        return False, attempts

    def clear_attempts(self, email):
        """Reset attempts + unlock"""
        cache.delete(f'login_attempts_{email}')
        cache.delete(f'blacklist_{email}')

    def send_unlock_email(self, user, request):
        """Send unlock email with signed token"""
        token = signer.sign(f"unlock:{user.email}")
        unlock_url = request.build_absolute_uri(
            reverse("unlock_account") + f"?token={token}"
        )

        subject = "Unlock Your Account"
        message = (
            f"Hello {user.get_full_name() or user.email},\n\n"
            f"Your account has been locked due to multiple failed login attempts.\n"
            f"Click the link below to unlock it:\n\n{unlock_url}\n\n"
            f"This link will expire in {self.timeout_seconds // 3600} hours."
        )

        send_mail(
            subject,
            message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
        )

    def verify_and_unlock(self, token):
        """Verify unlock link and clear cache"""
        try:
            email = signer.unsign(token, max_age=self.timeout_seconds)
        except (BadSignature, SignatureExpired):
            return None
        self.clear_attempts(email)
        return email
