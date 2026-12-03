from datetime import date

import requests

from jobless.scrapers.vyro import VyroScraper

SITEMAP_XML = b"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
    <url><loc>https://www.imagine.art/careers</loc></url>
    <url><loc>https://www.imagine.art/careers/blogs/how-we-hire</loc></url>
    <url><loc>https://www.imagine.art/careers/jobs/senior-backend-engineer-islamabad</loc></url>
    <url><loc>https://www.imagine.art/careers/jobs/go-lang-developer-islamabad</loc></url>
    <url><loc>https://www.imagine.art/careers/jobs/student-ambassador-san-francisco</loc></url>
    <url><loc>https://www.imagine.art/careers/jobs/withdrawn-role-islamabad</loc></url>
</urlset>
"""

JOB_PAGES = {
    "https://www.imagine.art/careers/jobs/senior-backend-engineer-islamabad": (
        '<html><body><script type="application/ld+json">'
        '{"title": "Senior Backend Engineer", "jobLocation": '
        '{"address": {"addressCountry": "Pakistan", "addressLocality": "Islamabad"}}, '
        '"url": "https://www.imagine.art/careers/jobs/senior-backend-engineer-islamabad"}'
        "</script></body></html>"
    ),
    "https://www.imagine.art/careers/jobs/go-lang-developer-islamabad": (
        '<html><body><script type="application/ld+json">'
        '{"title": "Go Lang Developer", "jobLocation": '
        '{"address": {"addressCountry": "Pakistan", "addressLocality": "Islamabad"}}, '
        '"url": "https://www.imagine.art/careers/jobs/go-lang-developer-islamabad"}'
        "</script></body></html>"
    ),
    "https://www.imagine.art/careers/jobs/student-ambassador-san-francisco": (
        '<html><body><script type="application/ld+json">'
        '{"title": "Student Ambassador", "jobLocation": '
        '{"address": {"addressCountry": "United States", "addressLocality": "San Francisco"}}, '
        '"url": "https://www.imagine.art/careers/jobs/student-ambassador-san-francisco"}'
        "</script></body></html>"
    ),
}


def test_scrape_keeps_only_pakistan_jobs_and_skips_withdrawn_postings(mocker):
    def fake_get(url, **kwargs):
        if url.endswith("sitemap-core.xml"):
            return mocker.Mock(content=SITEMAP_XML, raise_for_status=lambda: None)
        if url in JOB_PAGES:
            return mocker.Mock(text=JOB_PAGES[url], raise_for_status=lambda: None)

        def _raise_gone():
            raise requests.HTTPError("410 Gone")

        return mocker.Mock(raise_for_status=_raise_gone)

    mock_get = mocker.patch("jobless.scrapers.vyro.requests.get", side_effect=fake_get)

    jobs = VyroScraper().scrape()

    # 1 sitemap fetch + 4 job detail fetches (the careers hub + blog page are never fetched)
    assert mock_get.call_count == 5
    assert len(jobs) == 2  # the San Francisco role and withdrawn posting must be excluded

    first = jobs[0]
    assert first.title == "Senior Backend Engineer"
    assert first.company == "Vyro AI (ImagineArt)"
    assert first.location == "Islamabad"
    assert (
        str(first.apply_link)
        == "https://www.imagine.art/careers/jobs/senior-backend-engineer-islamabad"
    )
    assert first.date_scraped == date.today()

    second = jobs[1]
    assert second.title == "Go Lang Developer"


def test_scrape_returns_empty_list_when_no_job_urls_in_sitemap(mocker):
    empty_sitemap = (
        b'<?xml version="1.0" encoding="UTF-8"?>'
        b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        b"<url><loc>https://www.imagine.art/careers</loc></url>"
        b"</urlset>"
    )
    mock_get = mocker.patch(
        "jobless.scrapers.vyro.requests.get",
        return_value=mocker.Mock(content=empty_sitemap, raise_for_status=lambda: None),
    )

    jobs = VyroScraper().scrape()

    assert mock_get.call_count == 1  # only the sitemap - no detail pages fetched
    assert jobs == []
