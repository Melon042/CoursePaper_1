import json
import pandas as pd
import logging


logger = logging.getLogger('cervices_logger')
file_handler = logging.FileHandler('logs/cervices.log', mode='w', encoding='utf-8')
file_formatter = logging.Formatter('%(asctime)s %(name)s %(levelname)s: %(message)s')
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)
logger.setLevel(logging.DEBUG)


def simple_search(query: str, list_of_dicts: list[dict]):
    """Простой поиск по списку словарей. Принимает строку для поиска и список словарей,
    возвращает JSON-ответ со всеми транзакциями, содержащими запрос в описании или категории."""
    logger.info('Вызов функции simple_search.')

    df = pd.DataFrame(list_of_dicts)
    query = query.lower()

    mask = (df["Описание"].str.lower().str.contains(query) | df["Категория"].str.lower().str.contains(query))

    searched_transactions = df[mask]

    result = searched_transactions.to_dict('records')
    logger.debug('Возвращён Json-ответ с искомыми транзакциями.')

    return json.dumps(result, ensure_ascii=False)
