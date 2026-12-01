from dataclasses import dataclass
from datetime import datetime

from src.errors import InvalidItemError


@dataclass(frozen=True)
class Detail:
    id: str
    name: str
    category: str
    date: datetime
    weight: float
    manufacturer: str

    def __post_init__(self):
        for value in (self.id, self.name, self.category, self.manufacturer):
            if not isinstance(value, str):
                raise InvalidItemError("invalid data")

        if isinstance(self.weight, bool) or not isinstance(self.weight, (int, float)):
            raise InvalidItemError("weight must be a number")

        if not isinstance(self.date, datetime):
            raise InvalidItemError("date must be datetime")

        if not(0 < self.weight < float("inf")):
            raise InvalidItemError("weight must be between 0 and inf")

        if self.date < datetime(1900,1,1):
            raise InvalidItemError("too old detail")

        if (len(self.id.strip()) == 0
            or len(self.name.strip()) == 0
            or len(self.category.strip()) == 0
            or len(self.manufacturer.strip()) == 0):
            raise InvalidItemError("empty field")

