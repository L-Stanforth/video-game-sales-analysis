"""Load step: build the DuckDB warehouse (bronze -> silver -> gold). Idempotent."""

import logging
from pathlib import Path

import duckdb
import pandas as pd

from vgsales.config import SQL_DIR, WAREHOUSE

logger = logging.getLogger(__name__)

GOLD_TABLES = ["dim_platform", "dim_genre", "dim_publisher", "dim_game", "fact_sales"]


def run_sql_file(con: duckdb.DuckDBPyConnection, path: Path) -> duckdb.DuckDBPyConnection:
    """Execute one SQL file and return the connection (use .df() on it for query results)."""
    return con.execute(path.read_text())


def build_warehouse(
    bronze: pd.DataFrame,
    silver: pd.DataFrame,
    db_path: Path = WAREHOUSE,
    sql_dir: Path = SQL_DIR,
) -> None:
    """Write bronze and silver tables, then run sql/gold/*.sql in order.

    Every statement is CREATE OR REPLACE, so running this twice gives the same result.
    """
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path))
    try:
        for schema in ("bronze", "silver", "gold"):
            con.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
        con.register("bronze_df", bronze)
        con.register("silver_df", silver)
        con.execute("CREATE OR REPLACE TABLE bronze.vgsales AS SELECT * FROM bronze_df")
        con.execute("CREATE OR REPLACE TABLE silver.vgsales AS SELECT * FROM silver_df")
        for path in sorted((sql_dir / "gold").glob("*.sql")):
            logger.info("Running %s", path.name)
            run_sql_file(con, path)
        for table in GOLD_TABLES:
            count = con.execute(f"SELECT COUNT(*) FROM gold.{table}").fetchone()[0]
            logger.info("gold.%s: %d rows", table, count)
    finally:
        con.close()
