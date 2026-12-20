import pytest

from vgsales.config import EXPECTED_COLUMNS
from vgsales.extract import DataLoadError, load_raw


def test_missing_file_raises(tmp_path):
    with pytest.raises(DataLoadError, match="not found"):
        load_raw(tmp_path / "nope.csv")


def test_empty_file_raises(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("")
    with pytest.raises(DataLoadError, match="empty"):
        load_raw(path)


def test_header_only_raises(tmp_path):
    path = tmp_path / "header.csv"
    path.write_text(",".join(EXPECTED_COLUMNS) + "\n")
    with pytest.raises(DataLoadError, match="no rows"):
        load_raw(path)


def test_missing_columns_raise(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("Rank,Name\n1,Foo\n")
    with pytest.raises(DataLoadError, match="missing columns"):
        load_raw(path)


def test_valid_file_loads(raw_df, tmp_path):
    path = tmp_path / "ok.csv"
    raw_df.to_csv(path, index=False)
    assert len(load_raw(path)) == len(raw_df)
