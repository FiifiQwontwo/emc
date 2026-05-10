from urllib.parse import urljoin
from django.utils import timezone
from datetime import timedelta
from django.core.exceptions import ValidationError
from django.db import models
from Am import settings
from Am.slug import my_slugify
from city.models import City
from custom_user.models import CustomUser
from subscriptions.models import Subscription


# Create your models here.
class Dealer(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    business_name = models.CharField(max_length=255, help_text='Dealers  Name')
    logo = models.ImageField(upload_to="dealers/logos/%Y/%m/%d/", blank=True, null=True)
    city = models.ForeignKey(City, on_delete=models.CASCADE, null=True, related_name='dealers')
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE, blank=True, null=True)
    subscription_start = models.DateTimeField(blank=True, null=True)
    subscription_end = models.DateTimeField(blank=True, null=True)
    is_subscription_active = models.BooleanField(default=False)
    ratings = models.IntegerField(choices=[(i, i) for i in range(1, 6)], default=1)
    description = models.TextField(blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    slug = models.SlugField(max_length=255, unique=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['business_name'])
        ]

    def __str__(self):
        return self.business_name

    @property
    def picture_url(self):
        if self.logo:
            return urljoin(settings.MEDIA_URL, self.logo.url)
        return None

    def clean(self):
        if self.logo:
            max_size = 1 * 1024 * 1024 * 1024
            if self.logo.size > max_size:
                raise ValidationError("Image file too large ( > 1GB )")

    def save(self, *args, **kwargs):
        if self.subscription and self.subscription_start and not self.subscription_end:
            self.subscription_end = self.subscription_start + timedelta(days=self.subscription.duration_days)

        if self.subscription_end and timezone.now() > self.subscription_end:
            self.is_subscription_active = False
        elif self.subscription:
            self.is_subscription_active = True
        self.slug = my_slugify(self.business_name)
        super().save(*args, **kwargs)

    @property
    def remaining_subscription_days(self):
        if self.subscription_end:
            remaining = self.subscription_end - timezone.now()
            return max(remaining.days, 0)
        return 0
