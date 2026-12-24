"""Load step: build the DuckDB warehouse (bronze -> silver -> gold). Idempotent."""

import logging
from pathlib import Path

import duckdb
import pandas as pd

from vgsales.config import SQL_DIR, WAREHOUSE
from vgsales.quality import DataQualityError

logger = logging.getLogger(__name__)

GOLD_TABLES = ["dim_platform", "dim_genre", "dim_publisher", "dim_game", "fact_sales"]


def run_sql_file(con: duckdb.DuckDBPyConnection, path: Path) -> duckdb.DuckDBPyConnection:
    """Execute one SQL file and return the connection (use .df() on it for query results)."""
    return con.execute(path.read_text())


def load_bronze(bronze: pd.DataFrame, db_path: Path = WAREHOUSE) -> None:
    """Write the raw data as-is, before any checks, so a failed run can be inspected."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path))
    try:
        con.execute("CREATE SCHEMA IF NOT EXISTS bronze")
        con.register("bronze_df", bronze)
        con.execute("CREATE OR REPLACE TABLE bronze.vgsales AS SELECT * FROM bronze_df")
    finally:
        con.close()


def check_fact_matches_silver(con: duckdb.DuckDBPyConnection) -> None:
    """Raise DataQualityError if the dimension joins lost or duplicated any sales rows."""
    silver_rows = con.execute("SELECT COUNT(*) FROM silver.vgsales").fetchone()[0]
    fact_rows = con.execute("SELECT COUNT(*) FROM gold.fact_sales").fetchone()[0]
    if silver_rows != fact_rows:
        raise DataQualityError(f"{silver_rows} silver rows became {fact_rows} fact rows")


def build_warehouse(
    silver: pd.DataFrame, db_path: Path = WAREHOUSE, sql_dir: Path = SQL_DIR
) -> None:
    """Write the silver table, then run sql/gold/*.sql in order.

    Every statement is CREATE OR REPLACE, so running this twice gives the same result. It all
    happens in one transaction, so a failure leaves the last good silver and gold in place.
    """
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path))
    try:
        con.register("silver_df", silver)
        con.begin()
        for schema in ("silver", "gold"):
            con.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
        con.execute("CREATE OR REPLACE TABLE silver.vgsales AS SELECT * FROM silver_df")
        for path in sorted((sql_dir / "gold").glob("*.sql")):
            logger.info("Running %s", path.name)
            run_sql_file(con, path)
        check_fact_matches_silver(con)
        con.commit()  # closing without this rolls everything back
        for table in GOLD_TABLES:
            count = con.execute(f"SELECT COUNT(*) FROM gold.{table}").fetchone()[0]
            logger.info("gold.%s: %d rows", table, count)
    finally:
        con.close()
