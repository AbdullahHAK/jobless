from datetime import date

from jobless.scrapers.game_district import GameDistrictScraper

CAREERS_PAGE_HTML = """
<html><body>
<ul class="list-group">
  <li class="list-group-item">
    <h3 class="list-group-item-heading"><a href="https://gamedistrict.applytojob.com/apply/Y63IRKqA9W/QA-Engineer">QA Engineer</a></h3>
    <ul class="list-inline list-group-item-text">
      <li><i class="fa fa-map-marker"></i>Lahore, Punjab, Pakistan</li>
    </ul>
  </li>
  <li class="list-group-item">
    <h3 class="list-group-item-heading"><a href="https://gamedistrict.applytojob.com/apply/oOVBiMDgxi/ASO-Associate">ASO Associate (App Store Optimization)</a></h3>
    <ul class="list-inline list-group-item-text">
      <li><i class="fa fa-map-marker"></i>United States</li>
    </ul>
  </li>
  <li class="list-group-item">
    <h3 class="list-group-item-heading"><a href="https://gamedistrict.applytojob.com/apply/idM4x5aBQt/Senior-Data-Analyst">Senior Data Analyst</a></h3>
    <ul class="list-inline list-group-item-text">
      <li><i class="fa fa-map-marker"></i>Lahore, Pakistan</li>
    </ul>
  </li>
  <li class="list-group-item">
    <a href="https://gamedistrict.applytojob.com/apply/">View All Jobs</a>
  </li>
</ul>
</body></html>
"""


def test_scrape_excludes_non_pakistan_postings_and_stray_view_all_link(mocker):
    mock_get = mocker.patch("jobless.scrapers.game_district.requests.get")
    mock_get.return_value = mocker.Mock(text=CAREERS_PAGE_HTML, raise_for_status=lambda: None)

    jobs = GameDistrictScraper().scrape()

    assert mock_get.call_count == 1
    assert len(jobs) == 2  # the US-only ASO role and the "View All Jobs" link must both be excluded

    first = jobs[0]
    assert first.title == "QA Engineer"
    assert first.company == "Game District"
    assert first.location == "Lahore, Punjab, Pakistan"
    assert str(first.apply_link) == "https://gamedistrict.applytojob.com/apply/Y63IRKqA9W/QA-Engineer"
    assert first.date_scraped == date.today()

    second = jobs[1]
    assert second.title == "Senior Data Analyst"
    assert second.location == "Lahore, Pakistan"


def test_scrape_returns_empty_list_when_no_postings_present(mocker):
    mock_get = mocker.patch("jobless.scrapers.game_district.requests.get")
    mock_get.return_value = mocker.Mock(text="<html><body>No jobs here</body></html>", raise_for_status=lambda: None)

    jobs = GameDistrictScraper().scrape()

    assert jobs == []
