from django.db import models

from city.models import City
from custom_user.models import CustomUser
from dealer.models import Dealer


# Create your models here.
class DealerStaff(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    dealer = models.ForeignKey(Dealer, on_delete=models.CASCADE, related_name="staff_members")

    ROLE_CHOICES = [
        ("owner", "Owner / Administrator"),
        ("manager", "Manager"),
        ("sales", "Sales Staff"),
        ("inventory", "Inventory Staff"),
        ("support", "Customer Support"),
    ]
    full_name = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=20, blank=True, null=True)

    city = models.ForeignKey(
        City,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="dealer_staff_city"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Controls access without deleting user"
    )
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, default="sales")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} - {self.dealer.business_name} ({self.role})"
