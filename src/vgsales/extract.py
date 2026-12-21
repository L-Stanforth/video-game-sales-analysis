"""Extract step: read the raw CSV and fail loudly if it is not what we expect."""

import logging
from pathlib import Path

import pandas as pd

from vgsales.config import EXPECTED_COLUMNS, RAW_CSV

logger = logging.getLogger(__name__)


class DataLoadError(Exception):
    """Raised when the raw data file is missing, empty or has the wrong columns."""


def load_raw(path: Path = RAW_CSV) -> pd.DataFrame:
    """Read the raw CSV unchanged, checking that all expected columns are present."""
    if not path.is_file():
        raise DataLoadError(f"Raw data file not found: {path}. Run `vgsales download` first.")
    try:
        data = pd.read_csv(path)
    except pd.errors.EmptyDataError as exc:
        raise DataLoadError(f"Raw data file is empty: {path}") from exc
    if data.empty:
        raise DataLoadError(f"Raw data file has no rows: {path}")
    missing = [column for column in EXPECTED_COLUMNS if column not in data.columns]
    if missing:
        raise DataLoadError(f"Raw data is missing columns: {missing}")
    logger.info("Extracted %d rows from %s", len(data), path)
    return data[EXPECTED_COLUMNS]
