from classrooms.catalog import Catalog
from classrooms.classroom import Classroom
from classrooms.errors import CatalogError
from classrooms.storage import load_catalog, save_catalog

DATA_FILE = "catalog.json"


def _handle_add(catalog: Catalog) -> None:
    """Запрашивает данные и добавляет новую аудиторию."""
    try:
        audience = Classroom(
            id=input("ID: ").strip(),
            name=input("Название: ").strip(),
            category=input("Категория: ").strip(),
            year=int(input("Год: ")),
            departament=input("Кафедра: ").strip(),
            capacity=int(input("Вместимость: ")),
            has_projector= (
                input("Проектор (YES/NO): ").strip().lower() == "yes"
            ),
            has_blackboard= (
                input("Доска (YES/NO): ").strip().lower() == "yes"
            ),
        )
        catalog.add(audience)
        print(f"Аудитория {audience.id} добавлена")
    except ValueError:
        print("Ошибка: год и вместимость должны быть числами")
    except CatalogError as error:
        print(f"Ошибка: {error}")


def _handle_get(catalog: Catalog) -> None:
    """Ищет аудиторию по ID."""
    item_id = input("ID: ").strip()
    try:
        audience = catalog.get(item_id)
        print(audience)
    except CatalogError as error:
        print(f"Ошибка: {error}")


def _handle_find_by_name(catalog: Catalog) -> None:
    """Ищет аудитории по подстроке в названии."""
    query = input("Часть названия: ").strip()
    results = catalog.find_by_name(query)
    if not results:
        print("Ничего не найдено")
        return
    for audience in results:
        print(audience)


def _handle_find_by_category(catalog: Catalog) -> None:
    """Ищет аудитории по категории."""
    query = input("Категория: ").strip()
    results = catalog.find_by_category(query)
    if not results:
        print("Ничего не найдено")
        return
    for audience in results:
        print(audience)


def _handle_remove(catalog: Catalog) -> None:
    """Удаляет аудиторию по ID."""
    item_id = input("ID для удаления: ").strip()
    try:
        removed = catalog.remove(item_id)
        print(f"Удалена аудитория {removed.id}")
    except CatalogError as error:
        print(f"Ошибка: {error}")


def _handle_undo(catalog: Catalog) -> None:
    """Отменяет последнюю операцию."""
    try:
        catalog.undo()
        print("Последняя операция отменена")
    except CatalogError as error:
        print(f"Ошибка: {error}")


def _handle_show_all(catalog: Catalog) -> None:
    """Печатает все аудитории."""
    if not catalog:
        print("Каталог пуст")
        return
    for audience in catalog:
        print(audience)
    print(f"Всего: {len(catalog)}")


def _handle_history(catalog: Catalog) -> None:
    """Печатает историю изменений каталога."""
    records = catalog.history()
    if not records:
        print("История пуста")
        return
    for operation, audience in records:
        print(f"{operation}: {audience.id}")


def _handle_revert(catalog: Catalog) -> None:
    """Отменяет последние N операций."""
    try:
        n = int(input("Сколько операций отменить: "))
        catalog.revert(n)
        print(f"Отменено операций: {n}")
    except ValueError:
        print("Ошибка: введите целое число")
    except CatalogError as error:
        print(f"Ошибка: {error}")


def _handle_save(catalog: Catalog) -> None:
    """Сохраняет каталог в файл."""
    save_catalog(catalog, DATA_FILE)
    print("Каталог сохранён")


def main() -> None:
    """Запускает интерактивное меню каталога аудиторий."""
    load_failed = False
    try:
        catalog = load_catalog(DATA_FILE)
    except CatalogError as error:
        print(f"Ошибка загрузки: {error}")
        load_failed = True
        catalog = Catalog()
    while True:
        print()
        print("1 - добавить аудиторию")
        print("2 - найти по ID")
        print("3 - найти по названию")
        print("4 - найти по категории")
        print("5 - удалить по ID")
        print("6 - отменить последнюю операцию")
        print("7 - показать все аудитории")
        print("8 - показать историю")
        print("9 - откатить N операций")
        print("10 - сохранить сейчас")
        print("0 - выход")
        choice = input("Выберите: ").strip()
        if choice == "0":
            break
        elif choice == "1":
            _handle_add(catalog)
        elif choice == "2":
            _handle_get(catalog)
        elif choice == "3":
            _handle_find_by_name(catalog)
        elif choice == "4":
            _handle_find_by_category(catalog)
        elif choice == "5":
            _handle_remove(catalog)
        elif choice == "6":
            _handle_undo(catalog)
        elif choice == "7":
            _handle_show_all(catalog)
        elif choice == "8":
            _handle_history(catalog)
        elif choice == "9":
            _handle_revert(catalog)
        elif choice == "10":
            _handle_save(catalog)
        else:
            print("Неизвестная команда")
    if load_failed:
        print("Сохранение отменено: файл не был загружен")
    else:
        save_catalog(catalog, DATA_FILE)
        print("Каталог сохранён")


if __name__ == "__main__":
    main()