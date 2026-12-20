import duckdb

from vgsales.config import SQL_DIR
from vgsales.load import build_warehouse
from vgsales.report import generate_report, to_markdown_table


def test_markdown_table():
    import pandas as pd

    table = to_markdown_table(pd.DataFrame({"a": [1], "b": ["x"]}))
    assert table.splitlines() == ["| a | b |", "| --- | --- |", "| 1 | x |"]


def test_generate_report_writes_findings_and_figures(raw_df, silver_df, tmp_path):
    db_path = tmp_path / "r.duckdb"
    build_warehouse(raw_df, silver_df, db_path=db_path, sql_dir=SQL_DIR)
    findings = generate_report(
        db_path, tmp_path / "reports", tmp_path / "reports" / "figs", SQL_DIR
    )
    assert "2006" in findings.read_text()
    assert len(list((tmp_path / "reports" / "figs").glob("*.png"))) == 3
    duckdb.connect(str(db_path)).close()
