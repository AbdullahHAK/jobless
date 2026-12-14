import logging
from datetime import date

import requests
from bs4 import BeautifulSoup

from .base import Job, Scraper
from .registry import register

logger = logging.getLogger(__name__)

BASE_URL = "https://360synergytech.com"
CAREERS_URL = f"{BASE_URL}/careers"
REQUEST_TIMEOUT_SECONDS = 10

# Small Lahore software house, found via an outside tip and verified
# independently. Custom-built careers page (no third-party ATS vendor),
# server-rendered, fully permissive robots.txt. Each opening is a
# `.JobOpenings_card` with its own `/job/description/<id>/<slug>` page,
# which doubles as the apply page (the "Apply Now" button just links back
# to the same URL - the actual application form lives there). Within each
# card's tag row (employment type / location / compensation), the location
# tag is the only one with an SVG pin icon next to it - used to identify it
# reliably instead of assuming a fixed tag order. The card selector must
# match the trailing "__" after "card" - the card wraps its own nested
# "JobOpenings_cardRow__.../cardMain__.../cardAction__..." divs, which
# would otherwise also match a plain "contains JobOpenings_card" selector
# and produce duplicate rows for the same job.
HEADERS = {
    "User-Agent": "JoblessBot/0.1 (+https://github.com/jobless; job board aggregator for PK software jobs)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


@register
class ThreeSixtySynergyTechScraper(Scraper):
    company_name = "360 SynergyTech"

    def scrape(self) -> list[Job]:
        jobs: list[Job] = []

        response = requests.get(CAREERS_URL, headers=HEADERS, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "lxml")
        for card in soup.select('div[class*="JobOpenings_card__"]'):
            link_el = card.select_one('a[class*="JobOpenings_titleLink"]')
            if link_el is None or not link_el.get("href"):
                continue

            location = "Pakistan"
            for tag_el in card.select('span[class*="JobOpenings_tag"]'):
                if tag_el.find("svg") is not None:
                    location = tag_el.get_text(strip=True)
                    break

            jobs.append(
                Job(
                    title=link_el.get_text(strip=True),
                    company=self.company_name,
                    location=location,
                    apply_link=BASE_URL + link_el["href"],
                    date_scraped=date.today(),
                )
            )

        logger.info("scraped %d jobs from %s", len(jobs), self.company_name)
        return jobs
