from datetime import datetime

import pytest

from src.models import Detail


@pytest.fixture
def make_detail():
    """Создаёт правильную авиадеталь с возможностью заменить любые поля."""
    def create(**changes):
        fields = {
            "id": "001",
            "name": "Лопатка турбины",
            "category": "Детали двигателя",
            "date": datetime(2024, 5, 10),
            "weight": 0.45,
            "manufacturer": "МАИ",
        }
        fields.update(changes)
        return Detail(**fields)

    return create
