from datetime import datetime

from src.cervices import simple_search
from src.reports import spending_by_category
from src.utils import read_xlsx
from src.views import main_page

if __name__ == "__main__":
    """Запуск всех главных функциональностей проекта."""
    df = read_xlsx()
    transactions = df.to_dict("records")

    main_data = main_page(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    search_result = simple_search("Супермаркеты", transactions)

    category_spending = spending_by_category(df, "Супермаркеты")

    print("\nДанные главной страницы:", main_data)
    print("\nПоиск:", search_result)
    print("\nТраты по категории:\n", category_spending)
