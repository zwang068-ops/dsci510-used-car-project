import csv
import time
import random
from pathlib import Path
from typing import List, Dict, Optional

import requests
from bs4 import BeautifulSoup




CITY_SEARCH_URLS = {
    "losangeles": "https://losangeles.craigslist.org/search/cta",
    "sfbay": "https://sfbay.craigslist.org/search/cta",
    "newyork": "https://newyork.craigslist.org/search/cta",
}


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


MAX_PAGES_PER_CITY = 1  



def fetch_html(url: str) -> Optional[str]:
    """Fetch HTML content from a URL.

        Args:
            url: The full URL to request.

        Returns:
            The response HTML as a string if the request succeeds (HTTP 200),
            otherwise None.
        """
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        if resp.status_code == 200:
            return resp.text
        print(f"[WARN] status {resp.status_code} for {url}")
        return None
    except requests.RequestException as e:
        print(f"[ERROR] request failed for {url}: {e}")
        return None


def parse_list_page(html: str) -> List[str]:
    """Parse a Craigslist search results (list) page into listing stubs.

        Extracts each listing card on the results page and returns a minimal
        per-listing record (e.g., title, price, URL, and neighborhood/area if
        available). These stubs are typically used to fetch and enrich each
        listing via the detail page parser.

        Args:
            html: Raw HTML for a Craigslist search results page.
            city: City key indicating which Craigslist site the results came from.

        Returns:
            A list of dictionaries, one per listing, containing at least:
            - city: City key
            - url: Absolute URL to the listing detail page
            - title: Listing title (if present)
            - price: Listing price as a string (if present)
            - area: Neighborhood/area text (if present)
        """

    soup = BeautifulSoup(html, "html.parser")
    links: List[str] = []

    for a in soup.select("li.cl-search-result a[href]"):
        href = a.get("href")
        if href:
            links.append(href)
    if not links:
        for a in soup.select("li.result-row a.result-title, li.result-row a.hdrlnk"):
            href = a.get("href")
            if href:
                links.append(href)
    if not links:
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if any(seg in href for seg in ["/cto/", "/ctd/", "/cta/"]):
                links.append(href)

    print(f"[INFO] found {len(links)} detail links on this page")
    return links



def parse_detail_page(html: str, url: str, city: str) -> Dict[str, str]:
    """Parse a Craigslist vehicle detail page into a standardized record.

        Args:
            html: Raw HTML for the listing detail page.
            url: The listing URL (stored in the output record).
            city: City key indicating which Craigslist site the listing came from.

        Returns:
            A dictionary containing fields like city, url, title, price, year,
            manufacturer, model, odometer, fuel, area, and posted_at (when found).
        """

    soup = BeautifulSoup(html, "html.parser")

    
    title_tag = soup.find("span", id="titletextonly") or soup.find("h1")
    title = title_tag.get_text(strip=True) if title_tag else ""

   
    price_tag = soup.find("span", class_="price")
    price = ""
    if price_tag:
        price = price_tag.get_text(strip=True).replace("$", "").replace(",", "")

   
    area_tag = soup.find("span", class_="neighborhood")
    area = area_tag.get_text(strip=True).strip("()") if area_tag else ""

    
    time_tag = soup.find("time")
    posted_at = time_tag.get("datetime", "").strip() if time_tag else ""

    
    year = ""
    manufacturer = ""
    model = ""
    odometer = ""
    fuel = ""

    for attr_group in soup.find_all(["p", "ul"], class_="attrgroup"):
        for span in attr_group.find_all("span"):
            text = span.get_text(" ", strip=True).lower()

            if "odometer" in text:
                odometer = text.replace("odometer:", "").strip()
            elif "fuel" in text:
                fuel = text.replace("fuel:", "").strip()
            else:
                parts = text.split()
                if parts and parts[0].isdigit() and not year:
                    year = parts[0]
                    if len(parts) >= 2:
                        manufacturer = parts[1]
                    if len(parts) > 2:
                        model = " ".join(parts[2:])

    return {
        "city": city,
        "url": url,
        "title": title,
        "price": price,
        "year": year,
        "manufacturer": manufacturer,
        "model": model,
        "odometer": odometer,
        "fuel": fuel,
        "area": area,
        "posted_at": posted_at,
    }


