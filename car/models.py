import re
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from customer.models import Customer
from makemodel.models import Vehicle
from Am.slug import my_slugify
import re
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models


class Car(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='cars')
    model = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='cars')
    model_year = models.IntegerField(blank=True, null=True, default=2000)
    license_plate = models.CharField(
        max_length=20,
        unique=True,
        db_index=True,
        validators=[
            RegexValidator(
                regex=r'^[A-Za-z0-9\- ]{3,20}$',
                message='License plate must be 3–20 characters and contain only letters, numbers, spaces, or hyphens.'
            )
        ]
    )

    vin = models.CharField(
        max_length=17,
        blank=True,
        null=True,
        unique=True,
        db_index=True
    )

    color = models.CharField(max_length=50, blank=True, null=True)
    fueltype = models.CharField(max_length=100, choices=[
        ('Petrol', 'Petrol'),
        ('Diesel', 'Diesel'),
        ('Electric', 'Electric'),
        ('Hybrid', 'Hybrid'),
        ('Others', 'Others'),

    ],
                                default='Petrol')
    is_active = models.BooleanField(default=True, help_text='If the car is actively used')
    condition = models.CharField(
        max_length=30,
        choices=[
            ('New', 'New'),
            ('Used', 'Used'),
            ('Certified Pre-Owned', 'Certified Pre-Owned')
        ],
        default='Used'
    )

    engine_size = models.CharField(
        max_length=10,
        blank=True,
        null=True,
        help_text="Engine capacity (e.g., 2.0L)"
    )

    slug = models.SlugField(
        max_length=255,
        unique=True,
        blank=True,
        help_text="Auto-generated. You can edit."
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        super().clean()

        if self.vin:
            self.vin = self.vin.strip().upper()
            vin_pattern = re.compile(r'^[A-HJ-NPR-Z0-9]{17}$')
            if not vin_pattern.match(self.vin):
                raise ValidationError({
                    'vin': "VIN must be 17 characters long, alphanumeric, and must not contain I, O, or Q."
                })

        if self.license_plate:
            self.license_plate = self.license_plate.strip()
            plate_pattern = re.compile(r'^[A-Za-z0-9\- ]{3,20}$')
            if not plate_pattern.match(self.license_plate):
                raise ValidationError({
                    'license_plate': "License plate must be 3–20 characters and contain only letters, numbers, "
                                     "spaces, or hyphens."
                })

    def save(self, *args, **kwargs):
        if self.vin:
            self.vin = self.vin.strip().upper()
        if self.license_plate:
            self.license_plate = self.license_plate.strip()

        self.full_clean()

        if not self.slug:
            base_slug = my_slugify(f"{self.customer.last_name}-{self.license_plate}")
            slug = base_slug
            num = 1
            while Car.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{num}"
                num += 1
            self.slug = slug

        super(Car, self).save(*args, **kwargs)

    def __str__(self):
        return f"{self.model.model_name} - {self.license_plate}"


class CarImage(models.Model):
    car = models.ForeignKey('Car', on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(blank=True, null=True, upload_to='CarImage/%Y/%m/%d/',
                              validators=[
                                  FileExtensionValidator(
                                      allowed_extensions=['jpeg ', 'png', 'jpg', 'webp'])])
    caption = models.CharField(max_length=255, blank=True, null=True, help_text="Optional caption for the image")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.car} - {self.caption or 'No Caption'}"
