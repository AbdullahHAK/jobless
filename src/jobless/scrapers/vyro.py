import json
import logging
from datetime import date
from xml.etree import ElementTree

import requests
from bs4 import BeautifulSoup

from .base import Job, Scraper
from .registry import register

logger = logging.getLogger(__name__)

BASE_URL = "https://www.imagine.art"
SITEMAP_URL = f"{BASE_URL}/sitemap-core.xml"
REQUEST_TIMEOUT_SECONDS = 10

# Vyro AI is the company; ImagineArt is its flagship product and the brand
# its careers site is published under ("Careers at ImagineArt"), with a real
# Islamabad engineering office (NSTP) alongside its San Francisco HQ.
# robots.txt only disallows app/dashboard/editor paths, none of which
# overlap /careers, and the site's own sitemap-core.xml lists every live
# /careers/jobs/<slug> URL directly alongside blog/marketing pages. Each job
# page embeds a standard schema.org JobPosting in a
# <script type="application/ld+json"> tag - same pattern as ibex.py - with
# jobLocation.address.addressCountry used to keep only Pakistan-based roles,
# since the same board also carries San Francisco/India/Ukraine/USA
# postings. Role mix on the Islamabad side is mostly Sales/Marketing/
# Support with a handful of genuine engineering roles mixed in - the same
# "accept a less engineering-heavy board for a real, well-known company"
# tradeoff already made for Jazz/Zameen.com/foodpanda.
HEADERS = {
    "User-Agent": "JoblessBot/0.1 (+https://github.com/jobless; job board aggregator for PK software jobs)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}
SITEMAP_NAMESPACE = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def _job_posting(job_url: str) -> dict | None:
    try:
        response = requests.get(job_url, headers=HEADERS, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
    except requests.HTTPError:
        return None

    soup = BeautifulSoup(response.text, "lxml")
    script = soup.find("script", type="application/ld+json")
    if script is None or script.string is None:
        return None
    return json.loads(script.string)


@register
class VyroScraper(Scraper):
    company_name = "Vyro AI (ImagineArt)"

    def scrape(self) -> list[Job]:
        jobs: list[Job] = []

        response = requests.get(SITEMAP_URL, headers=HEADERS, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()

        root = ElementTree.fromstring(response.content)
        for loc_el in root.findall("sm:url/sm:loc", SITEMAP_NAMESPACE):
            url = loc_el.text or ""
            if "/careers/jobs/" not in url:
                continue

            posting = _job_posting(url)
            if posting is None:
                continue

            address = posting.get("jobLocation", {}).get("address", {})
            if address.get("addressCountry") != "Pakistan":
                continue

            jobs.append(
                Job(
                    title=posting["title"],
                    company=self.company_name,
                    location=address.get("addressLocality") or "Pakistan",
                    apply_link=posting.get("url", url),
                    date_scraped=date.today(),
                )
            )

        logger.info("scraped %d jobs from %s", len(jobs), self.company_name)
        return jobs
