import json
from dataclasses import asdict
from datetime import datetime

import pytest

from src.catalog import Catalog
from src.errors import CorruptedFileError, UnsupportedVersionError


@pytest.fixture
def record(make_detail):
    """Одна правильная JSON-запись с датой в виде строки."""
    data = asdict(make_detail())
    data["date"] = make_detail().date.isoformat()
    return data


@pytest.fixture
def write_json(tmp_path):
    def write(data):
        path = tmp_path / "catalog.json"
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return str(path)

    return write


def test_save_has_version_and_all_fields(tmp_path, make_detail):
    catalog = Catalog()
    detail = make_detail()
    catalog.add(detail)
    path = tmp_path / "catalog.json"
    catalog.save(str(path))
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["format_version"] == 1
    assert len(data["items"]) == 1
    saved = data["items"][0]
    assert set(saved) == set(asdict(detail))
    assert datetime.fromisoformat(saved["date"]) == detail.date
    for field in ["id", "name", "category", "weight", "manufacturer"]:
        assert saved[field] == getattr(detail, field)


def test_round_trip_preserves_every_detail(tmp_path, make_detail):
    original = Catalog()
    original.add(make_detail(id="002"))
    original.add(make_detail(id="001", name="Болт", category="Крепёж", weight=0.1, manufacturer="Завод Б"))
    path = str(tmp_path / "catalog.json")
    original.save(path)
    restored = Catalog()
    restored.load(path)
    assert list(restored) == list(original)
    assert len(restored) == len(original)
    assert all(isinstance(item.date, datetime) for item in restored)


def test_empty_catalog_round_trip(tmp_path, make_detail):
    path = str(tmp_path / "empty.json")
    Catalog().save(path)
    restored = Catalog()
    restored.add(make_detail())
    restored.load(path)
    assert len(restored) == 0


def test_successful_load_replaces_old_catalog(write_json, record, make_detail):
    catalog = Catalog()
    catalog.add(make_detail(id="old"))
    path = write_json({"format_version": 1, "items": [record]})
    catalog.load(path)
    assert "old" not in catalog
    assert list(catalog) == [make_detail()]


@pytest.mark.parametrize("text", ["", "{broken", '{"format_version": 1, "items": ['])
def test_corrupted_json(tmp_path, make_detail, text):
    path = tmp_path / "broken.json"
    path.write_text(text, encoding="utf-8")
    catalog = Catalog()
    original = make_detail()
    catalog.add(original)
    with pytest.raises(CorruptedFileError):
        catalog.load(str(path))
    assert list(catalog) == [original]


@pytest.mark.parametrize("version", [0, 2, 999])
def test_unsupported_version(write_json, make_detail, version):
    catalog = Catalog()
    original = make_detail()
    catalog.add(original)
    path = write_json({"format_version": version, "items": []})
    with pytest.raises(UnsupportedVersionError):
        catalog.load(path)
    assert list(catalog) == [original]


@pytest.mark.parametrize(
    "document",
    [[], None, "text", 42, {"items": []}, {"format_version": 1},
     {"format_version": 1, "items": None}, {"format_version": 1, "items": {}}],
)
def test_invalid_document_structure(write_json, document):
    path = write_json(document)
    with pytest.raises(CorruptedFileError):
        Catalog().load(path)


@pytest.mark.parametrize("field", ["id", "name", "category", "date", "weight", "manufacturer"])
def test_missing_detail_field(write_json, record, field):
    del record[field]
    path = write_json({"format_version": 1, "items": [record]})
    with pytest.raises(CorruptedFileError):
        Catalog().load(path)


@pytest.mark.parametrize("item", [None, [], "not a detail", 42])
def test_record_must_be_an_object(write_json, item):
    path = write_json({"format_version": 1, "items": [item]})
    with pytest.raises(CorruptedFileError):
        Catalog().load(path)


@pytest.mark.parametrize("date", [None, 42, "not-a-date"])
def test_invalid_saved_date(write_json, record, date):
    record["date"] = date
    path = write_json({"format_version": 1, "items": [record]})
    with pytest.raises(CorruptedFileError):
        Catalog().load(path)


def test_duplicate_ids_in_file(write_json, record, make_detail):
    catalog = Catalog()
    original = make_detail(id="old")
    catalog.add(original)
    duplicate = {**record, "name": "Другая деталь с тем же ID"}
    path = write_json({"format_version": 1, "items": [record, duplicate]})
    with pytest.raises(CorruptedFileError):
        catalog.load(path)
    assert list(catalog) == [original]


@pytest.mark.parametrize("damage", ["missing_date", "invalid_weight", "invalid_record", "invalid_date"])
def test_error_in_second_record_keeps_entire_original_catalog(write_json, record, make_detail, damage):
    catalog = Catalog()
    catalog.add(make_detail(id="old-1"))
    catalog.add(make_detail(id="old-2", name="Старая деталь"))
    before = list(catalog)
    second = {**record, "id": "002"}
    if damage == "missing_date":
        del second["date"]
    elif damage == "invalid_weight":
        second["weight"] = -1
    elif damage == "invalid_record":
        second = "not an object"
    else:
        second["date"] = "not-a-date"
    path = write_json({"format_version": 1, "items": [record, second]})
    with pytest.raises(CorruptedFileError):
        catalog.load(path)
    assert list(catalog) == before
    assert "001" not in catalog
    assert "002" not in catalog


def test_missing_file(tmp_path):
    with pytest.raises(CorruptedFileError):
        Catalog().load(str(tmp_path / "missing.json"))


def test_invalid_file_encoding(tmp_path):
    path = tmp_path / "invalid-encoding.json"
    path.write_bytes(b"\xff\xfe\xff")
    with pytest.raises(CorruptedFileError):
        Catalog().load(str(path))
