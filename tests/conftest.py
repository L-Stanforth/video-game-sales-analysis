"""Shared small in-memory fixtures. Tests never need the full CSV."""

import pandas as pd
import pytest

from vgsales.config import EXPECTED_COLUMNS


@pytest.fixture
def raw_df() -> pd.DataFrame:
    """Raw-style frame: float Year with NaN, null publisher, padded text, an incomplete year."""
    rows = [
        [1, " Game A ", "Wii", 2006.0, "Sports", "Nintendo", 10.0, 5.0, 2.0, 1.0, 18.0],
        [2, "Game B", "NES", 1985.0, "Platform", "Nintendo", 6.0, 1.0, 3.0, 0.5, 10.5],
        [3, "Game C", "PS2", 2006.0, "Sports", None, 3.0, 2.0, 0.0, 1.0, 6.0],
        [4, "Game D", "PS2", None, "Action", "Sony", 2.0, 1.0, 0.0, 0.5, 3.5],
        [5, "Game E", "PS4", 2017.0, "Action", "Sony", 1.0, 1.0, 0.0, 0.2, 2.2],
        [6, "Game F", "Wii", 1985.0, "Platform", "Nintendo", 1.0, 0.0, 1.0, 0.0, 2.0],
    ]
    return pd.DataFrame(rows, columns=EXPECTED_COLUMNS)


@pytest.fixture
def silver_df(raw_df: pd.DataFrame) -> pd.DataFrame:
    """The raw fixture after cleaning."""
    from vgsales.transform import clean

    return clean(raw_df)
