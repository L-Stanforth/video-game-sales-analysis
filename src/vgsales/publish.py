"""Publish step: copy the gold star schema from DuckDB to SQL Server or Azure SQL."""

import logging
import os
from pathlib import Path

import duckdb

from vgsales.config import SQL_DIR, WAREHOUSE
from vgsales.load import GOLD_TABLES

logger = logging.getLogger(__name__)

CONNECTION_VARIABLE = "VGSALES_SQLSERVER"


class PublishError(Exception):
    """Raised when the gold layer can't be published."""


def publish(db_path: Path = WAREHOUSE, sql_dir: Path = SQL_DIR) -> dict[str, int]:
    """Replace the gold tables and views on the server. Returns the rows written per table.

    This is a full refresh in one transaction: running it twice gives the same result, and a
    failure leaves the previous version in place.
    """
    # The connection string holds a password, so it only ever comes from the environment.
    target = os.environ.get(CONNECTION_VARIABLE)
    if not target:
        raise PublishError(f"Set {CONNECTION_VARIABLE} to a connection string (see .env.example)")
    if not db_path.is_file():
        raise PublishError(f"Warehouse not found: {db_path}. Run `vgsales run` first.")

    import mssql_python  # slow to import, and the other commands don't need it

    def run_script(path: Path) -> None:
        cursor.execute(path.read_text())
        while cursor.nextset():  # an error in a later statement only shows up when it's reached
            pass

    counts: dict[str, int] = {}
    source = duckdb.connect(str(db_path), read_only=True)
    try:
        server = mssql_python.connect(target)
        try:
            cursor = server.cursor()
            run_script(sql_dir / "sqlserver" / "tables.sql")
            for table in GOLD_TABLES:  # dimensions first, then the fact table
                result = source.execute(f"SELECT * FROM gold.{table}")
                columns = [column[0] for column in result.description]
                rows = result.fetchall()
                # Not bulkcopy(): it commits on its own connection, so it can't be rolled back.
                cursor.executemany(
                    f"INSERT INTO gold.{table} ({', '.join(columns)}) "
                    f"VALUES ({', '.join('?' for _ in columns)})",
                    rows,
                )
                counts[table] = len(rows)
                logger.info("gold.%s: %d rows", table, len(rows))
            for path in sorted((sql_dir / "sqlserver" / "views").glob("*.sql")):
                run_script(path)
            server.commit()  # closing without this rolls everything back
        finally:
            server.close()
    except mssql_python.Error as exc:
        raise PublishError(f"Publishing to SQL Server failed: {exc}") from exc
    finally:
        source.close()
    logger.info("Published %d tables", len(counts))
    return counts
