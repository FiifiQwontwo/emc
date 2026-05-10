import uuid
from urllib.parse import urljoin
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from Am.slug import my_slugify
from make.models import Make


class Vehicle(models.Model):
    make = models.ForeignKey(Make, on_delete=models.CASCADE, related_name='vehicles')
    model_name = models.CharField(max_length=255, help_text=' Vehicle model name (e.g., Corolla, Civic)')
    year = models.IntegerField(blank=True, null=True, default=2000)
    transmission = models.CharField(max_length=50, blank=True, choices=[
        ('manual', 'Manual'),
        ('automatic', 'Automatic'),
    ])
    fuel_type = models.CharField(max_length=50, blank=True, choices=[
        ('petrol', 'Petrol'),
        ('diesel', 'Diesel'),
        ('electric', 'Electric'),
        ('hybrid', 'Hybrid'),
    ])
    body_style = models.CharField(max_length=50, blank=True, choices=[
        ('sedan', 'Sedan'),
        ('suv', 'SUV'),
        ('hatchback', 'Hatchback'),
        ('coupe', 'Coupe'),
        ('convertible', 'Convertible'),
        ('van', 'Van'),
        ('minivan', 'Minivan'),
        ('station_wagon', 'Station Wagon'),
        ('crossover', 'Crossover'),

        ('truck', 'Truck'),
        ('pickup', 'Pickup'),
        ('bus', 'Bus'),
        ('trailer', 'Trailer'),
        ('panel_van', 'Panel Van'),

        ('farm_truck', 'Farm Truck'),
        ('tractor', 'Tractor'),
        ('heavy_equipment', 'Heavy Equipment'),

        ('motorcycle', 'Motorcycle'),
        ('atv', 'ATV'),
        ('scooter', 'Scooter'),
        ('snowmobile', 'Snowmobile'),
        ('golf_cart', 'Golf Cart'),

        ('ambulance', 'Ambulance'),
        ('fire_truck', 'Fire Truck'),
        ('garbage_truck', 'Garbage Truck'),
        ('tow_truck', 'Tow Truck'),
        ('rv', 'RV (Recreational Vehicle)')]
                                  )
    drive_type = models.CharField(max_length=50, blank=True, choices=[
        ('2wd', '2WD'),
        ('4wd', '4WD'),
        ('awd', 'AWD'),
        ('fwd', 'FWD'),
        ('rwd', 'RWD'),

    ])
    price_min = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    price_max = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    image = models.ImageField(blank=True, null=True, upload_to='Vehicle/%Y-/%m-/%d')
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = my_slugify(self.model_name)
            if Vehicle.objects.filter(slug=self.slug).exists():
                self.slug = f"{self.slug}-{uuid.uuid4().hex[:6]}"

        super().save(*args, **kwargs)

    @property
    def picture_url(self):
        if self.image:
            return urljoin(settings.MEDIA_URL, self.image.url)
        return None

    def clean(self):
        if self.image:
            max_size = 1 * 1024 * 1024 * 1024
            if self.image.size > max_size:
                raise ValidationError("Image file too large ( > 1GB )")

    def __str__(self):
        return f"{self.make.name} {self.model_name} "

    class Meta:
        ordering = ['make', 'model_name']
