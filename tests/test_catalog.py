"""Тесты для класса Catalog."""

import pytest

from classrooms.catalog import Catalog
from classrooms.classroom import Classroom
from classrooms.errors import (
    DuplicateIdError,
    ItemNotFoundError,
    NotEnoughToUndoError,
)


def _make_audience(
    item_id: str = "A-120",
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
        year=2018,
        departament="Кафедра Математики",
        capacity=58,
        has_projector=True,
        has_blackboard=True,
    )


def test_add_and_len() -> None:
    """После добавления длина растёт."""
    catalog = Catalog()
    catalog.add(_make_audience(item_id="X-777"))
    catalog.add(_make_audience(item_id="Q-42"))
    assert len(catalog) == 2


def test_add_duplicate_raises() -> None:
    """Повторный ID не добавляется."""
    catalog = Catalog()
    catalog.add(_make_audience(item_id="B-52"))
    with pytest.raises(DuplicateIdError):
        catalog.add(_make_audience(item_id="B-52"))


def test_get_returns_object() -> None:
    """get отдаёт добавленный объект."""
    catalog = Catalog()
    audience = _make_audience()
    catalog.add(audience)
    assert catalog.get("A-120") is audience


def test_get_missing_raises() -> None:
    """get по несуществующему ID падает."""
    catalog = Catalog()
    with pytest.raises(ItemNotFoundError):
        catalog.get("Z-799")


def test_remove_returns_object() -> None:
    """remove отдаёт удалённый объект."""
    catalog = Catalog()
    audience = _make_audience(item_id="C-723")
    catalog.add(audience)
    assert catalog.remove("C-723") is audience
    assert len(catalog) == 0


def test_remove_missing_raises() -> None:
    """remove по несуществующему ID падает."""
    catalog = Catalog()
    with pytest.raises(ItemNotFoundError):
        catalog.remove("M-13")


def test_contains() -> None:
    """in работает по ID."""
    catalog = Catalog()
    catalog.add(_make_audience(item_id="D-104"))
    assert "D-104" in catalog
    assert "D-135" not in catalog


def test_iter_sorted() -> None:
    """Итерация идёт по возрастанию ID."""
    catalog = Catalog()
    for item_id in ["C-316", "A-121", "B-142"]:
        catalog.add(_make_audience(item_id=item_id))
    assert [room.id for room in catalog] == ["A-121", "B-142", "C-316"]


def test_find_by_name() -> None:
    """Поиск по имени: подстрока и регистр не важны."""
    catalog = Catalog()
    catalog.add(_make_audience(name="Компьютерный класс"))
    assert len(catalog.find_by_name("компь")) == 1
    assert catalog.find_by_name("спортзал") == []


def test_find_by_category() -> None:
    """Поиск по категории — точное совпадение без учёта регистра."""
    catalog = Catalog()
    catalog.add(_make_audience(category="Лекционная"))
    assert len(catalog.find_by_category("ЛЕКЦИОННАЯ")) == 1
    assert catalog.find_by_category("лек") == []


def test_undo_after_add() -> None:
    """undo убирает добавленную аудиторию."""
    catalog = Catalog()
    catalog.add(_make_audience(item_id="Q-11"))
    catalog.undo()
    assert "Q-11" not in catalog


def test_undo_after_remove() -> None:
    """undo возвращает удалённую аудиторию."""
    catalog = Catalog()
    catalog.add(_make_audience(item_id="R-88"))
    catalog.remove("R-88")
    catalog.undo()
    assert "R-88" in catalog


def test_undo_empty_raises() -> None:
    """undo без операций падает."""
    catalog = Catalog()
    with pytest.raises(NotEnoughToUndoError):
        catalog.undo()


def test_revert_multiple() -> None:
    """revert отменяет n последних операций."""
    catalog = Catalog()
    for item_id in ["A-101", "B-202", "C-303"]:
        catalog.add(_make_audience(item_id=item_id))
    catalog.revert(2)
    assert [room.id for room in catalog] == ["A-101"]


def test_revert_not_enough_atomic() -> None:
    """Если операций меньше n, каталог не меняется."""
    catalog = Catalog()
    catalog.add(_make_audience(item_id="T-31"))
    with pytest.raises(NotEnoughToUndoError):
        catalog.revert(4)
    assert "T-31" in catalog


def test_history_records() -> None:
    """История видит add, remove и undo."""
    catalog = Catalog()
    catalog.add(_make_audience(item_id="A-101"))
    catalog.remove("A-101")
    catalog.undo()
    operations = [operation for operation, _ in catalog.history()]
    assert operations == ["add", "remove", "undo_remove"]


def test_history_returns_copy() -> None:
    """history отдаёт копию, а не внутренний список."""
    catalog = Catalog()
    catalog.add(_make_audience())
    snapshot = catalog.history()
    snapshot.clear()
    assert len(catalog.history()) == 1


def test_revert_negative_raises() -> None:
    """revert с отрицательным n падает."""
    catalog = Catalog()
    catalog.add(_make_audience(item_id="N-1"))
    with pytest.raises(ValueError):
        catalog.revert(-5)