import json
import logging
import os
from datetime import datetime
from typing import Optional

import pandas as pd

logger = logging.getLogger("reports_logger")
src_dir = os.path.dirname(os.path.abspath(__file__))
log_path = os.path.join(src_dir, "..", "logs", "reports.log")
file_handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")
file_formatter = logging.Formatter("%(asctime)s %(name)s %(levelname)s: %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)
logger.setLevel(logging.DEBUG)


def spending_by_category(transactions: pd.DataFrame, category: str, date: Optional[str] = None) -> str:
    """Функция возвращает Json-ответ с тратами по заданной категории за последние три месяца
    (от переданной даты или текущей)."""
    logger.info("Вызов функции spending_by_category.")

    if date is None:
        end_date = datetime.now()
    else:
        end_date = pd.to_datetime(date)

    start_date = end_date - pd.DateOffset(months=3)
    date_column_formated = pd.to_datetime(transactions[transactions.columns[0]], dayfirst=True)
    date_mask = (date_column_formated >= start_date) & (date_column_formated <= end_date)

    transactions = transactions[date_mask]
    amount_column_float = pd.to_numeric(transactions["Сумма операции"])

    category_amount_mask = (transactions["Категория"] == category) & (amount_column_float < 0)

    result_df = transactions[category_amount_mask]
    result_list_dict = result_df.to_dict("records")
    result_json = json.dumps(result_list_dict, ensure_ascii=False)

    logger.debug(f"Возвращён Json-ответ с тратами по категории {category} за последние три месяца от {end_date}.")

    return result_json
