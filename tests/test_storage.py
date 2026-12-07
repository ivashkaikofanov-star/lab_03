"""Тесты для storage.py."""

import json

import pytest

from classrooms.catalog import Catalog
from classrooms.classroom import Classroom
from classrooms.errors import CorruptedFileError, UnsupportedVersionError
from classrooms.storage import load_catalog, save_catalog


def _make_audience(
    item_id: str = "A-101",
    name: str = "Практическая аудитория",
    category: str = "практическая",
) -> Classroom:
    """Создаёт аудиторию с указанными id, name и category.

    Args:
        item_id: Идентификатор аудитории.
        name: Название аудитории.
        category: Категория аудитории.

    Returns:
        Объект Classroom.
    """
    return Classroom(
        id=item_id,
        name=name,
        category=category,
        year=2020,
        departament="Кафедра машиностроения",
        capacity=23,
        has_projector=True,
        has_blackboard=True,
    )


def _write_json(path, data) -> None:
    """Записывает данные в JSON-файл.

    Args:
        path: Путь к файлу.
        data: Данные для записи.
    """
    path.write_text(json.dumps(data), encoding="utf-8")


def test_round_trip(tmp_path) -> None:
    """Сохранение и загрузка возвращают те же данные."""
    catalog = Catalog()
    catalog.add(_make_audience(item_id="X-77"))
    catalog.add(_make_audience(item_id="Q-42", name="Компьютерный класс"))
    path = tmp_path / "catalog.json"
    save_catalog(catalog, path)
    loaded = load_catalog(path)
    assert len(loaded) == 2
    assert loaded.get("X-77").name == "Практическая аудитория"
    assert loaded.get("Q-42").name == "Компьютерный класс"


def test_round_trip_with_slots(tmp_path) -> None:
    """occupied_slots сохраняются и восстанавливаются как кортеж кортежей."""
    catalog = Catalog()
    room = Classroom(
        id="S-303",
        name="Лекционная аудитория",
        category="лекционная",
        year=2015,
        departament="Кафедра самолётостроения",
        capacity=179,
        has_projector=True,
        has_blackboard=False,
        occupied_slots=((9, 11), (13, 15)),
    )
    catalog.add(room)
    path = tmp_path / "catalog.json"
    save_catalog(catalog, path)
    loaded = load_catalog(path)
    assert loaded.get("S-303").occupied_slots == ((9, 11), (13, 15))


def test_load_missing_file_returns_empty(tmp_path) -> None:
    """Если файла нет, возвращается пустой каталог."""
    loaded = load_catalog(tmp_path / "nothing.json")
    assert len(loaded) == 0


def test_load_invalid_json_raises(tmp_path) -> None:
    """Не JSON — CorruptedFileError."""
    path = tmp_path / "broken.json"
    path.write_text("это не JSON", encoding="utf-8")
    with pytest.raises(CorruptedFileError):
        load_catalog(path)


def test_load_missing_format_version_raises(tmp_path) -> None:
    """Нет format_version — CorruptedFileError."""
    path = tmp_path / "no_version.json"
    _write_json(path, {"items": []})
    with pytest.raises(CorruptedFileError):
        load_catalog(path)


def test_load_missing_items_raises(tmp_path) -> None:
    """Нет items — CorruptedFileError."""
    path = tmp_path / "no_items.json"
    _write_json(path, {"format_version": 2})
    with pytest.raises(CorruptedFileError):
        load_catalog(path)


def test_load_items_not_list_raises(tmp_path) -> None:
    """items не список — CorruptedFileError."""
    path = tmp_path / "bad_items.json"
    _write_json(path, {"format_version": 2, "items": "abc"})
    with pytest.raises(CorruptedFileError):
        load_catalog(path)


def test_load_version_not_int_raises(tmp_path) -> None:
    """format_version не число — CorruptedFileError."""
    path = tmp_path / "bad_version.json"
    _write_json(path, {"format_version": "сиииикс севен", "items": []})
    with pytest.raises(CorruptedFileError):
        load_catalog(path)


def test_load_unsupported_version_raises(tmp_path) -> None:
    """Версия 3 не поддерживается — UnsupportedVersionError."""
    path = tmp_path / "v3.json"
    _write_json(path, {"format_version": 3, "items": []})
    with pytest.raises(UnsupportedVersionError):
        load_catalog(path)


def test_load_v1_migrates_to_v2(tmp_path) -> None:
    """Файл версии 1 загружается, occupied_slots становится пустым."""
    path = tmp_path / "v1.json"
    _write_json(
        path,
        {
            "format_version": 1,
            "items": [
                {
                    "id": "V-101",
                    "name": "Старая аудитория",
                    "category": "лекционная",
                    "year": 2010,
                    "departament": "Кафедра ИТ",
                    "capacity": 40,
                    "has_projector": True,
                    "has_blackboard": True,
                }
            ],
        },
    )
    loaded = load_catalog(path)
    assert loaded.get("V-101").occupied_slots == ()


def test_load_invalid_room_data_raises(tmp_path) -> None:
    """Невалидные данные аудитории — CorruptedFileError."""
    path = tmp_path / "bad_room.json"
    _write_json(
        path,
        {
            "format_version": 2,
            "items": [
                {
                    "id": "B-9349",
                    "name": "IT-9",
                    "category": "лекционная",
                    "year": 2020,
                    "departament": "Кафедра ИТ",
                    "capacity": -5,
                    "has_projector": False,
                    "has_blackboard": True,
                    "occupied_slots": [],
                }
            ],
        },
    )
    with pytest.raises(CorruptedFileError):
        load_catalog(path)


def test_load_duplicate_id_raises(tmp_path) -> None:
    """Два элемента с одинаковым ID — CorruptedFileError."""
    room = {
        "id": "D-717",
        "name": "Лекционная аудитория",
        "category": "лекционная",
        "year": 2020,
        "departament": "Кафедра ИТ",
        "capacity": 30,
        "has_projector": False,
        "has_blackboard": True,
        "occupied_slots": [],
    }
    path = tmp_path / "dup.json"
    _write_json(path, {"format_version": 2, "items": [room, room]})
    with pytest.raises(CorruptedFileError):
        load_catalog(path)