"""Исключения для каталога учебных аудиторий."""


class CatalogError(Exception):
    """Главная ветка всех ошибок."""


class InvalidAudienceError(CatalogError):
    """Внесение Некорректных данных об аудитории."""


class DuplicateIdError(CatalogError):
    """Создание дубликата аудитории."""


class ItemNotFoundError(CatalogError):
    """Аудиторию не удалось найти."""


class UnsupportedVersionError(CatalogError):
    """Неподдерживаемая версия формата файла."""


class CorruptedFileError(CatalogError):
    """Файл JSON повреждён или имеет некорректную структуру."""


class NothingToUndoError(CatalogError):
    """Ошибка: нет операций для отмены."""
    