def build_search_url(base_url: str, page_index: int) -> str:
    """Construct a Craigslist search URL for a given results page index.

    Craigslist paginates results using the `s` query parameter, where each
    page advances by a fixed number of results (commonly 120). This helper
    adds or updates that parameter based on the requested page index.

    Args:
        base_url: The base Craigslist search URL (page 0).
        page: Zero-based page index (0 = first page).

    Returns:
        A full search URL pointing to the requested page of results.
    """

    offset = page_index * 120
    if offset == 0:
        return base_url
    return f"{base_url}?s={offset}"


def ensure_raw_csv_path() -> Path:
    """Ensure the output path for the raw CSV exists and is ready to write.

        Creates the parent directory/directories for the given CSV path if they do
        not already exist (e.g., `data/raw/`). This prevents file write errors when
        saving the scraped dataset.

        Args:
            csv_path: Target path for the raw CSV file.

        Returns:
            The same csv_path, after ensuring its parent directory exists.
        """

    raw_dir = Path("data/raw")
    raw_dir.mkdir(parents=True, exist_ok=True)
    return raw_dir / "used_cars_raw.csv"




def scrape_city(city: str, base_url: str, max_pages: int) -> List[Dict[str, str]]:
    """Scrape listing records for a single city across multiple search pages.

        Args:
            city: City key (must exist in CITY_SEARCH_URLS).
            base_url: Base Craigslist search URL for that city.
            max_pages: Number of list pages to attempt (page_index starts at 0).

        Returns:
            A list of parsed listing dictionaries for the given city.
        """
    city_records: List[Dict[str, str]] = []

    for page_idx in range(max_pages):
        search_url = build_search_url(base_url, page_idx)
        print(f"[INFO] [{city}] list page {page_idx + 1}/{max_pages}: {search_url}")
        list_html = fetch_html(search_url)
        if list_html is None:
            continue

        detail_links = parse_list_page(list_html)
        if not detail_links:
            print(f"[INFO] [{city}] no more links on this page, stop this city.")
            break

        for i, link in enumerate(detail_links, start=1):
            print(f"[INFO]   [{city}] ({i}/{len(detail_links)}) detail: {link}")
            detail_html = fetch_html(link)
            if detail_html is None:
                continue

            record = parse_detail_page(detail_html, link, city)
            city_records.append(record)

            time.sleep(random.uniform(1.0, 2.5))

        time.sleep(random.uniform(2.0, 4.0))

    print(f"[INFO] [{city}] total records scraped: {len(city_records)}")
    return city_records


def scrape_multiple_cities() -> List[Dict[str, str]]:
    """Scrape listing records across all cities configured in CITY_SEARCH_URLS.

        Returns:
            A combined list of listing dictionaries from all configured cities.
        """
    all_records: List[Dict[str, str]] = []

    for city, base_url in CITY_SEARCH_URLS.items():
        records = scrape_city(city, base_url, MAX_PAGES_PER_CITY)
        all_records.extend(records)

    print(f"[INFO] TOTAL records from all cities: {len(all_records)}")
    return all_records


def save_to_csv(records: List[Dict[str, str]], csv_path: Path) -> None:
    """Write scraped records to a CSV file.

        Args:
            records: List of listing dictionaries to write.
            csv_path: Output path for the CSV file.

        Side Effects:
            Creates/overwrites the CSV at csv_path.
        """
    if not records:
        print("[WARN] no records to save")
        return

    fieldnames = list(records[0].keys())
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(f"[INFO] saved {len(records)} rows to {csv_path}")


def main():
    """Run the scraping pipeline and save the raw dataset.

        Steps:
            1) Ensure the output path exists under data/raw
            2) Scrape records from configured cities
            3) Save results to CSV
        """
    csv_path = ensure_raw_csv_path()
    records = scrape_multiple_cities()
    save_to_csv(records, csv_path)


if __name__ == "__main__":
    print("[INFO] starting scraping...")
    main()
