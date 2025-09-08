import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from .helpers import (
    BASE_URL, close_banners, find_search_input,
    submit_nearest_form_or_enter, wait_search_results, open_first_result_link
)

@pytest.mark.regression
def test_open_product_card(driver):
    driver.get(BASE_URL)
    close_banners(driver)

    search = find_search_input(driver); assert search is not None
    try: search.clear()
    except Exception: pass
    search.send_keys("90915")
    submit_nearest_form_or_enter(driver, search)

    assert wait_search_results(driver), "Не дождались результатов после поиска"
    assert open_first_result_link(driver), "Не удалось открыть карточку товара из результатов"

    checks = [
        "//*[contains(.,'В корзину') or contains(.,'Добавить в корзину')]",
        "//*[contains(translate(.,'АРТИКУЛ','артикул'),'артикул')]",
        "//*[contains(translate(.,'НАЛИЧИЕ','наличие'),'наличие')]",
        "//*[contains(translate(.,'ЦЕНА','цена'),'цена')]",
    ]
    ok = False
    for xp in checks:
        try:
            WebDriverWait(driver, 12).until(EC.presence_of_element_located((By.XPATH, xp)))
            ok = True
            break
        except TimeoutException:
            continue
    assert ok, "Ключевые элементы карточки не найдены"
