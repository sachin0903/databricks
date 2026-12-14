from pathlib import Path

import yaml

from customer_data_pipeline.common.naming import Namespace

REPO_ROOT = Path(__file__).parents[2]


def _load(relative_path: str) -> dict:
    return yaml.safe_load((REPO_ROOT / relative_path).read_text(encoding="utf-8"))


def test_deployed_names_match_the_code_defaults():
    resources = _load("resources/storage.yml")["resources"]
    defaults = Namespace(catalog="any")

    assert {schema["name"] for schema in resources["schemas"].values()} == {
        defaults.raw_schema,
        defaults.bronze_schema,
        defaults.silver_schema,
        defaults.gold_schema,
    }
    assert resources["volumes"]["raw_files"]["name"] == defaults.raw_volume


def test_every_production_data_resource_is_protected_from_deletion():
    resources = _load("resources/storage.yml")["resources"]
    overrides = _load("databricks.yml")["targets"]["prod"]["resources"]

    for kind, items in resources.items():
        for key in items:
            assert overrides[kind][key]["lifecycle"]["prevent_destroy"] is True
