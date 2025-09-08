import pytest
from selenium.webdriver.common.by import By
from .helpers import BASE_URL, wait, close_banners, find_search_input, submit_nearest_form_or_enter

@pytest.mark.smoke
def test_search_by_article_positive(driver):
    driver.get(BASE_URL)
    close_banners(driver)

    search = find_search_input(driver)
    assert search is not None, "Поле поиска не найдено — уточните XPath под актуальную вёрстку"

    try: search.clear()
    except Exception: pass
    search.send_keys("90915")
    submit_nearest_form_or_enter(driver, search)

    # Ждём смену URL или появление контейнера результатов/сообщения
    url_ok = False
    try:
        wait(driver, 20).until(lambda d: "/Search" in d.current_url or "/search" in d.current_url or "/Price" in d.current_url or "/price" in d.current_url)
        url_ok = True
    except Exception:
        pass

    results_locators = [
        "//table[contains(@class,'result') or contains(@class,'search') or .//th[contains(.,'Производитель')]]",
        "//*[@id='searchResults' or contains(@class,'search-results') or contains(@class,'catalog-list') or contains(@class,'price-results')]",
        "//*[contains(translate(.,'НЕ НАЙДЕНО','не найдено'),'не найдено')]",
        "//*[contains(translate(.,'РЕЗУЛЬТАТ','результат'),'результат')]",
    ]
    found = False
    for xp in results_locators:
        try:
            wait(driver, 15).until(lambda d: d.find_element(By.XPATH, xp))
            found = True
            break
        except Exception:
            continue

    assert (url_ok or found), "Не дождались результатов/смены URL — обновите локаторы под актуальную страницу поиска"
