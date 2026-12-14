import pytest
from delta.tables import DeltaTable

pytestmark = pytest.mark.spark


def test_delta_merge_works_and_is_repeatable(spark, tmp_path):
    """Smoke test: the local Spark and Delta versions work together."""
    path = str(tmp_path / "table")
    spark.createDataFrame([(1, "old"), (2, "same")], "id INT, value STRING").write.format(
        "delta"
    ).save(path)
    updates = spark.createDataFrame([(1, "new"), (3, "added")], "id INT, value STRING")

    for _ in range(2):
        (
            DeltaTable.forPath(spark, path)
            .alias("target")
            .merge(updates.alias("source"), "target.id = source.id")
            .whenMatchedUpdateAll()
            .whenNotMatchedInsertAll()
            .execute()
        )

    rows = spark.read.format("delta").load(path).orderBy("id").collect()
    assert [tuple(row) for row in rows] == [(1, "new"), (2, "same"), (3, "added")]
