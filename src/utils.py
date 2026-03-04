import json
import logging
import os
import time
from datetime import datetime
from functools import wraps

import pandas as pd
import requests
from dotenv import load_dotenv

logger = logging.getLogger("utils_logger")
src_dir = os.path.dirname(os.path.abspath(__file__))
log_path = os.path.join(src_dir, "..", "logs", "utils.log")
file_handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")
file_formatter = logging.Formatter("%(asctime)s %(name)s %(levelname)s: %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)
logger.setLevel(logging.DEBUG)


def get_project_root():
    """Возвращает путь к корню проекта (от файлов из пакетов в корне)"""
    logger.debug("Вызов функции get_project_root.")

    try:
        current_file = os.path.abspath(__file__)
        package_dir = os.path.dirname(current_file)
        project_root = os.path.dirname(package_dir)

        logger.debug(f"Корень проекта определён: {project_root}.")
        return project_root
    except NameError:
        cwd = os.getcwd()
        logger.warning(f"__file__ недоступен, используем текущую директорию: {cwd}")
        return cwd


def read_xlsx():
    """Считывает данные из Excel файла, возвращает DataFrame"""
    logger.debug("Вызов функции read_xlsx.")

    try:
        root_path = get_project_root()
        file_path = os.path.join(root_path, "data", "operations.xlsx")
        df = pd.read_excel(file_path)

        logger.debug("Данные считаны, возвращён DataFrame.")
        return df
    except Exception as e:
        logger.error(f"Ошибка при чтении Excel-файла: {e}", exc_info=True)


def load_user_settings_json():
    """Выгружает данные из Json-файла 'user_settings.json'"""
    logger.debug("Вызов функции load_user_settings_json.")

    root_path = get_project_root()
    file_path = os.path.join(root_path, "user_settings.json")

    with open(file_path, "r", encoding="utf-8") as file:
        logger.debug("Пользовательские настройки выгружены из файла.")
        return json.load(file)


def save_report_to_file(func):
    """Декоратор, записывающий в JSON-файл результат функции, генерирующей отчет.
    Файлы сохраняются в папку 'reports' в корне проекта."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        logger.info(f"Вызов функции {func.__name__} с декоратором save_report_to_file.")

        result = func(*args, **kwargs)

        timestamp = datetime.now().strftime("%Y_%m_%d__%H_%M_%S")
        filename = f"report_{func.__name__}_{timestamp}.json"

        root_path = get_project_root()
        filepath = os.path.join(root_path, "reports", filename)

        result.to_json(filepath, orient="records", force_ascii=False)

        logger.info(f"Отчёт сохранён: {filepath}")

        return result

    return wrapper


def filter_transactions_by_date(df, datetime_str):
    """Функция фильтрует DataFrame по транзакциям с начала месяца по день запроса включительно"""
    logger.debug("Вызов функции filter_transactions_by_date.")
    dates_column = pd.to_datetime(df.iloc[:, 0], dayfirst=True)
    end_date = pd.to_datetime(datetime_str)
    start_date = end_date.replace(day=1, hour=0, minute=0, second=0)

    return df[dates_column.between(start_date, end_date)]


def define_day_time_to_greet(datetime_str: str):
    """Вспомогательная функция, принимающая на вход строку с датой и временем в формате #YYYY-MM-DD HH:MM:SS
    и возвращающая строку с соответствующим приветствием"""
    logger.debug("Вызов функции define_day_time_to_greet.")
    hour = int(datetime_str[11:13])

    if 0 <= hour < 6:
        return "Доброй ночи"
    elif 6 <= hour < 12:
        return "Доброе утро"
    elif 12 <= hour < 18:
        return "Добрый день"
    else:
        return "Добрый вечер"


def get_transactions_info_card_amount_cashback(df) -> list[dict]:
    """Вспомогательная функция, принимающая DataFrame и возвращающая список словарей
    с данными об операциях. (Номер карты, Сумма операции, Кэшбэк)"""
    logger.debug("Вызов функции get_transactions_info.")

    df_selected = df[["Номер карты", "Сумма операции", "Кэшбэк"]]
    result = df_selected.to_dict("records")

    return result


def get_top_transactions_info_date_amount_category_description(df) -> list[dict]:
    """Вспомогательная функция, принимающая DataFrame и возвращающая список словарей
    с данными о топ 5 операциях. (Дата операции, Сумма операции, Категория, Описание)"""
    logger.debug("Вызов функции get_top_transactions_info.")

    df_copy = df.copy()
    df_copy["Сумма операции (абсолютное значение)"] = df_copy["Сумма операции"].abs()

    top_5_transactions = df_copy.nlargest(5, "Сумма операции (абсолютное значение)")
    top_5_transactions_selected = top_5_transactions[["Дата операции", "Сумма операции", "Категория", "Описание"]]
    result = top_5_transactions_selected.to_dict("records")

    return result


def get_currency_rates():
    """Получает текущие курсы валют пользователя (из файла user_settings.json) через Exchange Rates Data API"""
    logger.debug("Вызов функции get_currency_rates.")

    load_dotenv()
    api_key = os.getenv("exchange_rates_data_api_key")

    user_currencies = load_user_settings_json()["user_currencies"]

    url = "https://api.apilayer.com/exchangerates_data/latest"
    params = {"symbols": ",".join(user_currencies), "base": "RUB"}
    headers = {"apikey": api_key}
    response = requests.get(url, params=params, headers=headers)
    data = response.json()

    return [{"currency": curr, "rate": round(1 / data["rates"][curr], 2)} for curr in user_currencies]


def get_stock_prices():
    """Получает текущие котировки акций пользователя (из файла user_settings.json) через Alpha Vantage API"""
    logger.debug("Вызов функции get_stock_prices.")

    load_dotenv()
    api_key = os.getenv("alphavantage_api_key")

    user_stocks = load_user_settings_json()["user_stocks"]
    url = "https://www.alphavantage.co/query"

    stock_prices = {}
    for stock in user_stocks:
        response = requests.get(url, params={"function": "GLOBAL_QUOTE", "symbol": stock, "apikey": api_key})
        data = response.json()
        stock_prices[stock] = round(float(data["Global Quote"]["05. price"]), 2)
        time.sleep(1)  # Бесплатный тариф Alphavantage позволяет делать не более 1 запроса в секунду (25 в день)

    return [{"stock": stock, "price": stock_prices[stock]} for stock in user_stocks]
