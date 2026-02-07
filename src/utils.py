import pandas as pd
import json
import os
from datetime import datetime
from functools import wraps


def get_project_root():
    """Возвращает путь к корню проекта (от файлов из пакетов в корне)"""
    try:
        current_file = os.path.abspath(__file__)
        package_dir = os.path.dirname(current_file)
        project_root = os.path.dirname(package_dir)
        return project_root
    except NameError:
        return os.getcwd()


def read_xlsx():
    """Считывает данные из Excel файла, возвращает DataFrame"""
    root = get_project_root()
    file_path = os.path.join(root, "data", "operations.xlsx")
    df = pd.read_excel(file_path)
    return df


def load_user_settings_json():
    """Выгружает данные из Json-файла 'user_settings.json'"""
    root = get_project_root()
    file_path = os.path.join(root, 'user_settings.json')

    with open(file_path, 'r', encoding='utf-8') as file:
        return json.load(file)


def load_api_key_from_json(key):
    root = get_project_root()
    file_path = os.path.join(root, 'apikeys.json')

    with open(file_path, "r", encoding='utf-8') as file:
        all_keys = json.load(file)
        return all_keys[key]


def save_report_to_file(func):
    """Декоратор, записывающий в JSON-файл результат функции, генерирующей отчет.
    Файлы сохраняются в папку 'reports' в корне проекта."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)

        timestamp = datetime.now().strftime('%Y_%m_%d__%H_%M_%S')
        filename = f"report_{func.__name__}_{timestamp}.json"

        root = get_project_root()
        filepath = os.path.join(root, "reports", filename)

        result.to_json(filepath, orient='records', force_ascii=False)

        return result
    return wrapper
