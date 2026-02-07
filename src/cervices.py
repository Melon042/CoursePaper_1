import json
from src.utils import read_xlsx


def simple_search(query: str):
    """Простой поиск по Excel-файлу. Принимает строку для поиска, возвращает JSON-ответ со всеми транзакциями,
    содержащими запрос в описании или категории."""

    df = read_xlsx()
    query = query.lower()

    mask = (df["Описание"].str.lower().str.contains(query) | df["Категория"].str.lower().str.contains(query))

    searched_transactions = df[mask]

    result = searched_transactions.to_dict('records')

    return json.dumps(result, ensure_ascii=False)
