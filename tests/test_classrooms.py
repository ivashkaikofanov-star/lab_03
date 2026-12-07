"""Тесты для класса Classroom."""

from dataclasses import FrozenInstanceError

import pytest

from classrooms.classroom import Classroom
from classrooms.errors import InvalidAudienceError


def _make_audience(**changes) -> Classroom:
    """Создаёт аудиторию, заменяя указанные поля.

    Args:
        **changes: Поля, которые нужно заменить.

    Returns:
        Валидный объект Classroom.
    """
    params = {
        "id": "A-103",
        "name": "Лекционная аудитория",
        "category": "лекционная",
        "year": 2013,
        "departament": "Кафедра ИТ",
        "capacity": 202,
        "has_projector": True,
        "has_blackboard": True,
    }
    params.update(changes)
    return Classroom(**params)


def test_create_valid_audience() -> None:
    """Валидные данные создают объект."""
    audience = _make_audience()
    assert audience.id == "A-103"
    assert audience.capacity == 202


def test_empty_id_raises() -> None:
    """Пустой ID не принимается."""
    with pytest.raises(InvalidAudienceError):
        _make_audience(id="")


def test_non_string_id_raises() -> None:
    """ID должен быть строкой."""
    with pytest.raises(InvalidAudienceError):
        _make_audience(id=123)


def test_empty_name_raises() -> None:
    """Пустое название не принимается."""
    with pytest.raises(InvalidAudienceError):
        _make_audience(name="")


def test_empty_category_raises() -> None:
    """Пустая категория не принимается."""
    with pytest.raises(InvalidAudienceError):
        _make_audience(category="")


def test_empty_departament_raises() -> None:
    """Пустая кафедра не принимается."""
    with pytest.raises(InvalidAudienceError):
        _make_audience(departament="")


def test_zero_capacity_raises() -> None:
    """Вместимость меньше одного не принимается."""
    with pytest.raises(InvalidAudienceError):
        _make_audience(capacity=0)
    with pytest.raises(InvalidAudienceError):
            _make_audience(capacity=-5)


def test_bool_capacity_raises() -> None:
    """Другие типы данных вместо числа во вместимости не принимается."""
    with pytest.raises(InvalidAudienceError):
        _make_audience(capacity=True)
    with pytest.raises(InvalidAudienceError):
            _make_audience(capacity="52")

def test_zero_year_raises() -> None:
    """Год меньше единицы не принимается."""
    with pytest.raises(InvalidAudienceError):
        _make_audience(year=0)
    with pytest.raises(InvalidAudienceError):
        _make_audience(year=-67)


def test_negative_year_raises() -> None:
    """Отрицательный год не принимается."""



def test_bool_year_raises() -> None:
    """year, заданный bool, не принимается."""
    with pytest.raises(InvalidAudienceError):
        _make_audience(year=True)


def test_string_projector_raises() -> None:
    """has_projector, заданный строкой, не принимается."""
    with pytest.raises(InvalidAudienceError):
        _make_audience(has_projector="yes")


def test_none_blackboard_raises() -> None:
    """has_blackboard, равный None, не принимается."""
    with pytest.raises(InvalidAudienceError):
        _make_audience(has_blackboard=None)


def test_non_tuple_slots_raises() -> None:
    """occupied_slots, заданные строкой, не принимаются."""
    with pytest.raises(InvalidAudienceError):
        _make_audience(occupied_slots="строка")


def test_slot_start_not_less_than_end_raises() -> None:
    """Слот с началом не меньше конца не принимается."""
    with pytest.raises(InvalidAudienceError):
        _make_audience(occupied_slots=((12, 10),))


def test_slot_wrong_length_raises() -> None:
    """Слот не из двух чисел не принимается."""
    with pytest.raises(InvalidAudienceError):
        _make_audience(occupied_slots=((10,),))


def test_slot_non_int_raises() -> None:
    """Слот, где граница задана строкой, не принимается."""
    with pytest.raises(InvalidAudienceError):
        _make_audience(occupied_slots=(("9", 11),))


def test_valid_slots_accepted() -> None:
    """Корректные слоты сохраняются в объекте."""
    audience = _make_audience(occupied_slots=((9, 11), (13, 15)))
    assert audience.occupied_slots == ((9, 11), (13, 15))


def test_default_slots_empty() -> None:
    """Если occupied_slots не переданы, они остаются пустыми."""
    audience = _make_audience()
    assert audience.occupied_slots == ()


def test_frozen_audience_cannot_be_modified() -> None:
    """Поле объекта нельзя изменить после создания."""
    audience = _make_audience()
    with pytest.raises(FrozenInstanceError):
        audience.id = "B-202"