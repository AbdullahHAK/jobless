from datetime import date

from jobless.scrapers.devsspace import DevsSpaceScraper

CAREERS_HTML = """
<html><body>
<div class="career-lists">
<div class="career-box">
<span class="location">Lahore, Pakistan</span>
<h3><a href="https://hrm.devsspace.com/careers/9">Business Development Manager<!-- --> - <span>Sales</span></a></h3>
<p>Drive new business growth.</p>
</div>
<div class="career-box">
<span class="location">Lahore, Pakistan</span>
<h3><a href="https://hrm.devsspace.com/careers/8">Digital Marketing Specialist<!-- --> - <span>Marketing</span></a></h3>
<p>Plan and run our digital marketing campaigns.</p>
</div>
</div>
</body></html>
"""


def test_scrape_parses_job_cards_and_strips_department_suffix(mocker):
    mock_get = mocker.patch(
        "jobless.scrapers.devsspace.requests.get",
        return_value=mocker.Mock(text=CAREERS_HTML, raise_for_status=lambda: None),
    )

    jobs = DevsSpaceScraper().scrape()

    assert mock_get.call_count == 1
    assert len(jobs) == 2

    first = jobs[0]
    assert first.title == "Business Development Manager"
    assert first.company == "DevsSpace"
    assert first.location == "Lahore, Pakistan"
    assert str(first.apply_link) == "https://hrm.devsspace.com/careers/9"
    assert first.date_scraped == date.today()

    second = jobs[1]
    assert second.title == "Digital Marketing Specialist"
    assert str(second.apply_link) == "https://hrm.devsspace.com/careers/8"


def test_scrape_returns_empty_list_when_no_cards(mocker):
    mocker.patch(
        "jobless.scrapers.devsspace.requests.get",
        return_value=mocker.Mock(text="<html><body></body></html>", raise_for_status=lambda: None),
    )

    jobs = DevsSpaceScraper().scrape()

    assert jobs == []
