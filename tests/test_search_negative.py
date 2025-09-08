import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from .helpers import BASE_URL, close_banners, find_search_input, submit_nearest_form_or_enter, wait

@pytest.mark.regression
def test_search_by_article_negative(driver):
    driver.get(BASE_URL)
    close_banners(driver)

    search = find_search_input(driver); assert search is not None
    bad = "ZZZ-NO-PART-000"
    try: search.clear()
    except Exception: pass
    search.send_keys(bad)
    submit_nearest_form_or_enter(driver, search)

    not_found_locators = [
        "//*[contains(translate(.,'НЕ НАЙДЕНО','не найдено'),'не найдено')]",
        "//*[contains(.,'ничего не найдено')]",
        "//*[@id='searchResults' and not(.//tr | .//li)]",
    ]
    seen = False
    for xp in not_found_locators:
        try:
            WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.XPATH, xp)))
            seen = True
            break
        except TimeoutException:
            continue

    rows = driver.find_elements(By.XPATH, "//table//tr[td] | //ul[contains(@class,'results')]//li")
    assert seen or len(rows) == 0, "Ожидалось сообщение об отсутствии результатов или пустая выдача"
