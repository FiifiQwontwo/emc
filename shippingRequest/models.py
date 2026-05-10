from django.core.exceptions import ValidationError
from django.db import models
from django.contrib.auth import get_user_model
from city.models import City
from car.models import Car
from shippingCompany.models import ShippingCompany

User = get_user_model()


def validate_vin(value):
    if len(value) != 17:
        raise ValidationError("VIN must be exactly 17 characters long")
    if not value.isalnum():
        raise ValidationError("VIN must be alphanumeric")


class ShippingRequest(models.Model):
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='shipping_requests'
    )

    car = models.ForeignKey(
        Car,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    vin = models.CharField(
        max_length=17,
        db_index=True,
        validators=[validate_vin]
    )

    # Snapshot fields (important)
    car_make = models.CharField(max_length=100, blank=True)
    car_model = models.CharField(max_length=100, blank=True)
    car_year = models.PositiveIntegerField(null=True, blank=True)

    origin_city = models.ForeignKey(
        City,
        on_delete=models.PROTECT,
        related_name='shipping_origins'
    )

    destination_city = models.ForeignKey(
        City,
        on_delete=models.PROTECT,
        related_name='shipping_destinations'
    )

    shipping_company = models.ForeignKey(
        ShippingCompany,
        on_delete=models.PROTECT
    )

    SHIPPING_TYPE_CHOICES = [
        ('roro', 'Roro'),
        ('container', 'Container'),
        ('air', 'Air Freight'),
        ('other', 'Other'),
    ]

    shipping_type = models.CharField(
        max_length=20,
        choices=SHIPPING_TYPE_CHOICES,
        default='container'
    )

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('quoted', 'Quoted'),
        ('booked', 'Booked'),
        ('in_warehouse', 'In Warehouse'),
        ('loaded', 'Loaded'),
        ('departed', 'Departed'),
        ('arrived', 'Arrived'),
        ('clearing', 'Clearing'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    cost_estimate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    final_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    tracking_code = models.CharField(max_length=100, unique=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        if self.car:
            if not self.car.vin:
                raise ValidationError("Selected car does not have a VIN")

            self.vin = self.car.vin
            self.car_make = self.car.make.name
            self.car_model = self.car.model.name
            self.car_year = self.car.year

        else:
            if not self.vin:
                raise ValidationError("VIN is required if no car is selected")

        validate_vin(self.vin)

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
