import uuid
from django.db import models
from Am.slug import my_slugify
from urllib.parse import urljoin
from django.conf import settings
from django.core.exceptions import ValidationError


# Create your models here.
class Insurance(models.Model):
    name = models.CharField(max_length=255, help_text="Insurance Companys name")
    phone = models.CharField(max_length=20, help_text="Phone number")
    logo = models.ImageField(blank=True, null=True, upload_to='Insurance/%Y/%m/%d/')
    location = models.CharField(max_length=100, blank=True, null=True, help_text="")
    api_endpoint = models.URLField(blank=True, null=True)
    slug = models.SlugField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = my_slugify(self.name)
            if Insurance.objects.filter(slug=self.slug).exists():
                self.slug = f"{self.slug}-{uuid.uuid4().hex[:6]}"
        super().save(*args, **kwargs)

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
