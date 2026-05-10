from datetime import timezone
from urllib.parse import urljoin
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from django.db import models
from Am import settings
from custom_user.models import CustomUser
from subscriptions.models import Subscription


# Create your models here.


class ServiceProvider(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.DO_NOTHING)
    name = models.CharField(max_length=255, help_text="individual name")
    logo = models.ImageField(upload_to='serviceProvider%Y/%m/%d//', blank=True, null=True)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], default=1)
    is_verified = models.BooleanField(default=False)
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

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

    @property
    def active_subscription(self):
        from subscriptions.models import Subscription
        return Subscription.objects.filter(
            content_type=ContentType.objects.get_for_model(self),
            object_id=self.id,
            end_date__gte=timezone.now()
        ).first()


