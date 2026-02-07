import pandas as pd
from typing import Optional
from datetime import datetime

def spending_by_category(transactions: pd.DataFrame, category: str, date: Optional[str] = None) -> pd.DataFrame:
    """Функция возвращает траты по заданной категории за последние три месяца (от переданной даты)."""

    if date is None:
        end_date = datetime.now()
    else:
        end_date = pd.to_datetime(date)

    start_date = end_date - pd.DateOffset(months=3)
    date_column_formated = pd.to_datetime(transactions[transactions.columns[0]], dayfirst=True)
    date_mask = (date_column_formated >= start_date) & (date_column_formated <= end_date)

    transactions = transactions[date_mask]
    amount_column_float = pd.to_numeric(transactions['Сумма операции'])

    category_amount_mask = (transactions['Категория'] == category) & (amount_column_float < 0)
    result = transactions[category_amount_mask]

    return result
