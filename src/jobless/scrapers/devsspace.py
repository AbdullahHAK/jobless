import logging
from datetime import date

import requests
from bs4 import BeautifulSoup

from .base import Job, Scraper
from .registry import register

logger = logging.getLogger(__name__)

BASE_URL = "https://devsspace.com"
CAREERS_URL = f"{BASE_URL}/careers"
REQUEST_TIMEOUT_SECONDS = 10

# Small Lahore software house, custom careers page (no third-party ATS),
# fully permissive robots.txt. Each opening is a `.career-box` card with a
# location, a title link to its own `hrm.devsspace.com/careers/<id>` page
# (their self-hosted HRM system, doubling as the apply page - a real,
# unique per-job URL, unlike GenXe/NevkaSystems which only had a shared
# generic apply form), and a department shown inline next to the title
# (e.g. "Business Development Manager - Sales"). Only the title itself is
# kept, not the department suffix. A React-hydration artifact leaves an
# empty HTML comment between the title and department text - harmless,
# `find(string=True, recursive=False)` only grabs the title's own direct
# text node so the comment and department span are never touched. Role mix
# right now is 100% non-engineering (Business Development, Digital
# Marketing) - kept anyway as the same "accept a thinner, less
# engineering-heavy board for a real company" tradeoff already made for
# Zameen.com/foodpanda/Jazz, just a more extreme case of it.
HEADERS = {
    "User-Agent": "JoblessBot/0.1 (+https://github.com/jobless; job board aggregator for PK software jobs)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


@register
class DevsSpaceScraper(Scraper):
    company_name = "DevsSpace"

    def scrape(self) -> list[Job]:
        jobs: list[Job] = []

        response = requests.get(CAREERS_URL, headers=HEADERS, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "lxml")
        for card in soup.select("div.career-box"):
            link_el = card.select_one("h3 a[href]")
            if link_el is None:
                continue

            title = link_el.find(string=True, recursive=False)
            if title is None or not title.strip():
                continue

            location_el = card.select_one("span.location")
            location = location_el.get_text(strip=True) if location_el else "Pakistan"

            jobs.append(
                Job(
                    title=title.strip(),
                    company=self.company_name,
                    location=location,
                    apply_link=link_el["href"],
                    date_scraped=date.today(),
                )
            )

        logger.info("scraped %d jobs from %s", len(jobs), self.company_name)
        return jobs
