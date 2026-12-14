import logging
import re
from datetime import date

import requests
from bs4 import BeautifulSoup

from .base import Job, Scraper
from .registry import register

logger = logging.getLogger(__name__)

BASE_URL = "https://www.wamolabs.com"
CAREERS_URL = f"{BASE_URL}/careers"
REQUEST_TIMEOUT_SECONDS = 10

# Custom-built careers page (no third-party ATS), found via a tip about the
# company from an outside user and verified independently. robots.txt
# explicitly names ClaudeBot/Claude-User/Claude-SearchBot alongside the
# other major AI crawlers and allows "/" for all of them, only disallowing
# /admin, /api/, /login, /interview-feedback/ and /application-success -
# none of which overlap /careers. Every opening is a server-rendered
# <article> card (title, description, "N openings" count, location,
# Apply button) linking to its own /careers/<slug> page, which doubles as
# the apply page - same one-URL-per-role pattern as Jin Technologies.
# Location text is inconsistently suffixed ("Lahore" vs "Lahore, Pakistan")
# across cards; only the city name before the opening count is kept.
HEADERS = {
    "User-Agent": "JoblessBot/0.1 (+https://github.com/jobless; job board aggregator for PK software jobs)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}
LOCATION_PATTERN = re.compile(r"📍\s*(.+?)\s+\d+\s+openings?\s+Apply$")


@register
class WamoLabsScraper(Scraper):
    company_name = "WAMO Labs"

    def scrape(self) -> list[Job]:
        jobs: list[Job] = []

        response = requests.get(CAREERS_URL, headers=HEADERS, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "lxml")
        for article in soup.find_all("article"):
            title_el = article.find("h3")
            link_el = title_el.find_parent("a", href=True) if title_el else None
            if title_el is None or link_el is None:
                continue

            match = LOCATION_PATTERN.search(article.get_text(" ", strip=True))
            location = match.group(1).strip() if match else "Pakistan"

            jobs.append(
                Job(
                    title=title_el.get_text(strip=True),
                    company=self.company_name,
                    location=location,
                    apply_link=BASE_URL + link_el["href"],
                    date_scraped=date.today(),
                )
            )

        logger.info("scraped %d jobs from %s", len(jobs), self.company_name)
        return jobs
