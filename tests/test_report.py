import pandas as pd

from vgsales.load import build_warehouse
from vgsales.report import generate_report, to_markdown_table


def test_markdown_table():
    table = to_markdown_table(pd.DataFrame({"a": [1], "b": ["x"]}))
    assert table.splitlines() == ["| a | b |", "| --- | --- |", "| 1 | x |"]


def test_generate_report_writes_findings_and_figures(silver_df, tmp_path):
    db_path = tmp_path / "r.duckdb"
    build_warehouse(silver_df, db_path=db_path)
    findings = generate_report(db_path, tmp_path / "reports")
    assert "2006" in findings.read_text()
    assert len(list((tmp_path / "reports" / "figures").glob("*.png"))) == 3
