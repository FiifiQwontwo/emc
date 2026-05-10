from urllib.parse import urljoin
from django.core.exceptions import ValidationError
from django.db import models
from Am import settings
from Am.slug import my_slugify
from city.models import City
from custom_user.models import CustomUser


# Create your models here.
class Company(models.Model):
    name = models.CharField(max_length=100)
    city = models.ForeignKey(City,on_delete=models.CASCADE)
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    logo = models.ImageField(upload_to="company/logos/%Y/%m/%d/", blank=True, null=True)
    phone = models.CharField(max_length=15)
    website = models.URLField(blank=True, max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    slug = models.SlugField(max_length=255, unique=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['name'])
        ]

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

    def save(self, *args, **kwargs):
        self.slug = my_slugify(self.name)
        super(Company, self).save(*args, **kwargs)




