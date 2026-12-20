import pandas as pd

from vgsales.transform import clean, clean_year, fill_publisher, flag_incomplete_year, strip_text


def test_year_is_nullable_int_with_no_zero_placeholder(raw_df):
    result = clean_year(raw_df)
    assert str(result["Year"].dtype) == "Int64"
    assert result["Year"].isna().sum() == 1
    assert (result["Year"].dropna() == 0).sum() == 0


def test_missing_publisher_becomes_unknown(raw_df):
    result = fill_publisher(raw_df)
    assert result["Publisher"].isna().sum() == 0
    assert result.loc[2, "Publisher"] == "Unknown"


def test_blank_publisher_becomes_unknown():
    frame = pd.DataFrame({"Publisher": ["  ", "Sega"]})
    assert fill_publisher(frame)["Publisher"].tolist() == ["Unknown", "Sega"]


def test_text_is_stripped(raw_df):
    assert strip_text(raw_df).loc[0, "Name"] == "Game A"


def test_incomplete_year_flag(silver_df):
    flags = dict(zip(silver_df["Rank"], silver_df["is_incomplete_year"], strict=True))
    assert flags[5]
    assert not flags[1]
    assert not flags[4]  # unknown year is not flagged as incomplete


def test_flag_dtype_is_bool(silver_df):
    assert silver_df["is_incomplete_year"].dtype == bool


def test_clean_does_not_mutate_input(raw_df):
    before = raw_df.copy()
    clean(raw_df)
    pd.testing.assert_frame_equal(raw_df, before)
