from django.db import models
from django.utils.timezone import now

from custom_user.models import CustomUser
from Am.slug import my_slugify
from id.models import Identity_card
from insurance.models import Insurance
from subscriptions.models import Subscription


# Create your models here.
class Insurer(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    ins = models.ForeignKey(Insurance, on_delete=models.DO_NOTHING)
    id_type = models.ForeignKey(Identity_card, on_delete=models.DO_NOTHING)
    id_number = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    agent_code = models.CharField(max_length=100, blank=True)
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE, blank=True, null=True)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    last_update = models.DateTimeField(blank=True, null=True)
    date_joined = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(verbose_name='last login', auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['last_name', 'first_name']),
        ]

    def __str__(self):
        return self.last_name + ' ' + self.first_name

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    def save(self, *args, **kwargs):
        self.slug = my_slugify(f"{self.first_name}-{self.last_name}")
        self.last_update = now()
        super().save(*args, **kwargs)
