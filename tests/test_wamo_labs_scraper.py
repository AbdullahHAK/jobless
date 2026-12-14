from datetime import date

from jobless.scrapers.wamo_labs import WamoLabsScraper

CAREERS_HTML = """
<html><body>
<section>
<article>
<a href="/careers/senior-ai-ml-engineer">
<h3>Senior AI/ML Engineer</h3>
</a>
<p>We are looking for an AI/ML Engineer to work on LLM fine-tuning.</p>
<span>\U0001F4CD Lahore, Pakistan</span>
<span>2 openings</span>
<a href="/careers/senior-ai-ml-engineer" aria-label="Apply for Senior AI/ML Engineer">Apply</a>
</article>
<article>
<a href="/careers/business-development-executive">
<h3>Business Development Executive</h3>
</a>
<p>Lead generation and client outreach.</p>
<span>\U0001F4CD Lahore</span>
<span>3 openings</span>
<a href="/careers/business-development-executive" aria-label="Apply">Apply</a>
</article>
</section>
</body></html>
"""


def test_scrape_parses_job_cards_with_location_and_apply_link(mocker):
    mock_get = mocker.patch(
        "jobless.scrapers.wamo_labs.requests.get",
        return_value=mocker.Mock(text=CAREERS_HTML, raise_for_status=lambda: None),
    )

    jobs = WamoLabsScraper().scrape()

    assert mock_get.call_count == 1
    assert len(jobs) == 2

    first = jobs[0]
    assert first.title == "Senior AI/ML Engineer"
    assert first.company == "WAMO Labs"
    assert first.location == "Lahore, Pakistan"
    assert str(first.apply_link) == "https://www.wamolabs.com/careers/senior-ai-ml-engineer"
    assert first.date_scraped == date.today()

    second = jobs[1]
    assert second.title == "Business Development Executive"
    assert second.location == "Lahore"


def test_scrape_returns_empty_list_when_no_articles(mocker):
    mocker.patch(
        "jobless.scrapers.wamo_labs.requests.get",
        return_value=mocker.Mock(text="<html><body></body></html>", raise_for_status=lambda: None),
    )

    jobs = WamoLabsScraper().scrape()

    assert jobs == []
