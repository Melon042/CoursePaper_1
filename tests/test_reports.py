import json
from datetime import datetime
from unittest.mock import patch

import pytest

from src.reports import spending_by_category


def test_spending_by_category_returns_json(sample_dataframe):
    """Проверяет, что функция возвращает JSON-строку"""
    result = spending_by_category(sample_dataframe, "Супермаркеты")
    result_parsed = json.loads(result)

    assert isinstance(result, str)
    assert isinstance(result_parsed, list)


def test_spending_by_category_filter_by_category(sample_dataframe):
    """Проверяет фильтрацию по категории"""
    result = spending_by_category(sample_dataframe, "Супермаркеты")
    result_parsed = json.loads(result)

    assert all(item["Категория"] == "Супермаркеты" for item in result_parsed)


def test_spending_by_category_only_negative_amounts(sample_dataframe):
    """Проверяет, что возвращаются только траты (отрицательные суммы)"""
    result = spending_by_category(sample_dataframe, "Супермаркеты")
    result_parsed = json.loads(result)

    assert all(item["Сумма операции"] < 0 for item in result_parsed)


def test_spending_by_category_empty_result(sample_dataframe):
    """Проверяет пустой результат для несуществующей категории"""
    result = spending_by_category(sample_dataframe, "НесуществующаяКатегория")
    result_parsed = json.loads(result)

    assert len(result_parsed) == 0


@patch("src.reports.datetime")
def test_spending_by_category_uses_current_date_when_none(mock_datetime, sample_dataframe):
    """Проверяет использование текущей даты когда date=None"""
    mock_now = datetime(2024, 1, 20)
    mock_datetime.now.return_value = mock_now

    result = spending_by_category(sample_dataframe, "Супермаркеты", date=None)
    result_parsed = json.loads(result)

    assert isinstance(result_parsed, list)


def test_spending_by_category_filter_by_custom_date(sample_dataframe):
    """Проверяет фильтрацию по переданной дате"""
    result = spending_by_category(sample_dataframe, "Транспорт", date="2024-01-17")
    result_parsed = json.loads(result)

    assert len(result_parsed) == 1


@pytest.mark.parametrize("category", ["Супермаркеты", "Рестораны", "Транспорт", "Топливо"])
def test_spending_by_category_various_categories(sample_dataframe, category):
    """Параметризированный тест для различных категорий"""
    result = spending_by_category(sample_dataframe, category)
    result_parsed = json.loads(result)

    assert isinstance(result_parsed, list)
    for item in result_parsed:
        assert item["Категория"] == category
