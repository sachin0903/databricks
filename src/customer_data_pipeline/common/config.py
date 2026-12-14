"""Loading and validation of source definitions."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import yaml

from customer_data_pipeline.common.naming import validate_identifier


class ConfigError(ValueError):
    """The source configuration is missing, unreadable or invalid."""


@dataclass(frozen=True, kw_only=True)
class SourceConfig:
    """One external provider feed."""

    name: str
    location: str
    file_pattern: str = "*.csv"

    def __post_init__(self) -> None:
        validate_identifier(self.name, "name")
        _validate_location(self.location)
        if not isinstance(self.file_pattern, str) or not self.file_pattern.strip():
            raise ValueError("file_pattern must be a non-empty string")


def load_sources(path: str | Path) -> tuple[SourceConfig, ...]:
    """Load every source in a YAML file, or raise ConfigError.

    An explicit empty list is valid. A missing or unknown key is an error, so a
    typo cannot silently drop a source or a setting.
    """
    try:
        document = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as error:
        raise ConfigError(f"{path}: cannot read configuration: {error}") from error
    except yaml.YAMLError as error:
        # The parser's message quotes the file, which may hold a secret. Report
        # only the position, and drop the original error from the traceback.
        mark = getattr(error, "problem_mark", None)
        position = f" at line {mark.line + 1}, column {mark.column + 1}" if mark else ""
        raise ConfigError(f"{path}: invalid YAML{position}") from None

    if not isinstance(document, dict) or set(document) != {"sources"}:
        raise ConfigError(f"{path}: expected exactly one top-level key, 'sources'")
    entries = document["sources"]
    if not isinstance(entries, list):
        raise ConfigError(f"{path}: 'sources' must be a list")

    sources = tuple(
        _parse_source(entry, f"{path}: sources[{index}]") for index, entry in enumerate(entries)
    )
    names = [source.name for source in sources]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise ConfigError(f"{path}: duplicate source names: {', '.join(duplicates)}")
    return sources


def _parse_source(entry: Any, label: str) -> SourceConfig:
    if not isinstance(entry, dict):
        raise ConfigError(f"{label}: must be a mapping")
    try:
        return SourceConfig(**entry)
    except (TypeError, ValueError) as error:
        # TypeError covers missing and unknown keys.
        raise ConfigError(f"{label}: {error}") from error


def _validate_location(location: object) -> None:
    """Require an absolute URI without embedded credentials.

    Messages never include the location, because it may hold a secret.
    """
    if not isinstance(location, str):
        raise ValueError("location must be a string")
    try:
        uri = urlsplit(location)
    except ValueError:
        raise ValueError("location is not a valid URI") from None
    if not uri.scheme or not uri.netloc:
        raise ValueError("location must be an absolute URI such as s3://bucket/path")
    # abfss://container@account is legitimate, so only a password is rejected.
    # Query strings are rejected because they carry SAS tokens and signed URLs.
    if uri.password is not None or uri.query:
        raise ValueError("location must not contain credentials or a query string")
