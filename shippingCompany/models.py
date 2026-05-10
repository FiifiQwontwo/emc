from django.db import models
from Am.slug import my_slugify
from city.models import City
from custom_user.models import CustomUser


# Create your models here.
class ShippingCompany(models.Model):
    name = models.CharField(max_length=255, unique=True, help_text="Shipping Companys name")
    logo = models.ImageField(blank=True, null=True, upload_to='ShippingCompany/%Y/%m/%d/')
    phone = models.CharField(max_length=10, help_text="Active Phone number")
    address = models.TextField(blank=True, null=True)
    verified=models.BooleanField(default=False)
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    city = models.ForeignKey(City, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    slug = models.SlugField(max_length=100, unique=True)
    updated_at = models.DateTimeField(auto_now=True)

    def picture_url(self):
        if self.logo:
            return self.logo.url
        return None

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.slug = my_slugify(self.name)
        super(ShippingCompany, self).save(*args, **kwargs)

