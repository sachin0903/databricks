from datetime import date

import pytest

from customer_data_pipeline.common.naming import Namespace


def test_table_names_use_the_layer_schema():
    namespace = Namespace(catalog="customer_dev")

    assert namespace.raw_table("files") == "customer_dev.raw.files"
    assert namespace.bronze_table("customers") == "customer_dev.bronze.customers"
    assert namespace.silver_table("customers") == "customer_dev.silver.customers"
    assert namespace.gold_table("customers") == "customer_dev.gold.customers"


def test_schema_names_can_carry_a_development_prefix():
    namespace = Namespace(catalog="customer_dev", bronze_schema="dev_someone_bronze")

    assert namespace.bronze_table("customers") == "customer_dev.dev_someone_bronze.customers"


def test_raw_path_is_organised_by_source_and_ingestion_date():
    path = Namespace(catalog="customer_dev").raw_path("crm", date(2026, 1, 5))

    assert path == "/Volumes/customer_dev/raw/files/crm/ingestion_date=2026-01-05"


@pytest.mark.parametrize(
    "bad",
    ["", "Upper", "1st", "has space", "a.b", "a-b", "../up", "x;drop", "a\n", "a" * 256, None],
)
def test_unsafe_identifiers_are_rejected(bad):
    with pytest.raises(ValueError, match="catalog must be"):
        Namespace(catalog=bad)
    with pytest.raises(ValueError, match="table must be"):
        Namespace(catalog="ok").bronze_table(bad)
    with pytest.raises(ValueError, match="source must be"):
        Namespace(catalog="ok").raw_path(bad, date(2026, 1, 5))
