from dataclasses import dataclass

from classrooms.errors import InvalidAudienceError


@dataclass(frozen=True)
class Classroom:
    """Учебная аудитория.

    Args:
        id: Уникальный идентификатор аудитории.
        capacity: Вместимость (количество человек).
        name: Название аудитории.
        category: Категория (например, «лекционная», «практическая»).
        has_projector: Наличие проектора.
        has_blackboard: Наличие доски.
        departament: Кафедра-владелец аудитории.
        year: Год постройки или последнего ремонта.
        occupied_slots: Занятые слоты времени в формате
        ((начало, конец), ...). По умолчанию пустой кортеж.

    Raises:
        InvalidAudienceError: Если нарушены инварианты полей.
    """
    id: str
    capacity: int
    name: str
    category: str
    has_projector: bool
    has_blackboard: bool
    departament: str
    year: int
    occupied_slots: tuple[tuple[int, int], ...] = ()

    def __post_init__(self) -> None:
        """Проверяет инварианты после создания объекта."""
        if not isinstance(self.id, str) or not self.id.strip():
            raise InvalidAudienceError(
                "Поле id у аудитории отсутствует или задано неверно"
            )
        if (
            not isinstance(self.capacity, int) or
            isinstance(self.capacity, bool) or
            self.capacity <= 0
        ):
            raise InvalidAudienceError(
                f"Поле capacity у аудитории {self.id} "
                "отсутствует или задано неверно"
            )
        if not isinstance(self.name, str) or not self.name.strip():
            raise InvalidAudienceError(
                f"Поле name у аудитории {self.id} "
                "отсутствует или задано неверно"
            )
        if not isinstance(self.category, str) or not self.category.strip():
            raise InvalidAudienceError(
                f"Поле category у аудитории {self.id} "
                "отсутствует или задано неверно"
            )
        if not isinstance(self.has_projector, bool):
            raise InvalidAudienceError(
                f"Поле has_projector у аудитории {self.id} "
                "отсутствует или задано неверно"
            )
        if not isinstance(self.has_blackboard, bool):
            raise InvalidAudienceError(
                f"Поле has_blackboard у аудитории {self.id} "
                "отсутствует или задано неверно"
            )
        if (
            not isinstance(self.departament, str) or 
            not self.departament.strip()
        ):
            raise InvalidAudienceError(
                f"Поле departament у аудитории {self.id} "
                "отсутствует или задано неверно"
            )
        if (
            not isinstance(self.year, int) or isinstance(self.year, bool) or
            self.year <= 0
        ):
            raise InvalidAudienceError(
                f"Поле year у аудитории {self.id} "
                "отсутствует или задано неверно"
            )
        if not isinstance(self.occupied_slots, tuple):
            raise InvalidAudienceError(
                f"Поле occupied_slots у аудитории {self.id} "
                "должно быть кортежем"
            )
        for slot in self.occupied_slots:
            if (
                not isinstance(slot, tuple) or len(slot) != 2 or
                not isinstance(slot[0], int) or
                not isinstance(slot[1], int) or
                isinstance(slot[0], bool) or isinstance(slot[1], bool) or
                slot[0] >= slot[1]
            ):
                raise InvalidAudienceError(
                    f"Некорректный слот занятости у аудитории {self.id} "
                    f": {slot}"
                )




