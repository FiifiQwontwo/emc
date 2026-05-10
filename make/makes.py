import requests
from bs4 import BeautifulSoup
from .models import Make


def scrape_makes():
    url = 'https://www.carlogos.org/car-brands-a-z/'

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": (
            "text/html,application/xhtml+xml,"
            "application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8"
        ),
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.google.com/",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }

    response = requests.get(url, headers=headers, timeout=15)

    print("Status:", response.status_code)

    if response.status_code != 200:
        print(response.text[:500])
        return

    soup = BeautifulSoup(response.text, 'html.parser')

    brand_items = soup.select('a[href*="/car-brands/"]')

    print(f"Found {len(brand_items)} brands")

    for brand_item in brand_items:
        name = brand_item.get_text(strip=True)

        if not name:
            continue

        Make.objects.get_or_create(name=name)