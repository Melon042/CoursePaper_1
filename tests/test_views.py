import json

from src.views import main_page


def test_main_page_success():
    """Тест: main_page успешно возвращает JSON-строку со словарём с нужными данными"""

    result = main_page("2024-01-15 14:00:00")
    assert result is not None
    assert isinstance(result, str)

    parsed = json.loads(result)
    assert isinstance(parsed, dict)
    assert all(key in parsed for key in ["greeting", "cards", "top_transactions", "currency_rates", "stock_prices"])
