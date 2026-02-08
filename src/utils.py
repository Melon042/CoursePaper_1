import pandas as pd
import json
import os
from datetime import datetime
from functools import wraps
import logging


logger = logging.getLogger('utils_logger')
file_handler = logging.FileHandler('logs/utils.log', mode='w', encoding='utf-8')
file_formatter = logging.Formatter('%(asctime)s %(name)s %(levelname)s: %(message)s')
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)
logger.setLevel(logging.DEBUG)


def get_project_root():
    """Возвращает путь к корню проекта (от файлов из пакетов в корне)"""
    logger.debug('Вызов функции get_project_root.')

    try:
        current_file = os.path.abspath(__file__)
        package_dir = os.path.dirname(current_file)
        project_root = os.path.dirname(package_dir)

        logger.debug(f'Корень проекта определён: {project_root}.')
        return project_root
    except NameError:
        cwd = os.getcwd()
        logger.warning(f"__file__ недоступен, используем текущую директорию: {cwd}")
        return cwd


def read_xlsx():
    """Считывает данные из Excel файла, возвращает DataFrame"""
    logger.debug('Вызов функции read_xlsx.')

    try:
        root = get_project_root()
        file_path = os.path.join(root, "data", "operations.xlsx")
        df = pd.read_excel(file_path)

        logger.debug('Данные считаны, возвращён DataFrame.')
        return df
    except Exception as e:
        logger.error(f"Ошибка при чтении Excel-файла: {e}", exc_info=True)


def load_user_settings_json():
    """Выгружает данные из Json-файла 'user_settings.json'"""
    logger.debug('Вызов функции load_user_settings_json.')

    root = get_project_root()
    file_path = os.path.join(root, 'user_settings.json')

    with open(file_path, 'r', encoding='utf-8') as file:
        logger.debug('Пользовательские настройки выгружены из файла.')
        return json.load(file)


def save_report_to_file(func):
    """Декоратор, записывающий в JSON-файл результат функции, генерирующей отчет.
    Файлы сохраняются в папку 'reports' в корне проекта."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        logger.info(f'Вызов функции {func.__name__} с декоратором save_report_to_file.')

        result = func(*args, **kwargs)

        timestamp = datetime.now().strftime('%Y_%m_%d__%H_%M_%S')
        filename = f"report_{func.__name__}_{timestamp}.json"

        root = get_project_root()
        filepath = os.path.join(root, "reports", filename)

        result.to_json(filepath, orient='records', force_ascii=False)

        logger.info(f"Отчёт сохранён: {filepath}")

        return result
    return wrapper
