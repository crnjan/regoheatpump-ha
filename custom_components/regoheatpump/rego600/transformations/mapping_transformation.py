"""Lookup transformation for raw codes with a fixed meaning."""

from ..last_error import LastError
from ..regoerror import RegoError
from .transformation import Transformation


class MappingTransformation(Transformation):
    """Map raw int codes to values. Unknown codes decode to None."""

    def __init__(self, mapping: dict[int, float]) -> None:
        """Store the code to value table."""
        self._mapping = mapping

    def to_value(self, value: int | LastError | None) -> float | LastError | None:
        """Look up the raw code, None when the code is not in the table."""
        if value is None:
            return None
        if isinstance(value, int):
            return self._mapping.get(value)
        raise RegoError("Unsupported transformation")

    def from_value(self, value: float) -> int:
        """Writes are not supported for mapped values."""
        raise RegoError("Not supported")
