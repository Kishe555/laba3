class CatalogError(Exception):
    pass
class InvalidItemError(CatalogError):
    pass
class DuplicateIDError(CatalogError):
    pass
class ItemNotFoundError(CatalogError):
    pass
class UnsupportedVersionError(CatalogError):
    pass
class CorruptedFileError(CatalogError):
    pass