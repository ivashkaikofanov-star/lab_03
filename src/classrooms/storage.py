import json
from dataclasses import asdict
from pathlib import Path

from classrooms.catalog import Catalog
from classrooms.classroom import Classroom
from classrooms.errors import (
    CorruptedFileError,
    DuplicateIdError,
    InvalidAudienceError,
    UnsupportedVersionError,
)

FORMAT_VERSION = 2


def save_catalog(catalog: Catalog, path: str | Path) -> None:
    """Сохраняет каталог в JSON-файл.

    Args:
        catalog: Каталог для сохранения.
        path: Путь к JSON-файлу.
    """
    items = [asdict(audience) for audience in catalog]
    data = {
        "format_version": FORMAT_VERSION,
        "items": items,
    }
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def _load_raw(path: str | Path) -> tuple[int, list[dict]]:
    """Читает JSON-файл и возвращает версию и список данных.

    Args:
        path: Путь к JSON-файлу.

    Returns:
        Кортеж (format_version, items).

    Raises:
        CorruptedFileError: Если файл не JSON или структура неверна.
    """
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as error:
        raise CorruptedFileError("Файл не является корректным JSON") from error
    if not isinstance(data, dict):
        raise CorruptedFileError("JSON содержит данные некорректного типа")
    if "format_version" not in data or "items" not in data:
        raise CorruptedFileError("В файле нет format_version или items")
    version = data["format_version"]
    if not isinstance(version, int) or isinstance(version, bool):
        raise CorruptedFileError("format_version должен быть целым числом")
    items = data["items"]
    if not isinstance(items, list):
        raise CorruptedFileError("items должен быть списком")
    return version, items


def _migrate(version: int, items: list[dict]) -> list[dict]:
    """Приводит данные к текущей версии формата.

    Args:
        version: Версия формата из файла.
        items: Список данных аудиторий.

    Returns:
        Список данных в текущей версии формата.

    Raises:
        UnsupportedVersionError: Если версия не поддерживается.
    """
    if version not in (1, 2):
        raise UnsupportedVersionError(
            f"Версия формата {version} не поддерживается"
        )
    if version == 1:
        for item in items:
            if not isinstance(item, dict):
                raise CorruptedFileError("Элемент items должен быть словарём")
            item["occupied_slots"] = []
    return items


def load_catalog(path: str | Path) -> Catalog:
    """Загружает каталог из JSON-файла.

    Если файла нет, возвращает пустой каталог.
    При ошибке исходный каталог не изменяется.

    Args:
        path: Путь к JSON-файлу.

    Returns:
        Загруженный каталог.

    Raises:
        CorruptedFileError: Если файл повреждён или данные неверны.
        UnsupportedVersionError: Если версия формата не поддерживается.
    """
    if not Path(path).exists():
        return Catalog()
    version, items = _load_raw(path)
    items = _migrate(version, items)
    temp = Catalog()
    for raw in items:
        if not isinstance(raw, dict):
            raise CorruptedFileError("Элемент items должен быть словарём")
        try:
            raw["occupied_slots"] = tuple(
                tuple(pair) for pair in raw.get("occupied_slots", [])
            )
            audience = Classroom(**raw)
            temp.add(audience)
        except (
            InvalidAudienceError, DuplicateIdError, TypeError, KeyError
        ) as error:
            raise CorruptedFileError(
                f"Некорректные данные аудитории: {raw.get('id', '?')}"
            ) from error
    return temp