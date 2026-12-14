from datetime import date

from jobless.scrapers.three_sixty_synergytech import ThreeSixtySynergyTechScraper

CAREERS_HTML = """
<html><body>
<div class="JobOpenings_grid__DFD46">
<div class="JobOpenings_card__4_DKZ">
<div class="JobOpenings_cardRow__5vFfc">
<div class="JobOpenings_cardMain___1Nsk">
<h3 class="JobOpenings_title__1IDfz">
<a class="JobOpenings_titleLink__vdZEn" href="/job/description/13/software-engineering">Software Engineering</a>
</h3>
<div class="JobOpenings_tags__Ha6Xr">
<span class="JobOpenings_tag__DUvZ5">Full-time</span>
<span class="JobOpenings_tag__DUvZ5"><svg></svg>Lahore, Pakistan (Hybrid)</span>
<span class="JobOpenings_tag__DUvZ5">Negotiable</span>
</div>
</div>
<div class="JobOpenings_cardAction__P_4pR">
<a class="JobOpenings_applyBtn__zbYKS" href="/job/description/13/software-engineering">Apply Now</a>
</div>
</div>
</div>
</div>
</body></html>
"""


def test_scrape_does_not_duplicate_rows_from_nested_card_wrapper_divs(mocker):
    mock_get = mocker.patch(
        "jobless.scrapers.three_sixty_synergytech.requests.get",
        return_value=mocker.Mock(text=CAREERS_HTML, raise_for_status=lambda: None),
    )

    jobs = ThreeSixtySynergyTechScraper().scrape()

    assert mock_get.call_count == 1
    assert len(jobs) == 1

    job = jobs[0]
    assert job.title == "Software Engineering"
    assert job.company == "360 SynergyTech"
    assert job.location == "Lahore, Pakistan (Hybrid)"
    assert str(job.apply_link) == "https://360synergytech.com/job/description/13/software-engineering"
    assert job.date_scraped == date.today()


def test_scrape_returns_empty_list_when_no_cards(mocker):
    mocker.patch(
        "jobless.scrapers.three_sixty_synergytech.requests.get",
        return_value=mocker.Mock(text="<html><body></body></html>", raise_for_status=lambda: None),
    )

    jobs = ThreeSixtySynergyTechScraper().scrape()

    assert jobs == []
