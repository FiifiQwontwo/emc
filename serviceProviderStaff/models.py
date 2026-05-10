from django.db import models
from custom_user.models import CustomUser
from service_provider.models import ServiceProvider
from city.models import City

# Create your models here.


class ServiceProviderStaff(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    service_provider = models.ForeignKey(
        ServiceProvider,
        on_delete=models.CASCADE,
        related_name="staff_members"
    )

    ROLE_CHOICES = [
        ("owner", "Owner / Administrator"),
        ("mechanic", "Mechanic"),
        ("manager", "Manager"),
        ("support", "Customer Support"),
        ("sales", "Sales Staff"),
    ]

    role = models.CharField(max_length=50, choices=ROLE_CHOICES, default="mechanic")
    full_name = models.CharField(max_length=255)
    phone = models.CharField(max_length=15)
    city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True, blank=True)
    is_active = models.BooleanField(
        default=True,
        help_text="Controls access without deleting user"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} - {self.service_provider.name} ({self.role})"
