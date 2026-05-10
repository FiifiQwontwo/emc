import uuid
from urllib.parse import urljoin
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from Am import settings
from Am.slug import my_slugify


# Create your models here.
class Make(models.Model):
    name = models.CharField(max_length=255, unique=True)
    logo = models.ImageField(blank=True, null=True, upload_to='Make/%Y/%m/%d/',
                             validators=[
                                 FileExtensionValidator(
                                     allowed_extensions=['jpeg', 'png', 'jpg', 'webp'])])
    is_car = models.BooleanField(default=True)
    is_motor = models.BooleanField(default=False)
    is_tractor = models.BooleanField(default=False)
    is_truck = models.BooleanField(default=False)
    is_bus = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    slug = models.SlugField(max_length=255, unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = my_slugify(self.name)
            if Make.objects.filter(slug=self.slug).exists():
                self.slug = f"{self.slug}-{uuid.uuid4().hex[:6]}"
        super().save(*args, **kwargs)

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

    def __str__(self):
        return self.name
