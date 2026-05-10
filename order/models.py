import uuid
from django.core.exceptions import ValidationError
from django.db import models
from customer.models import Customer
from service.models import ServiceOffering
from spareparts.models import SparePart
from Am.slug import my_slugify


class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )

    user = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="orders")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    delivery_address = models.TextField(blank=True, null=True)
    slug = models.SlugField(unique=True, max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.slug}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = my_slugify(self.status)
            if Order.objects.filter(slug=self.slug).exists():
                self.slug = f"{self.slug}-{uuid.uuid4().hex[:6]}"

        super().save(*args, **kwargs)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    spare_part = models.ForeignKey(SparePart, null=True, blank=True, on_delete=models.SET_NULL)
    service = models.ForeignKey(ServiceOffering, null=True, blank=True, on_delete=models.SET_NULL)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=13, decimal_places=2)
    slug = models.SlugField(max_length=100, unique=True, blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = my_slugify(self.order.created_at)
            if OrderItem.objects.filter(slug=self.slug).exists():
                self.slug = f"{self.slug}-{uuid.uuid4().hex[:6]}"

        super().save(*args, **kwargs)

    def __str__(self):
        return f"Item in Order #{self.order.slug}"

    def clean(self):
        if not self.spare_part and not self.service:
            raise ValidationError("Must be a spare part or service")
        if self.spare_part and self.service:
            raise ValidationError("Cannot have both spare part and service")
