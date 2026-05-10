from django.db import models

from city.models import City
from custom_user.models import CustomUser
from shippingCompany.models import ShippingCompany


# Create your models here.

class ShippingStaff(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    shipping_company = models.ForeignKey(ShippingCompany, on_delete=models.CASCADE,
                                         related_name="shipping_staff_members")
    ROLE_CHOICES = [
        ("loader", "Loader"),
        ("driver", "Driver"),
        ('dispatch', 'Dispatch Officer'),
        ("manager", "Manager"),
        ("support", "Customer Support"),
        ("sales", "Sales Staff"),
    ]
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, default="loader")
    full_name = models.CharField(max_length=255)
    phone = models.CharField(max_length=15, blank=True, null=True)
    is_active = models.BooleanField(
        default=True,
        help_text="Controls access without deleting user"
    )
    city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'shipping_company')
        verbose_name = "Shipping Company Staff"
        verbose_name_plural = "Shipping Company Staff"

    def __str__(self):
        return f"{self.full_name} - {self.shipping_company.name} ({self.role})"
