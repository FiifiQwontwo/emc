from decimal import Decimal
import uuid
from django.utils.text import slugify
from django.conf import settings
from django.db import models
from category.models import Category
from customer.models import Customer
from dealer.models import Dealer
from makemodel.models import Vehicle


class SparePart(models.Model):
    dealer = models.ForeignKey(Dealer, on_delete=models.CASCADE, related_name='spare_parts')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name="spare_parts")
    part_name = models.CharField(max_length=255)
    brand = models.CharField(max_length=255, blank=True, null=True)
    part_number = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    stock_quantity = models.IntegerField(default=0)
    is_genuine = models.BooleanField(default=True)
    main_image = models.ImageField(upload_to="spare_parts/images/", blank=True, null=True)
    video = models.FileField(upload_to="spare_parts/videos/", blank=True, null=True)
    is_active = models.BooleanField(default=True)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.part_name)
            if SparePart.objects.filter(slug=self.slug).exists():
                self.slug = f"{self.slug}-{uuid.uuid4().hex[:6]}"

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.part_name} ({self.dealer.business_name})"

    @property
    def picture_url(self):
        return self.main_image.url if self.main_image else None


class SparePartImage(models.Model):
    spare_part = models.ForeignKey(SparePart, on_delete=models.CASCADE, related_name='additional_images')
    image = models.ImageField(upload_to='spare_parts/images/')
    caption = models.CharField(max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    @property
    def picture_url(self):
        return self.image.url if self.image else None


class SparePartReview(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    spare_part = models.ForeignKey(SparePart, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['customer', 'spare_part'],
                name='unique_customer_part_review'
            )
        ]

    def __str__(self):
        return f"Review by {self.customer.user.email} - {self.rating}⭐"


class SparePartCompatibleVehicle(models.Model):
    spare_part = models.ForeignKey(SparePart, on_delete=models.CASCADE)
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.spare_part, self.vehicle)
            if SparePartCompatibleVehicle.objects.filter(slug=self.slug).exists():
                self.slug = f"{self.slug}-{uuid.uuid4().hex[:6]}"

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.vehicle.model_name} ({self.spare_part.part_name})"


