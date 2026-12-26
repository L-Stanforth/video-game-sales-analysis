import duckdb
import pytest

from vgsales.config import SQL_DIR
from vgsales.load import GOLD_TABLES, build_warehouse, load_bronze
from vgsales.quality import DataQualityError
from vgsales.report import run_analysis


@pytest.fixture
def db_path(raw_df, silver_df, tmp_path):
    path = tmp_path / "test.duckdb"
    load_bronze(raw_df, db_path=path)
    build_warehouse(silver_df, db_path=path, sql_dir=SQL_DIR)
    return path


def _query(path, sql):
    con = duckdb.connect(str(path), read_only=True)
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()


def test_fact_rows_equal_silver_rows(db_path, silver_df):
    assert _query(db_path, "SELECT COUNT(*) FROM gold.fact_sales")[0][0] == len(silver_df)
    assert _query(db_path, "SELECT COUNT(*) FROM silver.vgsales")[0][0] == len(silver_df)


def test_bronze_is_raw_as_is(db_path):
    # Bronze keeps the untouched values, including the padded name and null publisher.
    assert _query(db_path, "SELECT Name FROM bronze.vgsales WHERE Rank = 1")[0][0] == " Game A "
    assert _query(db_path, "SELECT Publisher FROM bronze.vgsales WHERE Rank = 3")[0][0] is None


@pytest.mark.parametrize(
    ("table", "key"),
    [
        ("dim_platform", "platform_key"),
        ("dim_genre", "genre_key"),
        ("dim_publisher", "publisher_key"),
        ("dim_game", "game_key"),
    ],
)
def test_dimension_keys_are_unique(db_path, table, key):
    total, distinct = _query(db_path, f"SELECT COUNT(*), COUNT(DISTINCT {key}) FROM gold.{table}")[
        0
    ]
    assert total == distinct > 0


def test_fact_has_no_orphan_keys(db_path):
    orphans = _query(
        db_path,
        """
        SELECT COUNT(*) FROM gold.fact_sales AS fact
        LEFT JOIN gold.dim_game AS game ON fact.game_key = game.game_key
        WHERE game.game_key IS NULL
        """,
    )[0][0]
    assert orphans == 0


def test_unknown_year_game_kept_with_null_year(db_path):
    rows = _query(db_path, "SELECT release_year FROM gold.dim_game WHERE game_name = 'Game D'")
    assert rows == [(None,)]


def test_running_twice_is_idempotent(silver_df, tmp_path):
    path = tmp_path / "twice.duckdb"
    counts = []
    for _ in range(2):
        build_warehouse(silver_df, db_path=path, sql_dir=SQL_DIR)
        counts.append([_query(path, f"SELECT COUNT(*) FROM gold.{t}")[0][0] for t in GOLD_TABLES])
    assert counts[0] == counts[1]


def test_lost_fact_row_stops_the_build_and_keeps_the_last_good_gold(db_path, silver_df):
    broken = silver_df.copy()
    broken.loc[0, "Genre"] = None  # NULL never matches in the join, so the fact row vanishes
    with pytest.raises(DataQualityError, match="6 silver rows.*5 fact rows"):
        build_warehouse(broken, db_path=db_path, sql_dir=SQL_DIR)
    assert _query(db_path, "SELECT COUNT(*) FROM gold.fact_sales")[0][0] == len(silver_df)
    assert _query(db_path, "SELECT COUNT(Genre) FROM silver.vgsales")[0][0] == len(silver_df)


def test_best_year_sql_on_fixture(db_path):
    con = duckdb.connect(str(db_path), read_only=True)
    try:
        result = run_analysis(con, "best_year").iloc[0]
    finally:
        con.close()
    assert result["top_year"] == 2006
    assert result["top_year_global_sales_m"] == pytest.approx(24.0)
    assert result["unknown_year_games"] == 1
    assert result["unknown_year_global_sales_m"] == pytest.approx(3.5)


def test_best_year_ignores_incomplete_years(raw_df, tmp_path):
    from vgsales.transform import clean

    raw_df.loc[4, "Global_Sales"] = 500.0  # the 2017 game would win if not excluded
    path = tmp_path / "incomplete.duckdb"
    build_warehouse(clean(raw_df), db_path=path, sql_dir=SQL_DIR)
    con = duckdb.connect(str(path), read_only=True)
    try:
        assert run_analysis(con, "best_year").iloc[0]["top_year"] == 2006
    finally:
        con.close()


@pytest.mark.parametrize("name", ["genre_by_region", "platform_lifecycle", "publisher_share"])
def test_other_analyses_run(db_path, name):
    con = duckdb.connect(str(db_path), read_only=True)
    try:
        assert len(run_analysis(con, name)) > 0
    finally:
        con.close()
