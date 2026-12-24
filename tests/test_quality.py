import pytest

from vgsales import quality
from vgsales.quality import DataQualityError


def test_good_data_passes(silver_df):
    assert quality.run_checks(silver_df) == []
    quality.validate(silver_df)


def test_duplicate_rank_caught(silver_df):
    silver_df.loc[1, "Rank"] = 1
    assert quality.check_rank_unique(silver_df)


def test_null_rank_caught(silver_df):
    silver_df["Rank"] = silver_df["Rank"].astype("float")
    silver_df.loc[0, "Rank"] = None
    assert quality.check_rank_unique(silver_df)


def test_negative_sales_caught(silver_df):
    silver_df.loc[0, "NA_Sales"] = -1.0
    assert quality.check_sales_non_negative(silver_df)


def test_global_mismatch_caught(silver_df):
    silver_df.loc[0, "Global_Sales"] = 99.0
    assert quality.check_global_matches_regions(silver_df)


def test_global_within_rounding_passes(silver_df):
    silver_df.loc[0, "Global_Sales"] += 0.02
    assert quality.check_global_matches_regions(silver_df) == []


def test_year_out_of_range_caught(silver_df):
    silver_df.loc[0, "Year"] = 1850
    assert quality.check_year_range(silver_df)


def test_unknown_year_allowed(silver_df):
    assert quality.check_year_range(silver_df) == []


@pytest.mark.parametrize("column", ["Name", "Platform", "Genre", "Publisher"])
@pytest.mark.parametrize("value", [None, ""])
def test_missing_text_caught(silver_df, column, value):
    silver_df.loc[0, column] = value
    assert quality.run_checks(silver_df) == [f"{column} has 1 missing or blank values"]


def test_validate_raises_on_failure(silver_df):
    silver_df.loc[0, "NA_Sales"] = -1.0
    with pytest.raises(DataQualityError):
        quality.validate(silver_df)
