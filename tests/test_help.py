import pytest
from .helpers import BASE_URL, close_banners, open_help_hub, click_help_link

@pytest.mark.regression
def test_help_pages_open(driver):
    driver.get(BASE_URL)
    close_banners(driver)

    assert open_help_hub(driver), "Не удалось открыть хаб «Помощь» (футер/прямой переход)"

    subsections = [
        (["Как оформить заказ"], ["Help/?Id=12", "Help/?id=12", "Help/?Id=57", "Help/?id=56"]),
        (["Как оплатить заказ", "Оплата заказа"], ["Help/?Id=16", "Help/?id=16", "Help/?Id=88", "Help/?Id=115"]),
        (["Доставка заказа", "Доставка"], ["Help/?Id=17", "Help/?id=17", "Help/?Id=87", "Help/?Id=116"]),
    ]
    for titles, hrefs in subsections:
        ok = click_help_link(driver, titles, hrefs)
        if not ok:
            pytest.fail(f"Не удалось открыть подраздел помощи '{'/'.join(titles)}' — обновите XPath/путь")
