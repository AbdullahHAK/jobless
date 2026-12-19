import logging
from datetime import date

import requests
from bs4 import BeautifulSoup

from .base import Job, Scraper
from .registry import register

logger = logging.getLogger(__name__)

BASE_URL = "https://strategic-systems-international.breezy.hr"
CAREERS_URL = f"{BASE_URL}/"
REQUEST_TIMEOUT_SECONDS = 10

# Breezy-hosted careers page. This company hires globally (Argentina,
# Brazil, Colombia, Dubai, Lahore, Mexico, Uruguay); a role open in
# several countries at once renders its location as "Multiple Locations"
# (previously an unresolved "%LABEL_MULTIPLE_LOCATIONS%" placeholder, but
# Breezy's rendering changed - confirmed 2026-12-19), so those are still
# skipped rather than guessed at. Breezy also changed how single-country
# Pakistan postings render: some now show "Lahore, Punjab" instead of the
# old literal "Lahore, PK", and some show the bare country "Pakistan"
# with no city at all - so postings are kept whenever their location
# mentions "Lahore" or "Pakistan", rather than matching one exact string.
# robots.txt only disallows a few static-asset paths and AhrefsBot
# specifically.
HEADERS = {
    "User-Agent": "JoblessBot/0.1 (+https://github.com/jobless; job board aggregator for PK software jobs)",
    "Accept": "text/html",
}


def _is_pakistan_location(location: str) -> bool:
    return "Lahore" in location or "Pakistan" in location


@register
class StrategicSystemsInternationalScraper(Scraper):
    company_name = "Strategic Systems International"

    def scrape(self) -> list[Job]:
        jobs: list[Job] = []
        seen_links: set[str] = set()

        response = requests.get(CAREERS_URL, headers=HEADERS, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "lxml")
        for item in soup.select("li.position"):
            location_el = item.select_one(".location span")
            location = location_el.get_text(strip=True) if location_el else ""
            if not location or not _is_pakistan_location(location):
                continue

            link_el = item.select_one(".position-details a[href]")
            title_el = link_el.find("h2") if link_el else None
            if link_el is None or title_el is None:
                continue

            href = link_el["href"]
            if href in seen_links:
                continue
            seen_links.add(href)

            jobs.append(
                Job(
                    title=title_el.get_text(strip=True),
                    company=self.company_name,
                    location=location,
                    apply_link=BASE_URL + href,
                    date_scraped=date.today(),
                )
            )

        logger.info("scraped %d jobs from %s", len(jobs), self.company_name)
        return jobs
