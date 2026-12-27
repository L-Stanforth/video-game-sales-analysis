"""Project-wide paths and constants. Paths are resolved from this file, never the cwd."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_CSV = PROJECT_ROOT / "data" / "raw" / "vgsales.csv"
WAREHOUSE = PROJECT_ROOT / "data" / "processed" / "vgsales.duckdb"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
SQL_DIR = PROJECT_ROOT / "sql"

# The dataset was scraped from vgchartz.com part-way through 2016: 2016 itself is only partly
# covered (about 70m sales against 260m+ in 2015) and later years are barely populated.
INCOMPLETE_YEAR_FROM = 2016

EXPECTED_COLUMNS = [
    "Rank",
    "Name",
    "Platform",
    "Year",
    "Genre",
    "Publisher",
    "NA_Sales",
    "EU_Sales",
    "JP_Sales",
    "Other_Sales",
    "Global_Sales",
]
TEXT_COLUMNS = ["Name", "Platform", "Genre", "Publisher"]
SALES_COLUMNS = ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales", "Global_Sales"]
