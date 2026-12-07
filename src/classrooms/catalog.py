from collections.abc import Iterator

from classrooms.classroom import Classroom
from classrooms.errors import(
    DuplicateIdError, ItemNotFoundError, NothingToUndoError
)


class Catalog:
    """Каталог учебных аудиторий."""

    def __init__(self) -> None:
        """Создаёт пустой каталог.

        Инициализирует внутренние структуры:
            _items: Хранилище аудиторий.
            _category_index: Индекс по категориям.
            _undo_stack: Стек операций для отмены.
        """
        self._items: dict[str, Classroom] = {}
        self._category_index: dict[str, set[str]] = {}
        self._undo_stack: list[tuple[str, Classroom]] = []

    def add(self, item: Classroom) -> None:
        """Добавляет аудиторию в каталог.

        Args:
            item: Аудитория для добавления.
        Raises:
            DuplicateIdError: Если аудитория с таким ID уже есть.
        """
        if item.id in self._items:
            raise DuplicateIdError(f"Аудитория с ID {item.id} уже существует")
        self._items[item.id] = item
        self._undo_stack.append(("add", item))
        self._category_index.setdefault(
            item.category.lower(), set()
        ).add(item.id)

    def get(self, item_id: str) -> Classroom:
        """Возвращает аудиторию по ID.

        Args:
            item_id: Идентификатор аудитории.
        Returns:
            Найденная аудитория.
        Raises:
            ItemNotFoundError: Если аудитория с таким ID не найдена.
        """
        if item_id not in self._items:
            raise ItemNotFoundError(f"Аудитория с ID {item_id} не найдена")
        return self._items[item_id]

    def remove(self, item_id: str) -> Classroom:
        """Удаляет аудиторию по ID.

        Args:
            item_id: Идентификатор аудитории.
        Returns:
            Удалённая аудитория.
        Raises:
            ItemNotFoundError: Если аудитория с таким ID не найдена.
        """
        if item_id not in self._items:
            raise ItemNotFoundError(f"Аудитория с ID {item_id} не найдена")
        item = self._items[item_id]
        category = item.category.lower()
        self._undo_stack.append(("remove", item))
        self._category_index[category].discard(item_id)
        if not self._category_index[category]:
            del self._category_index[category]
        return self._items.pop(item_id)

    def __len__(self) -> int:
        """Возвращает количество аудиторий в каталоге."""
        return len(self._items)

    def __contains__(self, item_id: str) -> bool:
        """Показывает, есть ли аудитория в каталоге."""
        return item_id in self._items

    def __iter__(self) -> Iterator[Classroom]:
        """Возвращает Итератор по аудиториям из каталога."""
        for item_id in sorted(self._items):
            yield self._items[item_id]

    def find_by_name(self, query: str) -> list[Classroom]:
        """Возвращает список подходящих аудиторий по полю name.

        Args:
            query: Запрос пользователя (регистр не учитывается и запрос
                может содержать только часть названия).
        Returns:
            Список аудиторий с похожим именем.
        """
        result: list[Classroom] = []
        query_lower = query.lower()
        for item in self._items.values():
            if query_lower in item.name.lower():
                result.append(item)
        return result

    def find_by_category(self, query: str) -> list[Classroom]:
        """Возвращает список подходящих аудиторий по полю category.

        Args:
            query: Запрос пользователя (регистр не учитывается и запрос
                должен содержать полное название категории).
        Returns:
            Список аудиторий с такой категорией.
        """
        query_lower = query.lower()
        ids = self._category_index.get(query_lower, set())
        return [self._items[item_id] for item_id in ids]

    def undo(self) -> None:
        """Отменяет последнюю операцию добавления или удаления.

        Raises:
            NothingToUndoError: Если стек операций пуст.
        """
        if not self._undo_stack:
            raise NothingToUndoError("Нет операций для отмены")
        operation, item = self._undo_stack.pop()
        if operation == "add":
            self._items.pop(item.id)
            category = item.category.lower()
            self._category_index[category].discard(item.id)
            if not self._category_index[category]:
                del self._category_index[category]
        elif operation == "remove":
            self._items[item.id] = item
            self._category_index.setdefault(
                item.category.lower(), set()
            ).add(item.id)







