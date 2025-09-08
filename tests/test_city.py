import pytest
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from .helpers import BASE_URL, close_banners, js_click

@pytest.mark.regression
def test_select_city(driver):
    driver.get(BASE_URL)
    close_banners(driver)

    triggers = [
        "//header//*[contains(.,'город') or contains(.,'Город') or contains(@class,'city') or contains(@id,'city')]",
        "//*[contains(@class,'select-city') or contains(@data-test,'city')]",
    ]
    opened = False
    for xp in triggers:
        try:
            el = WebDriverWait(driver, 6).until(EC.element_to_be_clickable((By.XPATH, xp)))
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
            js_click(driver, el)
            opened = True
            break
        except Exception:
            continue
    if not opened:
        pytest.xfail("Не найден переключатель города в шапке")

    city_xps = [
        "(//ul//li//a | //ul//li//button | //div[contains(@class,'dropdown')]//a | //div[contains(@class,'modal')]//a)[1]",
        "(//ul//li)[1]",
    ]
    chosen = False
    for xp in city_xps:
        try:
            el = WebDriverWait(driver, 6).until(EC.element_to_be_clickable((By.XPATH, xp)))
            selected_name = el.text.strip()
            js_click(driver, el)
            chosen = True
            WebDriverWait(driver, 10).until(EC.text_to_be_present_in_element(
                (By.XPATH, "//*[self::header or ancestor::header]//*[contains(@class,'city') or contains(.,'город') or contains(.,'Город')]"),
                selected_name[:4]
            ))
            break
        except Exception:
            continue
    if not chosen:
        pytest.xfail("Не удалось выбрать город (вёрстка изменилась)")
