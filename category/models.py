import uuid

from django.db import models
from Am.slug import my_slugify


# Create your models here.
class Category(models.Model):
    CATEGORY_TYPE = (
        ('product', 'Product'),
        ('service', 'Service'),
    )

    name = models.CharField(max_length=100)
    category_type = models.CharField(max_length=20, choices=CATEGORY_TYPE, default="1")
    slug = models.SlugField(unique=True, max_length=100, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.category_type})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = my_slugify(self.name)
            if Category.objects.filter(slug=self.slug).exists():
                self.slug = f"{self.slug}-{uuid.uuid4().hex[:6]}"
        super().save(*args, **kwargs)