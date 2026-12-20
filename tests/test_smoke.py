import pytest

from vgsales.config import RAW_CSV
from vgsales.extract import load_raw
from vgsales.quality import validate
from vgsales.transform import clean


@pytest.mark.slow
def test_real_csv_loads_cleans_and_passes_quality():
    silver = clean(load_raw(RAW_CSV))
    validate(silver)
    assert len(silver) == 16598
    assert silver["Year"].isna().sum() == 271
    assert silver["Publisher"].isna().sum() == 0
