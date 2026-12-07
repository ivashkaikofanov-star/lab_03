from collections.abc import Iterator

from classrooms.classroom import Classroom
from classrooms.errors import (
    DuplicateIdError,
    ItemNotFoundError,
    NotEnoughToUndoError,
)


class Catalog:
    """Каталог учебных аудиторий."""

    def __init__(self) -> None:
        """Создаёт пустой каталог.

        Инициализирует внутренние структуры:
            _items: Хранилище аудиторий.
            _category_index: Индекс по категориям.
            _undo_stack: Стек операций для отмены.
            _history: Журнал всех изменений каталога.
        """
        self._items: dict[str, Classroom] = {}
        self._category_index: dict[str, set[str]] = {}
        self._undo_stack: list[tuple[str, Classroom]] = []
        self._history: list[tuple[str, Classroom]] = []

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
        self._history.append(("add", item))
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
        self._history.append(("remove", item))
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
        return [self._items[item_id] for item_id in sorted(ids)]

    def undo(self) -> None:
        """Отменяет последнюю операцию добавления или удаления.

        Raises:
            NotEnoughToUndoError: Если стек операций пуст.
        """
        if not self._undo_stack:
            raise NotEnoughToUndoError("Нет операций для отмены")
        operation, item = self._undo_stack.pop()
        if operation == "add":
            self._items.pop(item.id)
            category = item.category.lower()
            self._category_index[category].discard(item.id)
            if not self._category_index[category]:
                del self._category_index[category]
            self._history.append(("undo_add", item))
        elif operation == "remove":
            self._items[item.id] = item
            self._category_index.setdefault(
                item.category.lower(), set()
            ).add(item.id)
            self._history.append(("undo_remove", item))

    def history(self) -> list[tuple[str, Classroom]]:
        """Возвращает копию истории изменений каталога.

        Returns:
            Список записей (операция, аудитория).
        """
        return list(self._history)

    def revert(self, n: int = 1) -> None:
        """Отменяет последние n операций.

        Если операций меньше, чем n, отмена не выполняется.

        Args:
            n: Количество операций для отмены (по умолчанию 1).

        Raises:
            NotEnoughToUndoError: Если в стеке меньше n операций.
            ValueError: Если операций меньше нуля.
        """
        if n < 0:
            raise ValueError("Количество операций не может быть меньше нуля")
        cnt = len(self._undo_stack)
        if cnt < n:
            raise NotEnoughToUndoError(
                "Недостаточно операций для отмены, "
                f"сейчас операций в стеке: {cnt}"
            )
        for _ in range(n):
            self.undo()