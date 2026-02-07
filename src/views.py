import json
from src.utils import read_xlsx, load_user_settings_json, load_api_key_from_json
import requests
import time
import pandas as pd


def main_page(datetime_str: str):
    """Функция, принимающая на вход строку с датой и временем в формате
    #YYYY-MM-DD HH:MM:SS и возвращающая JSON-ответ с данными для главной страницы."""
    df = read_xlsx()
    df_filtered = filter_transactions_by_date(df, datetime_str)

    answer_dict = {
        "greeting": define_day_time_to_greet(datetime_str),
        "cards": get_transactions_info(df_filtered),
        "top_transactions": get_top_transactions_info(df_filtered),
        "currency_rates": get_currency_rates(),
        "stock_prices": get_stock_prices()
        }

    return json.dumps(answer_dict, ensure_ascii=False)


def filter_transactions_by_date(df, datetime_str):
    """Функция фильтрует DataFrame по транзакциям с начала месяца по день запроса включительно"""
    dates_column = pd.to_datetime(df.iloc[:, 0], dayfirst=True)
    end_date = pd.to_datetime(datetime_str)
    start_date = end_date.replace(day=1, hour=0, minute=0, second=0)

    return df[dates_column.between(start_date, end_date)]


def define_day_time_to_greet(datetime_str: str):
    """Вспомогательная функция, принимающая на вход строку с датой и временем в формате #YYYY-MM-DD HH:MM:SS
    и возвращающая строку с соответствующим приветствием"""
    hour = int(datetime_str[11:13])

    if 0 <= hour < 6:
        return "Доброй ночи"
    elif 6 <= hour < 12:
        return "Доброе утро"
    elif 12 <= hour < 18:
        return "Добрый день"
    else:
        return "Добрый вечер"


def get_transactions_info(df) -> list[dict]:
    """Вспомогательная функция, принимающая отфильтрованный DataFrame и возвращающая список словарей
    с данными об операциях"""

    df_selected = df[['Номер карты', 'Сумма операции', 'Кэшбэк']]
    result = df_selected.to_dict('records')

    return result


def get_top_transactions_info(df) -> list[dict]:
    """Вспомогательная функция, принимающая DataFrame и возвращающая список словарей
    с данными о топ 5 операциях"""

    top_5_transactions = df.nlargest(5, df['Сумма операции'].abs())
    top_5_transactions_selected = top_5_transactions[['Дата операции', 'Сумма операции', 'Категория', 'Описание']]
    result = top_5_transactions_selected.to_dict('records')

    return result


def get_currency_rates():

    user_currencies = load_user_settings_json()["user_currencies"]
    api_key = load_api_key_from_json("exchange_rates_data_api_key")

    url = "https://api.apilayer.com/exchangerates_data/latest"
    params = {'symbols': ','.join(user_currencies), 'base': 'RUB'}
    headers = {'apikey': api_key}
    response = requests.get(url, params=params, headers=headers)
    data = response.json()

    return [{'currency': curr, 'rate': round(1 / data['rates'][curr], 2)} for curr in user_currencies]


def get_stock_prices():

    user_stocks = load_user_settings_json()["user_stocks"]
    api_key = load_api_key_from_json("alphavantage_api_key")
    url = "https://www.alphavantage.co/query"

    stock_prices = {}
    for stock in user_stocks:
        response = requests.get(url, params={'function': 'GLOBAL_QUOTE', 'symbol': stock, 'apikey': api_key})
        data = response.json()
        stock_prices[stock] = round(float(data['Global Quote']['05. price']), 2)
        time.sleep(1) #Бесплатный тариф Alphavantage позволяет делать не более 1 запроса в секунду (25 в день)

    return [{'stock': stock, 'price': stock_prices[stock]} for stock in user_stocks]
