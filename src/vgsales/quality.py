"""Data quality checks. Each check returns a list of human-readable failures."""

import logging

import pandas as pd

from vgsales.config import SALES_COLUMNS

logger = logging.getLogger(__name__)

# Each sales figure is rounded to 2 decimal places (max error 0.005), so the sum of four
# regions can differ from the rounded Global_Sales by at most 0.02. On the real data the
# largest gap is exactly 0.02, so 0.025 passes it with a margin and still catches real errors.
SALES_TOLERANCE = 0.025
# These become dimension keys, and a NULL key would drop the row from the fact table joins.
REQUIRED_TEXT = ["Name", "Platform", "Genre", "Publisher"]
MIN_YEAR = 1980
MAX_YEAR = 2020


class DataQualityError(Exception):
    """Raised when one or more data quality checks fail."""


def check_rank_unique(data: pd.DataFrame) -> list[str]:
    """Rank must be present and unique."""
    failures = []
    if data["Rank"].isna().any():
        failures.append(f"Rank has {int(data['Rank'].isna().sum())} null values")
    duplicates = int(data["Rank"].dropna().duplicated().sum())
    if duplicates:
        failures.append(f"Rank has {duplicates} duplicate values")
    return failures


def check_required_text(data: pd.DataFrame) -> list[str]:
    """Text columns that become dimension keys must not be missing or blank."""
    failures = []
    for column in REQUIRED_TEXT:
        missing = int((data[column].isna() | (data[column] == "")).sum())
        if missing:
            failures.append(f"{column} has {missing} missing or blank values")
    return failures


def check_sales_non_negative(data: pd.DataFrame) -> list[str]:
    """Sales columns must not contain negative values."""
    failures = []
    for column in SALES_COLUMNS:
        negatives = int((data[column] < 0).sum())
        if negatives:
            failures.append(f"{column} has {negatives} negative values")
    return failures


def check_global_matches_regions(
    data: pd.DataFrame, tolerance: float = SALES_TOLERANCE
) -> list[str]:
    """Global_Sales must equal NA+EU+JP+Other within the rounding tolerance."""
    regions = data[["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"]].sum(axis=1)
    mismatched = int(((data["Global_Sales"] - regions).abs() > tolerance).sum())
    if mismatched:
        return [f"{mismatched} rows where Global_Sales differs from regional sum by > {tolerance}"]
    return []


def check_year_range(data: pd.DataFrame) -> list[str]:
    """Known years must fall between MIN_YEAR and MAX_YEAR (unknown years are allowed)."""
    years = data["Year"].dropna()
    outside = int(((years < MIN_YEAR) | (years > MAX_YEAR)).sum())
    if outside:
        return [f"{outside} rows have Year outside {MIN_YEAR}-{MAX_YEAR}"]
    return []


def run_checks(data: pd.DataFrame) -> list[str]:
    """Run all checks and return every failure message."""
    failures: list[str] = []
    for check in (
        check_rank_unique,
        check_required_text,
        check_sales_non_negative,
        check_global_matches_regions,
        check_year_range,
    ):
        failures.extend(check(data))
    return failures


def validate(data: pd.DataFrame) -> None:
    """Raise DataQualityError if any check fails; otherwise log success."""
    failures = run_checks(data)
    if failures:
        raise DataQualityError("; ".join(failures))
    logger.info("All data quality checks passed (%d rows)", len(data))
