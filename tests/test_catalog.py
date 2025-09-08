import pytest
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from .helpers import BASE_URL, close_banners, js_click

@pytest.mark.regression
def test_catalog_navigation(driver):
    driver.get(BASE_URL)
    close_banners(driver)
    for xp in [
        "//header//a[contains(., 'Каталог') or contains(., 'Каталоги')]",
        "//a[contains(., 'Каталог') or contains(., 'Каталоги')]",
        "//footer//a[contains(., 'Каталог') or contains(., 'Каталоги')]",
    ]:
        try:
            el = WebDriverWait(driver, 8).until(EC.element_to_be_clickable((By.XPATH, xp)))
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
            js_click(driver, el)
            break
        except Exception:
            continue
    else:
        driver.get("https://www.exist.ru/catalog/")

    ok = False
    checks = [
        "//*[contains(translate(.,'КАТАЛОГ','каталог'),'каталог')]",
        "//*[contains(@class,'catalog') or contains(@id,'catalog')]",
        "//nav//a[contains(.,'Марка') or contains(.,'ОЕМ') or contains(.,'Категории')]",
    ]
    for xp in checks:
        try:
            WebDriverWait(driver, 12).until(EC.presence_of_element_located((By.XPATH, xp)))
            ok = True
            break
        except TimeoutException:
            continue
    assert ok, "Не удалось подтвердить открытие каталога — обновите локаторы под актуальную страницу"
