import json

from src.services import simple_search


def test_simple_search_returns_json(sample_transactions_list):
    """Проверяет, что функция возвращает JSON-строку"""
    result = simple_search("Магнит", sample_transactions_list)
    result_parsed = json.loads(result)

    assert isinstance(result, str)
    assert isinstance(result_parsed, list)


def test_simple_search_by_description(sample_transactions_list):
    """Проверяет поиск по описанию и категории"""
    result_description = simple_search("Магнит", sample_transactions_list)
    parsed_description = json.loads(result_description)

    result_category = simple_search("Супермаркеты", sample_transactions_list)
    parsed_category = json.loads(result_category)

    assert len(parsed_description) == 1
    assert parsed_category[0]["Описание"] == "Магнит"
    assert len(parsed_category) == 2
    assert all(item["Категория"] == "Супермаркеты" for item in parsed_description)


def test_simple_search_case_insensitive(sample_transactions_list):
    """Проверяет регистронезависимый поиск"""
    result = simple_search("МаГнИт", sample_transactions_list)
    result_parsed = json.loads(result)

    assert result_parsed[0]["Описание"] == "Магнит"


def test_simple_search_no_results(sample_transactions_list):
    """Проверяет поиск без результатов"""
    result = simple_search("НесуществующийМагазин", sample_transactions_list)
    result_parsed = json.loads(result)
    assert len(result_parsed) == 0


def test_simple_search_partial_match(sample_transactions_list):
    """Проверяет поиск по частичному совпадению"""
    result = simple_search("Такси", sample_transactions_list)
    result_parsed = json.loads(result)
    assert len(result_parsed) == 2
    assert result_parsed[0]["Описание"] == "Яндекс Такси"
