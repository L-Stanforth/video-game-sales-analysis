"""The live tests publish the real warehouse, so they need a server and `vgsales run` first."""

import os
import shutil

import duckdb
import pandas as pd
import pytest

from vgsales import cli
from vgsales.config import WAREHOUSE
from vgsales.load import GOLD_TABLES
from vgsales.publish import CONNECTION_VARIABLE, PublishError, publish
from vgsales.report import ANALYSES, run_analysis

needs_server = pytest.mark.skipif(
    not os.environ.get(CONNECTION_VARIABLE), reason=f"{CONNECTION_VARIABLE} is not set"
)


def _server_query(sql: str) -> pd.DataFrame:
    import mssql_python

    connection = mssql_python.connect(os.environ[CONNECTION_VARIABLE])
    try:
        cursor = connection.cursor()
        cursor.execute(sql)
        names = [column[0] for column in cursor.description]
        return pd.DataFrame([tuple(row) for row in cursor.fetchall()], columns=names)
    finally:
        connection.close()


def _server_counts() -> dict[str, int]:
    return {
        table: int(_server_query(f"SELECT COUNT(*) AS n FROM gold.{table}")["n"][0])
        for table in GOLD_TABLES
    }


def _comparable(frame: pd.DataFrame) -> pd.DataFrame:
    """Same row order and plain numbers, so only the values are compared."""
    key = frame.columns[0]
    numbers = frame.drop(columns=key).astype(float)
    return numbers.set_axis(frame[key], axis="index").sort_index()


def test_missing_connection_string_is_explained(monkeypatch, caplog):
    monkeypatch.delenv(CONNECTION_VARIABLE, raising=False)
    assert cli.main(["publish"]) == 1
    assert CONNECTION_VARIABLE in caplog.text


def test_missing_warehouse_is_explained(monkeypatch, tmp_path):
    monkeypatch.setenv(CONNECTION_VARIABLE, "Server=unused")
    with pytest.raises(PublishError, match="vgsales run"):
        publish(tmp_path / "missing.duckdb")


@needs_server
def test_publishing_twice_gives_the_same_row_counts():
    first = publish()
    assert publish() == first == _server_counts()
    assert first["fact_sales"] == 16598


@needs_server
@pytest.mark.parametrize("name", ANALYSES)
def test_views_match_the_duckdb_analyses(name):
    publish()
    with duckdb.connect(str(WAREHOUSE), read_only=True) as con:
        expected = run_analysis(con, name)
    actual = _server_query(f"SELECT * FROM gold.vw_{name}")
    pd.testing.assert_frame_equal(
        _comparable(actual), _comparable(expected), check_index_type=False
    )


@needs_server
def test_failed_publish_keeps_the_previous_version(tmp_path):
    before = publish()
    broken = tmp_path / "broken.duckdb"
    shutil.copy(WAREHOUSE, broken)
    with duckdb.connect(str(broken)) as con:
        con.execute("UPDATE gold.fact_sales SET game_key = -1 WHERE sales_rank = 1")
    with pytest.raises(PublishError, match="fk_fact_sales_game"):
        publish(broken)
    assert _server_counts() == before
