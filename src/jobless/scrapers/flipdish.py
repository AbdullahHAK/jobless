import logging
from datetime import date

import requests

from .base import Job, Scraper
from .registry import register

logger = logging.getLogger(__name__)

JOBS_API_URL = "https://boards-api.greenhouse.io/v1/boards/flipdish/jobs"
REQUEST_TIMEOUT_SECONDS = 10

# Same public Greenhouse API pattern already used for Careem/Motive - no
# auth needed, robots.txt only disallows /embed/. Flipdish is an Irish
# restaurant-ordering SaaS company with a real Karachi operations hub; its
# board is served from the newer job-boards.eu.greenhouse.io frontend, but
# the classic boards-api.greenhouse.io data API still returns the exact
# same postings (confirmed live), so no EU-specific endpoint is needed.
# Flipdish hires globally, so postings are kept only when "Pakistan"
# appears in the location string. Each region also carries a recurring
# "Your next opportunity at Flipdish - <Country> Talent Community" generic
# catch-all posting (same pattern as Motive's "Interested in joining our
# team?" and Genetech's "Other Positions") - excluded by title substring.
HEADERS = {
    "User-Agent": "JoblessBot/0.1 (+https://github.com/jobless; job board aggregator for PK software jobs)",
    "Accept": "application/json",
}
CATCH_ALL_TITLE_MARKER = "Talent Community"


@register
class FlipdishScraper(Scraper):
    company_name = "Flipdish"

    def scrape(self) -> list[Job]:
        response = requests.get(JOBS_API_URL, headers=HEADERS, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
        payload = response.json()

        jobs: list[Job] = []
        for item in payload.get("jobs", []):
            title = item["title"].strip()
            if CATCH_ALL_TITLE_MARKER in title:
                continue

            location = (item.get("location") or {}).get("name") or ""
            if "Pakistan" not in location:
                continue

            jobs.append(
                Job(
                    title=title,
                    company=self.company_name,
                    location=location,
                    apply_link=item["absolute_url"],
                    date_scraped=date.today(),
                )
            )

        logger.info("scraped %d jobs from %s", len(jobs), self.company_name)
        return jobs
