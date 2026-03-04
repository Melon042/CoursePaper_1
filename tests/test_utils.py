import pandas as pd
import pytest

from src.utils import define_day_time_to_greet, filter_transactions_by_date, get_transactions_info_card_amount_cashback


@pytest.mark.parametrize(
    "datetime_str, expected_greeting",
    [
        ("2024-01-15 03:00:00", "Доброй ночи"),
        ("2024-01-15 08:00:00", "Доброе утро"),
        ("2024-01-15 14:00:00", "Добрый день"),
        ("2024-01-15 20:00:00", "Добрый вечер"),
    ],
)
def test_define_day_time_to_greet(datetime_str, expected_greeting):
    """Параметризированный тест: приветствие в разное время суток"""
    result = define_day_time_to_greet(datetime_str)

    assert result == expected_greeting


def test_filter_transactions_by_date(sample_dataframe):
    """Тест: фильтрация транзакций по дате"""
    result = filter_transactions_by_date(sample_dataframe, "2024-01-30 23:59:59")

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 3


def test_get_transactions_info_card_amount_cashback(sample_dataframe):
    """Тест: получение информации о транзакциях"""
    result = get_transactions_info_card_amount_cashback(sample_dataframe)

    assert isinstance(result, list)
    assert len(result) == 5
    assert all(key in result[0] for key in ["Номер карты", "Сумма операции", "Кэшбэк"])
