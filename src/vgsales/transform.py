"""Transform step: pure pandas functions that turn the raw frame into the silver frame."""

import pandas as pd

from vgsales.config import INCOMPLETE_YEAR_FROM

TEXT_COLUMNS = ["Name", "Platform", "Genre", "Publisher"]


def strip_text(data: pd.DataFrame) -> pd.DataFrame:
    """Strip leading/trailing whitespace from text columns."""
    result = data.copy()
    for column in TEXT_COLUMNS:
        result[column] = result[column].astype("string").str.strip()
    return result


def clean_year(data: pd.DataFrame) -> pd.DataFrame:
    """Convert Year to nullable Int64. Unknown years stay as <NA>, not a 0 placeholder."""
    result = data.copy()
    result["Year"] = pd.to_numeric(result["Year"], errors="coerce").astype("Int64")
    return result


def fill_publisher(data: pd.DataFrame) -> pd.DataFrame:
    """Replace missing or blank publishers with 'Unknown'."""
    result = data.copy()
    publisher = result["Publisher"].astype("string").str.strip()
    result["Publisher"] = publisher.mask(publisher == "").fillna("Unknown")
    return result


def flag_incomplete_year(data: pd.DataFrame, from_year: int = INCOMPLETE_YEAR_FROM) -> pd.DataFrame:
    """Add is_incomplete_year: True when Year >= from_year (False when Year is unknown)."""
    result = data.copy()
    result["is_incomplete_year"] = (result["Year"] >= from_year).fillna(False).astype(bool)
    return result


def clean(data: pd.DataFrame) -> pd.DataFrame:
    """Run every cleaning step and return the silver-layer frame."""
    return flag_incomplete_year(fill_publisher(clean_year(strip_text(data))))
