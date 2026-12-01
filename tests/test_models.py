from dataclasses import FrozenInstanceError
from datetime import datetime

import pytest

from src.errors import (
    CatalogError,
    CorruptedFileError,
    DuplicateIDError,
    InvalidItemError,
    ItemNotFoundError,
    UnsupportedVersionError,
)


def test_valid_detail(make_detail):
    detail = make_detail()
    assert detail.id == "001"
    assert detail.name == "Лопатка турбины"
    assert detail.category == "Детали двигателя"
    assert detail.date == datetime(2024, 5, 10)
    assert detail.weight == 0.45
    assert detail.manufacturer == "МАИ"


@pytest.mark.parametrize("field", ["id", "name", "category", "manufacturer"])
@pytest.mark.parametrize("value", ["", "   ", None, 123, True])
def test_invalid_string_fields(make_detail, field, value):
    with pytest.raises(InvalidItemError):
        make_detail(**{field: value})


@pytest.mark.parametrize(
    "weight", [-1, 0, float("inf"), float("-inf"), float("nan"), "0.45", None, True, False]
)
def test_invalid_weight(make_detail, weight):
    with pytest.raises(InvalidItemError):
        make_detail(weight=weight)


@pytest.mark.parametrize("weight", [1, 0.45])
def test_positive_numeric_weight(make_detail, weight):
    assert make_detail(weight=weight).weight == weight


@pytest.mark.parametrize("date", ["2024-05-10", None, 123, datetime(1899, 12, 31)])
def test_invalid_date(make_detail, date):
    with pytest.raises(InvalidItemError):
        make_detail(date=date)


def test_minimum_allowed_date(make_detail):
    date = datetime(1900, 1, 1)
    assert make_detail(date=date).date == date


@pytest.mark.parametrize("field,value", [("id", "changed"), ("weight", -10)])
def test_validated_fields_cannot_be_changed(make_detail, field, value):
    detail = make_detail()
    before = getattr(detail, field)
    with pytest.raises(FrozenInstanceError):
        setattr(detail, field, value)
    assert getattr(detail, field) == before


@pytest.mark.parametrize(
    "error_type",
    [InvalidItemError, DuplicateIDError, ItemNotFoundError, UnsupportedVersionError, CorruptedFileError],
)
def test_domain_errors_inherit_catalog_error(error_type):
    assert issubclass(error_type, CatalogError)
