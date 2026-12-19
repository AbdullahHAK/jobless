from datetime import date

from jobless.scrapers.flipdish import FlipdishScraper

JOBS_PAYLOAD = {
    "jobs": [
        {
            "title": "Your next opportunity at Flipdish \u2013 Pakistan Talent Community \u2b50",
            "location": {"name": "Pakistan Talent Pool"},
            "absolute_url": "https://job-boards.eu.greenhouse.io/flipdish/jobs/4912904101",
        },
        {
            "title": "Commercial Systems Engineer",
            "location": {"name": "Pakistan - Karachi Hub (Onsite)"},
            "absolute_url": "https://job-boards.eu.greenhouse.io/flipdish/jobs/4988159101",
        },
        {
            "title": "AI Performance Marketing & Automation Manager",
            "location": {"name": "Ireland - Dublin Hub (Hybrid)"},
            "absolute_url": "https://job-boards.eu.greenhouse.io/flipdish/jobs/5011114101",
        },
    ]
}


def test_scrape_excludes_catch_all_and_non_pakistan_postings(mocker):
    mock_get = mocker.patch("jobless.scrapers.flipdish.requests.get")
    mock_get.return_value = mocker.Mock(json=lambda: JOBS_PAYLOAD, raise_for_status=lambda: None)

    jobs = FlipdishScraper().scrape()

    assert mock_get.call_count == 1
    assert len(jobs) == 1  # the talent-community catch-all and the Ireland posting must both be excluded

    first = jobs[0]
    assert first.title == "Commercial Systems Engineer"
    assert first.company == "Flipdish"
    assert first.location == "Pakistan - Karachi Hub (Onsite)"
    assert str(first.apply_link) == "https://job-boards.eu.greenhouse.io/flipdish/jobs/4988159101"
    assert first.date_scraped == date.today()


def test_scrape_returns_empty_list_when_no_jobs(mocker):
    mock_get = mocker.patch("jobless.scrapers.flipdish.requests.get")
    mock_get.return_value = mocker.Mock(json=lambda: {"jobs": []}, raise_for_status=lambda: None)

    jobs = FlipdishScraper().scrape()

    assert jobs == []
