import json
from dataclasses import asdict
from datetime import datetime

from src.errors import (
    CorruptedFileError,
    DuplicateIDError,
    InvalidItemError,
    ItemNotFoundError,
    UnsupportedVersionError,
)
from src.models import Detail


class Catalog:
    def __init__(self):
        self.catalog: dict[str, Detail] = {}

    def add(self, item: Detail) -> None:
        if not isinstance(item, Detail):
            raise InvalidItemError("not a Detail")

        if item.id in self.catalog:
            raise DuplicateIDError("duplicate id")
        self.catalog[item.id] = item

    def get(self, item_id: str) -> Detail:
        if item_id not in self.catalog:
            raise ItemNotFoundError("item not found")
        return self.catalog[item_id]

    def remove(self, item_id: str) -> None:
        if item_id not in self.catalog:
            raise ItemNotFoundError("item not found")
        self.catalog.pop(item_id)

    def find_by_category(self, category:str) -> list[Detail]:
        # result: list[Detail] = []
        # for value in self.catalog.values():
        #     if value.category == category:
        #         result.append(value)
        # return result
        return list(filter(lambda item: item.category == category, self.catalog.values()))

    def find_by_name(self, query: str) -> Detail:
        query = query.casefold()
        result = list(filter(lambda item: item.name.casefold() == query, self.catalog.values()))
        if len(result) == 0:
            raise ItemNotFoundError("item not found")
        return result[0]

    def __len__(self) -> int:
        return len(self.catalog)

    def __iter__(self):
        for item_id in sorted(self.catalog.keys()):
            yield self.catalog[item_id]

    def __contains__(self, item_id: str) -> bool:
        return item_id in self.catalog



    def save(self, filename: str) -> None:
        result = {
            "format_version": 1,
            "items": [asdict(x) for x in self.catalog.values()],
        }

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=4, default=str)


    def load(self, filename: str) -> None:

        try:
            with open(filename, "r", encoding="utf-8") as f:
                result = json.load(f)
        except (OSError, json.JSONDecodeError, UnicodeDecodeError):
            raise CorruptedFileError("Cant raed the file")

        if not isinstance(result, dict):
            raise CorruptedFileError("corrupted file")
        if "format_version" not in result:
            raise CorruptedFileError("corrupted file")
        if result["format_version"] != 1:
            raise UnsupportedVersionError("unsupported version")
        if not isinstance(result.get("items"), list):
            raise CorruptedFileError("corrupted file")
        temp = {}

        try:
            for item in result["items"]:
                item["date"] = datetime.fromisoformat(item["date"])
                detail = Detail(**item)
                if detail.id in temp:
                    raise CorruptedFileError("duplicate id")
                temp[detail.id] = detail
        except (KeyError, TypeError, ValueError, InvalidItemError):
            raise CorruptedFileError("File corrupted")
        self.catalog = temp