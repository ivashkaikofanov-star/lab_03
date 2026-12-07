from src.classrooms.classroom import Classrooms
from classrooms.errors import DuplicateIdError, ItemNotFoundError


class Catalog:
    """Каталог учебных аудиторий."""

    def __init__(self) -> None:
        """Создаёт пустой каталог."""
        self._items: dict[str, Classrooms] = {}

    def add(self, item: Classrooms) -> None:
        """Добавляет аудиторию в каталог.
        Args:
            item: Аудитория для добавления.
        Raises:
            DuplicateIdError: Если аудитория с таким ID уже есть.
        """
        if item.id in self._items:
            raise DuplicateIdError(f"Аудитория с ID {item.id} уже существует")
        self._items[item.id] = item

    def get(self, item_id: str) -> Classrooms:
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

    def remove(self, item_id: str) -> Classrooms:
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
        return self._items.pop(item_id)

    