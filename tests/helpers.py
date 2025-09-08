import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import InvalidSessionIdException, WebDriverException

BASE_URL = "https://www.exist.ru/"

def wait(driver, seconds=25):
    return WebDriverWait(driver, seconds)

def js_click(driver, element):
    driver.execute_script("arguments[0].click();", element)

def close_banners(driver):
    """Закрыть куки/регион/рекламу (best-effort)."""
    candidates = [
        # куки / согласия
        "//button[contains(., 'Соглас') or contains(., 'Принять') or contains(., 'OK') or contains(., 'ОК')]",
        "//a[contains(., 'Соглас') or contains(., 'Принять') or contains(., 'OK') or contains(., 'ОК')]",
        # крестики модалок
        "//button[contains(@class,'close') or contains(@aria-label,'закрыть') or contains(@aria-label,'close')]",
        "//div[contains(@class,'modal') or contains(@class,'popup')]//button[.//span[text()='×'] or text()='×']",
        # диалог города/подсказки
        "//*[contains(.,'Ваш город')]/following::button[1]",
        "//*[contains(@class,'cookie')]//button[contains(.,'Принять') or contains(.,'Agree') or contains(.,'ОК')]",
    ]
    for xp in candidates:
        try:
            el = wait(driver, 2).until(EC.element_to_be_clickable((By.XPATH, xp)))
            js_click(driver, el)
            time.sleep(0.2)
        except Exception:
            pass

def find_search_input(driver):
    xps = [
        "//*[@role='search']//input[@type='search' or @type='text']",
        "//input[@type='search']",
        "//input[( @type='text' or @type='search') and (contains(translate(@placeholder,'ПОИСКАРТИКУЛНОМЕРДЕТАЛИКОД','поискартикулномердеталикод')) or contains(translate(@aria-label,'ПОИСКАРТИКУЛНОМЕРДЕТАЛИКОД','поискартикулномердеталикод')))]",
        "//input[( @type='text' or @type='search') and (contains(translate(@name,'SEARCHПОИСК','searchпоиск')) or contains(translate(@id,'SEARCHПОИСК','searchпоиск')))]",
        "(//header//input[@type='text' or @type='search'])[1]",
    ]
    for xp in xps:
        try:
            el = wait(driver, 6).until(EC.presence_of_element_located((By.XPATH, xp)))
            if el.is_displayed():
                return el
        except Exception:
            continue
    try:
        el = driver.execute_script("""
            const c = Array.from(document.querySelectorAll('input[type=search], input[type=text]'));
            return c.find(e => e && e.offsetParent !== null);
        """)
        if el:
            return el
    except Exception:
        pass
    return None

def submit_nearest_form_or_enter(driver, input_el):
    """Пробуем сабмитить через Enter, кнопку и ближайшую форму (JS)."""
    try:
        input_el.send_keys(Keys.ENTER)
        return True
    except Exception:
        pass
    try:
        btn = driver.find_element(By.XPATH, "//button[@type='submit' or contains(., 'Поиск')]")
        js_click(driver, btn)
        return True
    except Exception:
        pass
    try:
        driver.execute_script("""
            const el = arguments[0];
            let f = el.closest('form');
            if (f) f.submit();
        """, input_el)
        return True
    except Exception:
        return False

def safe_get(driver, url):
    """Первый заход на страницу с защитой от 'renderer disconnected'."""
    try:
        driver.get(url)
        return
    except InvalidSessionIdException:
        pytest.skip("Сессия Chrome отвалилась на старте (renderer disconnected). Запусти с --headless.")
    except WebDriverException as e:
        msg = str(e).lower()
        if "renderer" in msg or "disconnected" in msg:
            pytest.skip("Chrome renderer disconnected — запусти с --headless.")
        raise

def click_help_link(driver, title_variants, href_contains_variants=None):
    """Кликает ссылку внутри текущей страницы (или футера) по тексту или фрагменту href."""
    href_contains_variants = href_contains_variants or []
    xps = []
    for t in title_variants:
        xps.append(f"//footer//a[contains(., '{t}')]")
    for t in title_variants:
        xps.append(f"//a[contains(., '{t}')]")
    for h in href_contains_variants:
        xps.append(f"//a[contains(@href, '{h}')]")
    for xp in xps:
        try:
            el = wait(driver, 8).until(EC.presence_of_element_located((By.XPATH, xp)))
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
            try:
                wait(driver, 4).until(EC.element_to_be_clickable((By.XPATH, xp))).click()
            except Exception:
                js_click(driver, el)
            wait(driver, 10).until(EC.presence_of_element_located((By.XPATH, "//body")))
            return True
        except Exception:
            continue
    return False

