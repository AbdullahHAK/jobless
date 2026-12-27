import logging
from datetime import date

import requests
from bs4 import BeautifulSoup

from .base import Job, Scraper
from .registry import register

logger = logging.getLogger(__name__)

BASE_URL = "https://gamedistrict.applytojob.com"
CAREERS_URL = f"{BASE_URL}/apply"
REQUEST_TIMEOUT_SECONDS = 10

# Game District (Pakistan's largest mobile game studio) hires through a
# JazzHR-hosted board (applytojob.com) - plain server-rendered HTML, no JS
# or API needed. Each posting is a 'li.list-group-item' with the title and
# apply link in 'h3.list-group-item-heading a[href]' and the location in
# the sibling 'ul.list-inline.list-group-item-text li'. The studio mostly
# hires in Lahore but also carries the odd foreign role (e.g. a US-based
# ASO Associate), so postings are kept only when "Pakistan" appears in the
# location text. robots.txt only disallows SemrushBot/dotbot entirely and
# a '/cb' tracking path for everyone else - nothing relevant is blocked.
HEADERS = {
    "User-Agent": "JoblessBot/0.1 (+https://github.com/jobless; job board aggregator for PK software jobs)",
    "Accept": "text/html",
}


@register
class GameDistrictScraper(Scraper):
    company_name = "Game District"

    def scrape(self) -> list[Job]:
        jobs: list[Job] = []

        response = requests.get(CAREERS_URL, headers=HEADERS, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "lxml")
        for item in soup.select("li.list-group-item"):
            link_el = item.select_one("h3.list-group-item-heading a[href]")
            if link_el is None:
                continue

            location_el = item.select_one("ul.list-inline.list-group-item-text li")
            location = location_el.get_text(strip=True) if location_el else ""
            if "Pakistan" not in location:
                continue

            jobs.append(
                Job(
                    title=link_el.get_text(strip=True),
                    company=self.company_name,
                    location=location,
                    apply_link=link_el["href"],
                    date_scraped=date.today(),
                )
            )

        logger.info("scraped %d jobs from %s", len(jobs), self.company_name)
        return jobs
