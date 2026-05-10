import uuid
from django.db import models
from Am.slug import my_slugify
from car.models import Car
from customer.models import Customer
from service_provider.models import ServiceProvider


# Create your models here.
class Service(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    slug = models.SlugField(unique=True, max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = my_slugify(self.name)
            if Service.objects.filter(slug=self.slug).exists():
                self.slug = f"{self.slug}-{uuid.uuid4().hex[:6]}"

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ServiceOffering(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='offerings')
    provider = models.ForeignKey(ServiceProvider, on_delete=models.CASCADE, related_name='service_offerings')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('service', 'provider')

    def __str__(self):
        return f"{self.provider.name} - {self.service.name}"


class Job(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='jobs')
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='jobs')

    order_item = models.OneToOneField(
        "order.OrderItem",
        on_delete=models.CASCADE,
        related_name="job",
        blank=True,
        null=True
    )

    assigned_provider = models.ForeignKey(
        ServiceProvider,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    appointment_date = models.DateField(null=True, blank=True)
    request_date = models.DateTimeField(auto_now_add=True)
    completion_date = models.DateTimeField(null=True, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.assigned_provider and self.order_item.service:
            self.assigned_provider = self.order_item.service.provider
        super().save(*args, **kwargs)

    def __str__(self):
        service_name = (
            self.order_item.service.service.name
            if self.order_item.service else "Service"
        )
        return f"{self.car.license_plate} - {service_name} ({self.status})"


class TowingDetail(models.Model):
    job = models.OneToOneField(Job, on_delete=models.CASCADE, related_name='towing_detail')
    pickup_location = models.CharField(max_length=255)
    dropoff_location = models.CharField(max_length=255, blank=True, null=True)
    is_emergency = models.BooleanField(default=False)
    distance_km = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Towing Details for Job #{self.job.id}"
