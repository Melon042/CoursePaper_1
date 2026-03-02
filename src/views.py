import json
from src.utils import read_xlsx, load_user_settings_json, filter_transactions_by_date, define_day_time_to_greet, \
    get_currency_rates, get_stock_prices, get_transactions_info, get_top_transactions_info
import logging


logger = logging.getLogger('views_logger')
file_handler = logging.FileHandler('logs/views.log', mode='w', encoding='utf-8')
file_formatter = logging.Formatter('%(asctime)s %(name)s %(levelname)s: %(message)s')
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)
logger.setLevel(logging.DEBUG)


def main_page(datetime_str: str):
    """Функция, принимающая на вход строку с датой и временем в формате
    #YYYY-MM-DD HH:MM:SS и возвращающая JSON-ответ с данными для главной страницы."""
    logger.info('Вызов функции main_page.')
    try:
        df = read_xlsx()
        df_filtered = filter_transactions_by_date(df, datetime_str)

        answer_dict = {
            "greeting": define_day_time_to_greet(datetime_str),
            "cards": get_transactions_info(df_filtered),
            "top_transactions": get_top_transactions_info(df_filtered),
            "currency_rates": get_currency_rates(),
            "stock_prices": get_stock_prices()
            }
        logger.info('Json-ответ успешно возвращён.')
        return json.dumps(answer_dict, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Что-то пошло не так: {e}", exc_info=True)
