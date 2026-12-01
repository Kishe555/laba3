from datetime import datetime

from src.catalog import Catalog
from src.errors import ItemNotFoundError
from src.models import Detail


def main():
    catalog = Catalog()

    detail = Detail(
        id="001",
        name="Лопатка турбины",
        category="Детали двигателя",
        date=datetime(2024, 5, 10),
        weight=0.45,
        manufacturer="МАИ")

    catalog.add(detail)

    print("КАТАЛОГ ДЕТАЛЕЙ")
    print("Количество деталей:", len(catalog))
    for item in catalog:
        print(item.id, item.name, item.weight, item.manufacturer)


    print("\nПоиск по ID:")
    item_id = input("Введите ID детали: ").strip()
    try:
        found = catalog.get(item_id)
        print("Найдена деталь:", found.name)
        print("Вес:", found.weight)
        print("Производитель:", found.manufacturer)
    except ItemNotFoundError:
        print("Detail with this ID is not found :(")


    print("\nПоиск по категории:")
    category = input("Введите категорию: ").strip()
    try:
        found = catalog.find_by_category(category)
        if not found:
            raise ItemNotFoundError("Details in this category is not found")
        for item in found:
            print(item.id, item.name, item.weight, item.manufacturer)
    except ItemNotFoundError:
        print("Detail with this category is not found :(")

    print("\nПоиск по названию:")
    query = input("Введите название детали: ").strip()
    try:
        found = catalog.find_by_name(query)

        print("Найдена деталь:", found.name)
        print("ID:", found.id)
        print("Вес:", found.weight)
        print("Производитель:", found.manufacturer)
    except ItemNotFoundError:
        print("Detail is not found")

    print("\nСохранение каталога:")
    catalog.save("details.json")
    print("Каталог сохранён в details.json")


    print("\nЗагрузка каталога:")
    loaded_catalog = Catalog()
    loaded_catalog.load("details.json")
    print("Загружено деталей:", len(loaded_catalog))
    for item in loaded_catalog:
        print(item.id, item.name, item.date, item.weight, item.manufacturer)


    print("\nДобавление детали:")
    name = input("Введите название новой детали: ").strip()
    user_id = input().strip()
    category = input().strip()
    date = input("Введите дату через пробелы в формату 'YYYY MM DD' ").strip()
    weight = input().strip()
    manufacturer = input().strip()

    detail1 = Detail(
        id = user_id,
        name = name,
        category = category,
        date = datetime.strptime(date, "%Y %m %d"),
        weight = float(weight),
        manufacturer = manufacturer
    )
    catalog.add(detail1)
    print("Деталь добавлена")
    catalog.save("detailsNEW.json")


    print("\nУдаление детали:")
    item_id = input("Введите ID детали для удаления: ").strip()
    try:
        catalog.remove(item_id)
        print("Деталь удалена.")
        print("Осталось деталей:", len(catalog))

    except ItemNotFoundError:
        print("Detail with this ID is not found :_")


if __name__ == "__main__":
    main()