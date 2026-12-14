import traceback
from pathlib import Path

import pytest

from customer_data_pipeline.common.config import ConfigError, SourceConfig, load_sources

REPO_ROOT = Path(__file__).parents[2]


@pytest.fixture
def write_config(tmp_path):
    def write(text: str) -> Path:
        path = tmp_path / "sources.yml"
        path.write_text(text, encoding="utf-8")
        return path

    return write


def test_loads_sources_and_applies_the_default_pattern(write_config):
    path = write_config(
        """
        sources:
          - name: crm
            location: s3://bucket/crm
          - name: billing
            location: abfss://container@account.dfs.core.windows.net/billing
            file_pattern: "billing_*.csv"
        """
    )

    assert load_sources(path) == (
        SourceConfig(name="crm", location="s3://bucket/crm", file_pattern="*.csv"),
        SourceConfig(
            name="billing",
            location="abfss://container@account.dfs.core.windows.net/billing",
            file_pattern="billing_*.csv",
        ),
    )


@pytest.mark.parametrize("environment", ["dev", "test", "prod"])
def test_committed_configuration_is_valid(environment):
    load_sources(REPO_ROOT / "config" / environment / "sources.yml")


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("", "top-level key"),
        ("[]", "top-level key"),
        ("source: []", "top-level key"),
        ("sources: []\nextra: 1", "top-level key"),
        ("sources:", "must be a list"),
        ("sources: {name: crm}", "must be a list"),
        ("sources: [crm]", r"sources\[0\]: must be a mapping"),
        ("sources: [", "invalid YAML at line 1"),
        ("sources: [{name: crm}]", "location"),
        ("sources: [{location: 's3://b/p'}]", "name"),
        ("sources: [{name: crm, location: 's3://b/p', patern: x}]", "patern"),
        ("sources: [{name: CRM Feed, location: 's3://b/p'}]", "name must be"),
        ("sources: [{name: crm, location: 5}]", "location must be a string"),
        ("sources: [{name: crm, location: /local/path}]", "absolute URI"),
        ("sources: [{name: crm, location: 's3://b/p', file_pattern: ' '}]", "file_pattern"),
        ("sources: [{name: crm, location: 's3://b/p', file_pattern: 5}]", "file_pattern"),
    ],
)
def test_invalid_configuration_is_rejected(write_config, text, message):
    with pytest.raises(ConfigError, match=message):
        load_sources(write_config(text))


def test_missing_file_is_rejected(tmp_path):
    with pytest.raises(ConfigError, match="cannot read"):
        load_sources(tmp_path / "absent.yml")


def test_duplicate_names_are_rejected(write_config):
    entry = "{name: crm, location: 's3://b/p'}"

    with pytest.raises(ConfigError, match="duplicate source names: crm"):
        load_sources(write_config(f"sources: [{entry}, {entry}]"))


@pytest.mark.parametrize(
    "location",
    ["sftp://user:hunter2@host/path", "https://host/path?sig=hunter2"],
)
def test_embedded_credentials_are_rejected_without_being_echoed(write_config, location):
    with pytest.raises(ConfigError, match="must not contain credentials") as caught:
        load_sources(write_config(f"sources: [{{name: crm, location: '{location}'}}]"))

    assert "hunter2" not in str(caught.value)


def test_yaml_errors_do_not_echo_file_contents(write_config):
    path = write_config("sources:\n  - location: 's3://user:hunter2@bucket/path' oops\n")

    with pytest.raises(ConfigError, match="invalid YAML at line 2") as caught:
        load_sources(path)

    assert "hunter2" not in "".join(traceback.format_exception(caught.value))
