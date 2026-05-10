from django.db import models
from custom_user.models import CustomUser
from id.models import Identity_card
from Am.slug import my_slugify
from PIL import Image  # noqa: F401
from PIL.ExifTags import TAGS  # noqa: F401
import os  # noqa: F401
from registration.utilities import extract_exif_data, get_gps_coordinates

STATUS_CHOICES = [
    ('pending', 'Pending Review'),
    ('approved', 'Approved'),
    ('rejected', 'Rejected'),
]


# Create your models here.
class Registration(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name="registration")
    legal_business_name = models.CharField(max_length=255)
    business_registration_certificate = models.FileField(upload_to='registrations/%Y/%m/%d/')
    name_of_owner = models.CharField(max_length=255)
    id_number = models.CharField(max_length=100)
    id_type = models.ForeignKey(Identity_card, on_delete=models.CASCADE)
    id_type_image = models.ImageField(upload_to='registrations_id/%Y/%m/%d/', blank=True, null=True)
    device_make = models.CharField(max_length=100, blank=True, null=True)
    device_model = models.CharField(max_length=100, blank=True, null=True)
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)
    image_tags = models.TextField(blank=True, null=True)
    phone_number = models.CharField(max_length=20)
    address = models.TextField(blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user'], name='unique_user_registration')
        ]

    def __str__(self):
        return self.legal_business_name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = my_slugify(self.legal_business_name)
        super().save(*args, **kwargs)

        # Only process if image exists
        if self.id_type_image:
            try:
                image_path = self.id_type_image.path
                exif_data = extract_exif_data(image_path)

                #  Extract device info
                make = exif_data.get("Make")
                model = exif_data.get("Model")

                #  Extract GPS
                lat, lon = get_gps_coordinates(exif_data)

                updated_fields = []

                if make and make != self.device_make:
                    self.device_make = make
                    updated_fields.append("device_make")

                if model and model != self.device_model:
                    self.device_model = model
                    updated_fields.append("device_model")

                if lat and lat != self.latitude:
                    self.latitude = lat
                    updated_fields.append("latitude")

                if lon and lon != self.longitude:
                    self.longitude = lon
                    updated_fields.append("longitude")

                if updated_fields:
                    super().save(update_fields=updated_fields)

            except Exception as e:
                print(f"Image processing failed: {e}")
