import requests
from bs4 import BeautifulSoup
import json
import csv
import time
from typing import Optional


BASE_URL = "https://quotes.toscrape.com"


def get_page(url: str) -> Optional[BeautifulSoup]:
    """Fetch a page and return a BeautifulSoup object or None on failure"""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")
    except requests.RequestException as e:
        print(f"  [ERROR] Failed to fetch {url}: {e}")
        return None


def scrape_author(author_url: str, author_cache: dict) -> dict:
    """
    Scrape author's profile page
    use a cache to avoid re-fetching the same author multiple times
    """
    if author_url in author_cache:
        return author_cache[author_url]

    soup = get_page(author_url)
    if not soup:
        return {"full_name": "Unknown", "date_of_birth": "Unknown", "place_of_birth": "Unknown"}

    full_name = soup.select_one(".author-title")
    date_of_birth = soup.select_one(".author-born-date")
    place_of_birth = soup.select_one(".author-born-location")

    author_data = {
        "full_name": full_name.get_text(strip=True) if full_name else "Unknown",
        "date_of_birth": date_of_birth.get_text(strip=True) if date_of_birth else "Unknown",
        "place_of_birth": place_of_birth.get_text(strip=True).lstrip("in ").strip()
        if place_of_birth
        else "Unknown",
    }

    author_cache[author_url] = author_data
    time.sleep(0.3) # delay between author page requests
    return author_data


def scrape_all_quotes() -> list[dict]:
    """
    Scrape all quotes across all pages, following pagination.
    For each quote, also fetches the author's profile page.
    """
    all_quotes = []
    author_cache = {}
    page_url = BASE_URL
    page_num = 1

    while page_url:
        print(f"  Scraping page {page_num}: {page_url}")
        soup = get_page(page_url)
        if not soup:
            break

        quote_divs = soup.select(".quote")
        for quote_div in quote_divs:
            # Quote text
            text_el = quote_div.select_one(".text")
            quote_text = text_el.get_text(strip=True).strip("\u201c\u201d") if text_el else ""

            # Author name
            author_el = quote_div.select_one(".author")
            author_name = author_el.get_text(strip=True) if author_el else "Unknown"

            # Tags
            tag_els = quote_div.select(".tag")
            tags = [tag.get_text(strip=True) for tag in tag_els]

            # Author profile link
            author_link_el = quote_div.select_one("a[href*='/author/']")
            author_profile_data = {"full_name": author_name, "date_of_birth": "N/A", "place_of_birth": "N/A"}
            if author_link_el:
                author_url = BASE_URL + author_link_el["href"]
                author_profile_data = scrape_author(author_url, author_cache)

            all_quotes.append(
                {
                    "quote_text": quote_text,
                    "author_name": author_name,
                    "tags": ", ".join(tags),
                    "author_full_name": author_profile_data["full_name"],
                    "author_date_of_birth": author_profile_data["date_of_birth"],
                    "author_place_of_birth": author_profile_data["place_of_birth"],
                }
            )

        # Pagination
        next_btn = soup.select_one("li.next > a")
        if next_btn:
            page_url = BASE_URL + next_btn["href"]
            page_num += 1
            time.sleep(0.5)  # delay between pages
        else:
            page_url = None  # no more pages

    return all_quotes


def save_json(data: list[dict], filename: str):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"  Saved {len(data)} records to {filename}")


def save_csv(data: list[dict], filename: str):
    if not data:
        return
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    print(f"  Saved {len(data)} records to {filename}")


if __name__ == "__main__":
    print("Starting scraper...")
    quotes = scrape_all_quotes()
    print(f"\nTotal quotes scraped: {len(quotes)}")

    print("\nSaving data...")
    save_json(quotes, "quotes_data.json")
    save_csv(quotes, "quotes_data.csv")

    print("\nDone!")