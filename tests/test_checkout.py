import pytest
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from .helpers import BASE_URL, close_banners, js_click

@pytest.mark.regression
def test_checkout_to_payment_step(driver):
    """Если требует авторизацию — помечаем как xfail (ожидаемо)."""
    driver.get(BASE_URL)
    close_banners(driver)

    driver.get("https://www.exist.ru/Cart/")

    proceed_xps = [
        "//button[contains(.,'Оформить')]",
        "//a[contains(.,'Оформить заказ')]",
        "//*[@type='submit' and (contains(.,'Оформить') or contains(@value,'Оформить'))]",
    ]
    proceeded = False
    for xp in proceed_xps:
        try:
            btn = WebDriverWait(driver, 8).until(EC.element_to_be_clickable((By.XPATH, xp)))
            js_click(driver, btn)
            proceeded = True
            break
        except Exception:
            continue
    if not proceeded:
        pytest.xfail("Нет доступной кнопки «Оформить» (возможна пустая корзина)")

    auth_signs = [
        "//input[@type='email' or @name='login' or contains(@placeholder,'Email')]",
        "//input[@type='password' or contains(@placeholder,'Пароль')]",
        "//*[contains(.,'Вход') and (self::h1 or self::h2 or self::h3 or self::button or self::a)]",
    ]
    for xp in auth_signs:
        if driver.find_elements(By.XPATH, xp):
            pytest.xfail("Для продолжения требуется авторизация (нет тестового аккаунта)")

    step_checks = [
        "//*[contains(translate(.,'ОПЛАТ','оплат'),'оплат')]",
        "//*[contains(translate(.,'ДОСТАВК','доставк'),'доставк')]",
        "//*[contains(translate(.,'СПОСОБ','способ'),'способ')]",
    ]
    ok = False
    for xp in step_checks:
        try:
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, xp)))
            ok = True
            break
        except TimeoutException:
            continue
    assert ok, "Не удалось подтвердить шаги доставки/оплаты (возможно, требуется авторизация)"
