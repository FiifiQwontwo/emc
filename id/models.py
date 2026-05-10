from Am import settings
from Am.slug import my_slugify
from django.db import models


# Create your models here.
class Identity_card(models.Model):
    name = models.CharField(max_length=100, unique=True, default='Ghana Card')
    pic = models.ImageField(blank=True, null=True, upload_to='IDTYPE/%Y/%m/%d/')
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='id_cards', blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name='updated at', auto_now=True)
    slug = models.SlugField(max_length=100, unique=True, default='id_0001')

    class Meta:
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['name'])
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = my_slugify(self.name)
            if Identity_card.objects.filter(slug=self.slug).exists():
                self.slug = f"{self.slug}-{self.created_at.strftime('%Y%m%d%H%M%S')}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
