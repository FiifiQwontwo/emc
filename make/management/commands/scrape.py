from django.core.management.base import BaseCommand
from make.makes import scrape_makes


class Command(BaseCommand):
    help = 'Scrape device makes and store them in the database'

    def handle(self, *args, **kwargs):
        scrape_makes()

        self.stdout.write(self.style.SUCCESS('Successfully scraped and saved makes'))