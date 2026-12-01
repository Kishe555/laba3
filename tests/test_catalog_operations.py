from types import SimpleNamespace

import pytest

from src.catalog import Catalog
from src.errors import DuplicateIDError, InvalidItemError, ItemNotFoundError


def test_empty_catalog():
    catalog = Catalog()
    assert len(catalog) == 0
    assert list(catalog) == []
    assert "001" not in catalog


def test_add_returns_none(make_detail):
    catalog = Catalog()
    detail = make_detail()
    assert catalog.add(detail) is None
    assert catalog.get(detail.id) == detail


def test_different_objects_with_same_id_are_rejected(make_detail):
    catalog = Catalog()
    original = make_detail()
    duplicate = make_detail(name="Другая деталь")
    catalog.add(original)
    with pytest.raises(DuplicateIDError):
        catalog.add(duplicate)
    assert len(catalog) == 1
    assert catalog.get(original.id) == original


@pytest.mark.parametrize("item", [None, "не деталь", 123, SimpleNamespace(id="001")])
def test_add_rejects_other_object_types(item):
    catalog = Catalog()
    with pytest.raises(InvalidItemError):
        catalog.add(item)
    assert len(catalog) == 0


def test_get_from_multiple_items(make_detail):
    catalog = Catalog()
    first = make_detail(id="001")
    second = make_detail(id="002", name="Болт")
    catalog.add(first)
    catalog.add(second)
    assert catalog.get("001") == first
    assert catalog.get("002") == second


def test_get_missing_id(make_detail):
    catalog = Catalog()
    catalog.add(make_detail())
    with pytest.raises(ItemNotFoundError):
        catalog.get("missing")
    assert len(catalog) == 1


def test_remove_updates_catalog(make_detail):
    catalog = Catalog()
    catalog.add(make_detail(id="001"))
    remaining = make_detail(id="002")
    catalog.add(remaining)
    assert catalog.remove("001") is None
    assert "001" not in catalog
    assert len(catalog) == 1
    assert list(catalog) == [remaining]
    with pytest.raises(ItemNotFoundError):
        catalog.get("001")


def test_remove_missing_id_keeps_catalog(make_detail):
    catalog = Catalog()
    detail = make_detail()
    catalog.add(detail)
    with pytest.raises(ItemNotFoundError):
        catalog.remove("missing")
    assert list(catalog) == [detail]


def test_id_can_be_reused_after_removal(make_detail):
    catalog = Catalog()
    catalog.add(make_detail())
    catalog.remove("001")
    replacement = make_detail(name="Новая деталь")
    catalog.add(replacement)
    assert catalog.get("001") == replacement


def test_find_by_category(make_detail):
    catalog = Catalog()
    catalog.add(make_detail(id="001"))
    catalog.add(make_detail(id="002", name="Вал"))
    catalog.add(make_detail(id="003", name="Болт", category="Крепёж"))
    found = catalog.find_by_category("Детали двигателя")
    assert {item.id for item in found} == {"001", "002"}


def test_category_with_no_matches(make_detail):
    catalog = Catalog()
    catalog.add(make_detail())
    assert catalog.find_by_category("Неизвестная категория") == []


def test_changing_search_result_does_not_change_catalog(make_detail):
    catalog = Catalog()
    detail = make_detail()
    catalog.add(detail)
    result = catalog.find_by_category(detail.category)
    result.clear()
    assert len(catalog) == 1
    assert catalog.find_by_category(detail.category) == [detail]


@pytest.mark.parametrize("query", ["Лопатка турбины", "ЛОПАТКА ТУРБИНЫ", "лопатка ТУРБИНЫ"])
def test_find_name_ignores_case(make_detail, query):
    catalog = Catalog()
    detail = make_detail()
    catalog.add(detail)
    assert catalog.find_by_name(query) == detail


def test_find_missing_name(make_detail):
    catalog = Catalog()
    catalog.add(make_detail())
    with pytest.raises(ItemNotFoundError):
        catalog.find_by_name("Несуществующая деталь")


def test_iteration_is_sorted_and_repeatable(make_detail):
    catalog = Catalog()
    for item_id in ["003", "001", "002"]:
        catalog.add(make_detail(id=item_id))
    first_pass = list(catalog)
    assert [item.id for item in first_pass] == ["001", "002", "003"]
    assert list(catalog) == first_pass


def test_catalogs_do_not_share_items(make_detail):
    first = Catalog()
    second = Catalog()
    first.add(make_detail())
    assert "001" in first
    assert "001" not in second
    assert len(second) == 0
