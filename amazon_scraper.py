"""
Amazon.in Laptop Scraper
========================
Scrapes laptop listings from Amazon.in and saves results to a timestamped CSV.

Fields collected:
  - Title
  - Price
  - Rating
  - Result Type  (Ad / Organic)
  - Image URL
  - Product URL

SETUP (run once in your terminal):
    pip install requests beautifulsoup4 lxml

RUN:
    python amazon_scraper.py
"""

import csv
import random
import time
from datetime import datetime

import requests
from bs4 import BeautifulSoup

# ─────────────────────────── CONFIG ──────────────────────────────────────────
SEARCH_QUERY    = "laptops"
PAGES_TO_SCRAPE = 3          # change to scrape more pages (each page ~20 items)
BASE_URL        = "https://www.amazon.in"
OUTPUT_FILE     = f"amazon_laptops_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
DELAY_RANGE     = (2.5, 5.0) # seconds between requests — be polite to the server
# ─────────────────────────────────────────────────────────────────────────────

# Rotate user-agents so requests look more like a real browser
USER_AGENTS = [
    ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
     "AppleWebKit/537.36 (KHTML, like Gecko) "
     "Chrome/124.0.0.0 Safari/537.36"),
    ("Mozilla/5.0 (Macintosh; Intel Mac OS X 14_4_1) "
     "AppleWebKit/605.1.15 (KHTML, like Gecko) "
     "Version/17.4.1 Safari/605.1.15"),
    ("Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) "
     "Gecko/20100101 Firefox/125.0"),
]


def make_session() -> requests.Session:
    """Create a requests session that looks like a real browser."""
    session = requests.Session()
    session.headers.update({
        "User-Agent":      random.choice(USER_AGENTS),
        "Accept-Language": "en-IN,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Accept":          ("text/html,application/xhtml+xml,"
                            "application/xml;q=0.9,image/avif,"
                            "image/webp,*/*;q=0.8"),
        "Referer":         "https://www.amazon.in/",
        "DNT":             "1",
        "Connection":      "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    })
    return session


def fetch_page(session: requests.Session, url: str) -> BeautifulSoup | None:
    """GET a URL and return a BeautifulSoup object, or None on failure."""
    try:
        response = session.get(url, timeout=20)
    except requests.RequestException as exc:
        print(f"  [!] Network error: {exc}")
        return None

    if response.status_code == 503:
        print("  [!] 503 – Amazon is rate-limiting. Try again after a few minutes.")
        return None
    if response.status_code != 200:
        print(f"  [!] Unexpected status {response.status_code}")
        return None

    return BeautifulSoup(response.text, "lxml")


def parse_products(soup: BeautifulSoup) -> list[dict]:
    """Extract all product cards from an Amazon search-results page."""
    products = []

    # Every product card on Amazon has this data attribute
    cards = soup.find_all("div", {"data-component-type": "s-search-result"})

    for card in cards:
        # Ad or Organic
        is_ad = bool(
            card.find("span", string=lambda t: t and "Sponsored" in t)
            or card.find("span", {"class": lambda c: c and "puis-sponsored" in c})
        )
        result_type = "Ad" if is_ad else "Organic"

        # Title
        title_tag = (
            card.find("span", {"class": "a-size-medium"})
            or card.find("span", {"class": "a-size-base-plus"})
            or card.find("h2")
        )
        title = title_tag.get_text(strip=True) if title_tag else "N/A"

        # Rating
        rating_tag = card.find("span", {"class": "a-icon-alt"})
        rating = rating_tag.get_text(strip=True) if rating_tag else "N/A"

        # Price
        price_whole = card.find("span", {"class": "a-price-whole"})
        price = "Rs." + price_whole.get_text(strip=True) if price_whole else "N/A"

        # Image
        img_tag = card.find("img", {"class": "s-image"})
        image_url = img_tag.get("src", "N/A") if img_tag else "N/A"

        # Product link
        link_tag = card.find("a", {"class": "a-link-normal s-no-outline"})
        if not link_tag:
            h2 = card.find("h2", class_="a-size-mini")
            link_tag = h2.find("a") if h2 else None
        product_url = (BASE_URL + link_tag["href"]) if link_tag and link_tag.get("href") else "N/A"

        products.append({
            "Title":       title,
            "Price":       price,
            "Rating":      rating,
            "Result Type": result_type,
            "Image URL":   image_url,
            "Product URL": product_url,
        })

    return products


def save_csv(data: list[dict], filename: str) -> None:
    """Write the collected data to a CSV file."""
    if not data:
        print("\n[WARNING] No products were collected -- nothing to save.")
        return

    fieldnames = ["Title", "Price", "Rating", "Result Type", "Image URL", "Product URL"]
    with open(filename, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

    print(f"\n[DONE] Saved {len(data)} products --> {filename}")


def main():
    print("=" * 60)
    print(f"  Amazon.in Scraper  |  query: '{SEARCH_QUERY}'")
    print(f"  Pages: {PAGES_TO_SCRAPE}  |  Output: {OUTPUT_FILE}")
    print("=" * 60)

    session      = make_session()
    all_products = []

    for page in range(1, PAGES_TO_SCRAPE + 1):
        url = f"{BASE_URL}/s?k={SEARCH_QUERY.replace(' ', '+')}&page={page}"
        print(f"\nPage {page}/{PAGES_TO_SCRAPE}  -->  {url}")

        soup = fetch_page(session, url)
        if soup is None:
            print("  Skipping this page.")
            continue

        products = parse_products(soup)
        print(f"  {len(products)} products found on this page.")
        all_products.extend(products)

        # Preview first product
        if products:
            p = products[0]
            print(f"  Sample: {p['Title'][:55]} | {p['Price']} | {p['Rating']} | {p['Result Type']}")

        if page < PAGES_TO_SCRAPE:
            delay = random.uniform(*DELAY_RANGE)
            print(f"  Waiting {delay:.1f}s before next page...")
            time.sleep(delay)

    save_csv(all_products, OUTPUT_FILE)
    print(f"\n  Total products scraped: {len(all_products)}")
    print("=" * 60)


if __name__ == "__main__":
    main()
