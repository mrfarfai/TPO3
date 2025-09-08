import pytest
from selenium.webdriver.common.by import By
from .helpers import (
    BASE_URL, close_banners, find_search_input,
    submit_nearest_form_or_enter, wait_search_results, apply_any_filter
)

@pytest.mark.regression
def test_filters_apply(driver):
    driver.get(BASE_URL)
    close_banners(driver)

    search = find_search_input(driver); assert search is not None
    try: search.clear()
    except Exception: pass
    search.send_keys("90915")
    submit_nearest_form_or_enter(driver, search)

    assert wait_search_results(driver), "Не дождались ни одного результата после поиска"

    # «первый элемент» для staleness (если найдётся)
    first_item = None
    for xp in [
        "(//table//tr[td])[1]",
        "(//*[@id='searchResults']//*[self::li or self::article or self::div[contains(@class,'item')]])[1]",
        "((//*[contains(@class,'search-results') or contains(@class,'catalog-list')])//*[self::li or self::article or self::div[contains(@class,'item')]])[1]"
    ]:
        try:
            first_item = driver.find_element(By.XPATH, xp)
            break
        except Exception:
            continue

    assert apply_any_filter(driver, first_item), "Не удалось применить фильтр/вкладку — обновите локаторы"
