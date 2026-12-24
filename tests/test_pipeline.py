"""End-to-end guard behaviour of the pipeline, on the small fixture and a temporary warehouse."""

import duckdb
import pytest

from vgsales import pipeline
from vgsales.quality import DataQualityError


def test_bronze_is_kept_when_quality_checks_fail(raw_df, tmp_path, monkeypatch):
    raw_df.loc[0, "NA_Sales"] = -1.0
    db_path = tmp_path / "failed.duckdb"
    monkeypatch.setattr(pipeline.extract, "load_raw", lambda: raw_df)

    with pytest.raises(DataQualityError, match="negative"):
        pipeline.run(db_path=db_path)

    with duckdb.connect(str(db_path), read_only=True) as con:
        assert con.execute("SELECT COUNT(*) FROM bronze.vgsales").fetchone()[0] == len(raw_df)
        gold = "SELECT COUNT(*) FROM duckdb_tables() WHERE schema_name = 'gold'"
        assert con.execute(gold).fetchone()[0] == 0
