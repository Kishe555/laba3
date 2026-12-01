from datetime import datetime

from src.catalog import Catalog
from src.models import Detail


def test_add_get():
    catalog = Catalog()

    detail = Detail(
        id = '001',
        name = "Лопатка турбины",
        category = "Детали двигателя",
        date = datetime(2024, 5, 10),
        weight = 0.45,
        manufacturer = "МАИ"
    )

    catalog.add(detail)

    assert len(catalog) == 1
    assert catalog.get("001") == detail