def open_help_hub(driver):
    """Открыть страницу-хаб «Помощь» (через футер или прямым URL)."""
    for xp in ["//footer//a[contains(., 'Помощь')]", "//a[contains(., 'Помощь')]"]:
        try:
            el = wait(driver, 6).until(EC.presence_of_element_located((By.XPATH, xp)))
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
            try:
                wait(driver, 3).until(EC.element_to_be_clickable((By.XPATH, xp))).click()
            except Exception:
                js_click(driver, el)
            wait(driver, 10).until(lambda d: "/help" in d.current_url.lower() or "Help/Default.aspx" in d.current_url)
            return True
        except Exception:
            continue
    try:
        driver.get("https://www.exist.ru/help/")
        wait(driver, 10).until(lambda d: "/help" in d.current_url.lower() or "Help/Default.aspx" in d.current_url)
        return True
    except Exception:
        return False

def wait_search_results(driver):
    """
    Универсально ждём, что на странице появились видимые элементы выдачи.
    """
    close_banners(driver)
    driver.execute_script("window.scrollTo(0,0);")
    candidates = [
        "//a[contains(@href,'/Price') or contains(@href,'/price') or contains(@href,'/Part') or contains(@href,'/product')]",
        "//*[@id='searchResults']//a",
        "//*[contains(@class,'search-results') or contains(@class,'catalog-list') or contains(@class,'result')]//a",
        "//table//tr[td]//a"
    ]
    for _ in range(3):
        for xp in candidates:
            try:
                el = wait(driver, 20).until(EC.presence_of_element_located((By.XPATH, xp)))
                if el.is_displayed():
                    return True
            except Exception:
                pass
        driver.execute_script("window.scrollBy(0, Math.max(300, window.innerHeight/2));")
        time.sleep(0.5)
        close_banners(driver)
    return False

def open_first_result_link(driver):
    """
    Открываем первый результат. Если обычный клик не проходит — делаем переход через JS.
    """
    link_xps = [
        "(//a[contains(@href,'/Price') or contains(@href,'/price') or contains(@href,'/Part') or contains(@href,'/product')])[1]",
        "(//*[@id='searchResults']//a)[1]",
        "(//*[contains(@class,'search-results') or contains(@class,'catalog-list') or contains(@class,'result')]//a)[1]",
        "(//table//tr[td]//a)[1]"
    ]
    for xp in link_xps:
        try:
            a = wait(driver, 10).until(EC.presence_of_element_located((By.XPATH, xp)))
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", a)
            try:
                wait(driver, 4).until(EC.element_to_be_clickable((By.XPATH, xp))).click()
            except Exception:
                driver.execute_script("window.location = arguments[0].href;", a)
            wait(driver, 10).until(EC.presence_of_element_located((By.XPATH, "//body")))
            return True
        except Exception:
            continue
    return False

def apply_any_filter(driver, first_item=None):
    """
    Пытаемся применить ЛЮБОЙ фильтр:
      1) чекбокс в сайдбаре;
      2) вкладки/ссылки («Оригинальные», «Аналоги», «В наличии», ...).
    Успех: staleness первого элемента ИЛИ смена URL ИЛИ появление чипа/метки.
    """
    url_before = driver.current_url

    # 1) чекбоксы
    checkbox_xps = [
        "//aside//input[@type='checkbox' and not(@disabled)]",
        "//*[contains(@class,'filters') or contains(@id,'filters')]//input[@type='checkbox']",
        "//label[.//input[@type='checkbox']]",
    ]
    clicked = False
    for xp in checkbox_xps:
        try:
            el = wait(driver, 10).until(EC.presence_of_element_located((By.XPATH, xp)))
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
            try:
                wait(driver, 4).until(EC.element_to_be_clickable((By.XPATH, xp))).click()
            except Exception:
                js_click(driver, el)
            clicked = True
            break
        except Exception:
            continue

    # 2) вкладки/ссылки (fallback)
    if not clicked:
        tab_texts = ["Оригинальные", "Аналоги", "В наличии", "С доставкой", "По акции", "Акции", "Оригинал"]
        for t in tab_texts:
            for xp in [
                f"//a[contains(.,'{t}')]",
                f"//button[contains(.,'{t}')]",
                f"//*[contains(@class,'tab') and contains(.,'{t}')]",
            ]:
                try:
                    el = wait(driver, 6).until(EC.presence_of_element_located((By.XPATH, xp)))
                    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
                    try:
                        wait(driver, 3).until(EC.element_to_be_clickable((By.XPATH, xp))).click()
                    except Exception:
                        js_click(driver, el)
                    clicked = True
                    break
                except Exception:
                    continue
            if clicked:
                break

    if not clicked:
        return False

    # Ждём обновления
    updated = False
    try:
        if first_item:
            wait(driver, 10).until(EC.staleness_of(first_item))
            updated = True
    except Exception:
        pass
    if not updated:
        try:
            wait(driver, 10).until(lambda d: d.current_url != url_before)
            updated = True
        except Exception:
            pass
    if not updated:
        try:
            wait(driver, 10).until(EC.presence_of_element_located((By.XPATH, "//*[contains(@class,'chip') or contains(@class,'active-filter') or contains(.,'Фильтр')]")))
            updated = True
        except Exception:
            pass

    return updated
