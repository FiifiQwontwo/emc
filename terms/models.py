from urllib.parse import urljoin

from django.db import models

from Am import settings


# Create your models here.
class TermsAndConditions(models.Model):
    title = models.CharField(max_length=200)
    pdf_file = models.FileField(upload_to='pdfs')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    @property
    def pdf_url(self):
        if self.pdf_file:
            return urljoin(settings.MEDIA_URL, self.pdf_file.url)
        return None
