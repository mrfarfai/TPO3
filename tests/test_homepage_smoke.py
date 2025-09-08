import pytest
from .helpers import BASE_URL, wait, close_banners

@pytest.mark.smoke
def test_open_homepage(driver):
    driver.get(BASE_URL)
    wait(driver).until(lambda d: d.find_element("xpath","//body"))
    close_banners(driver)
    assert "exist" in driver.current_url.lower()
