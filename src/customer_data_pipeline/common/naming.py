"""Unity Catalog names and Raw Volume paths."""

import re
from dataclasses import dataclass
from datetime import date

_IDENTIFIER = re.compile(r"[a-z][a-z0-9_]*")
_MAX_IDENTIFIER_LENGTH = 255


def validate_identifier(value: object, label: str) -> str:
    """Return value if it is a lower snake_case name, otherwise raise ValueError.

    This is stricter than Unity Catalog so that names never need quoting and are
    safe to use in SQL and file paths.
    """
    if (
        not isinstance(value, str)
        or len(value) > _MAX_IDENTIFIER_LENGTH
        or not _IDENTIFIER.fullmatch(value)
    ):
        raise ValueError(
            f"{label} must be lower snake_case, start with a letter and be at most "
            f"{_MAX_IDENTIFIER_LENGTH} characters: {value!r}"
        )
    return value


@dataclass(frozen=True, kw_only=True)
class Namespace:
    """Where one deployment of the pipeline keeps its data.

    Schema names are fields, not constants, because bundle development mode
    prefixes them per user. Jobs should pass in the deployed names.
    """

    catalog: str
    raw_schema: str = "raw"
    bronze_schema: str = "bronze"
    silver_schema: str = "silver"
    gold_schema: str = "gold"
    raw_volume: str = "files"

    def __post_init__(self) -> None:
        for field, value in vars(self).items():
            validate_identifier(value, field)

    def raw_table(self, name: str) -> str:
        return self._table(self.raw_schema, name)

    def bronze_table(self, name: str) -> str:
        return self._table(self.bronze_schema, name)

    def silver_table(self, name: str) -> str:
        return self._table(self.silver_schema, name)

    def gold_table(self, name: str) -> str:
        return self._table(self.gold_schema, name)

    def raw_path(self, source: str, ingestion_date: date) -> str:
        """Return the Raw directory for one source and ingestion date."""
        validate_identifier(source, "source")
        return (
            f"/Volumes/{self.catalog}/{self.raw_schema}/{self.raw_volume}"
            f"/{source}/ingestion_date={ingestion_date:%Y-%m-%d}"
        )

    def _table(self, schema: str, name: str) -> str:
        return f"{self.catalog}.{schema}.{validate_identifier(name, 'table')}"
