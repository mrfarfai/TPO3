# Selenium WebDriver (замена Selenium RC) — Exist.ru

> Примечание: Selenium RC устарел и официально удалён. Для воспроизводимости
используйте Selenium WebDriver + pytest. Шаблоны можно записать в Selenium IDE
и экспортировать как WebDriver-тесты.

## Быстрый старт

```bash
python3 -m venv .venv
. .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -q --browser=chrome --html=report_chrome.html
pytest -q --browser=firefox --html=report_firefox.html
```