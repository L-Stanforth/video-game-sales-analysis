# Video Game Sales Analysis

[![CI](https://github.com/L-Stanforth/video-game-sales-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/L-Stanforth/video-game-sales-analysis/actions/workflows/ci.yml)

A small data engineering pipeline built on the Kaggle "Video Game Sales" dataset (16,598 game releases, where a release is one game on one platform, 1980-2020). It loads the raw CSV into a local DuckDB warehouse using a medallion layout (bronze, silver, gold), models the cleaned data as a star schema, checks data quality, runs SQL analyses and writes a findings report with charts. One command rebuilds everything, and re-running it gives the same result.

## Architecture

```mermaid
flowchart LR
    CSV[data/raw/vgsales.csv] --> EX[extract<br/>validate columns]
    EX --> BR[(bronze.vgsales<br/>raw as-is)]
    EX --> TR[transform<br/>clean in pandas]
    TR --> QA{quality checks}
    QA -->|pass| SI[(silver.vgsales<br/>cleaned)]
    QA -->|fail| ERR[DataQualityError<br/>run stops]
    SI --> GO[(gold star schema<br/>sql/gold/*.sql)]
    GO --> AN[sql/analysis/*.sql]
    AN --> RP[reports/findings.md<br/>+ figures]
```

Gold layer star schema:

```mermaid
erDiagram
    fact_sales }o--|| dim_game : game_key
    fact_sales }o--|| dim_platform : platform_key
    fact_sales }o--|| dim_genre : genre_key
    fact_sales }o--|| dim_publisher : publisher_key
    fact_sales {
        int sales_rank
        double na_sales
        double eu_sales
        double jp_sales
        double other_sales
        double global_sales
    }
    dim_game {
        int game_key
        string game_name
        int release_year
        bool is_incomplete_year
    }
```

Design choices worth noting:
- **Idempotent and atomic**: every table is built with `CREATE OR REPLACE`, so repeated runs are safe. Silver and gold are built in one transaction, so a failed run leaves the last good version in place.
- **SQL kept in `.sql` files**, not buried in Python, so the modelling is easy to review.
- **No fake values**: unknown years stay `NULL` (nullable `Int64`) instead of a `0` placeholder, and missing publishers become `Unknown`.
- **Incomplete years flagged**: the data was scraped part-way through 2016, so 2016 is only partly covered and 2017 onwards has just 4 rows. Those are flagged `is_incomplete_year` and excluded from year-based analyses.

## Key findings

Full tables are in [`reports/findings.md`](reports/findings.md). Sales are in millions of units.

- **2008 was the best year**, with 678.90 million global sales (complete years only). 271 games have no release year (100.08 million sales) and are reported separately.
- **Genre tastes differ by region**: Role-Playing is 27.3% of Japanese sales but only 7.5% of North American sales, while Shooter is 13.3% in North America and 3.0% in Japan.
- **Platform lifecycles**: the PS2 sold the most (1,233 million), peaking in 2004. Platforms still on sale when the data was collected (X360, PS3, 3DS, PS4) have understated totals because their later years are cut off.
- **Nintendo is the largest publisher** at 20.0% of global sales, followed by Electronic Arts (12.4%) and Activision (8.2%). The top 10 publishers together hold about 70% of sales.

![Global sales by release year](reports/figures/sales_by_year.png)
![Genre share by region](reports/figures/genre_by_region.png)

## Tech stack

Python 3.12, pandas, DuckDB, matplotlib, pytest, ruff, uv, GitHub Actions.

## Setup and usage

```bash
uv sync                 # install dependencies
uv run vgsales download # fetch the Kaggle CSV into data/raw/ (SHA-256 checked)
uv run vgsales run      # build the warehouse and write reports/
uv run pytest           # run the tests
uv run ruff check . && uv run ruff format --check .  # lint and formatting
```

`uv run vgsales run` works from any directory. Use `--log-level DEBUG` for more detail. The warehouse is written to `data/processed/vgsales.duckdb` (gitignored); open it with the DuckDB CLI or any DuckDB client to explore.

## Project structure

```
.
├── data/raw/                   # Kaggle CSV, downloaded by `vgsales download` (not committed)
├── sql/
│   ├── gold/                   # star schema DDL, run in filename order
│   └── analysis/               # best year, genre by region, platform lifecycle, publisher share
├── src/vgsales/
│   ├── config.py               # paths and constants
│   ├── download.py             # fetch the Kaggle CSV and verify its SHA-256
│   ├── extract.py              # read CSV, validate columns
│   ├── transform.py            # pure pandas cleaning functions
│   ├── quality.py              # data quality checks
│   ├── load.py                 # DuckDB bronze/silver/gold build
│   ├── report.py               # findings.md and charts
│   ├── pipeline.py             # orchestration
│   └── cli.py                  # `vgsales download | run`
├── tests/                      # pytest, small in-memory fixtures
├── reports/                    # findings.md and figures (committed)
└── .github/workflows/ci.yml    # ruff + pytest + pipeline smoke test
```

## Data quality checks

Run on the cleaned data before silver and gold are built. If any fail, the pipeline raises `DataQualityError` and stops. The raw data is already in bronze by then, so a failed run can be inspected.

- `Rank` is present and unique.
- `Name`, `Platform`, `Genre` and `Publisher` are never missing or blank, because each one is used to join to a dimension.
- Sales columns are non-negative.
- `Global_Sales` equals NA + EU + JP + Other within 0.025. Each figure is rounded to 2 decimal places, so the largest gap in the real data is 0.02.
- Known years fall between 1980 and 2020.

After gold is built, a reconciliation check stops the run if `fact_sales` and silver have different row counts. CI also fails if the committed `reports/findings.md` no longer matches what the code produces.

## Dataset

[Video Game Sales](https://www.kaggle.com/datasets/gregorut/videogamesales) by Gregory Smith on Kaggle, scraped from vgchartz.com in 2016.

The CSV is **not committed** to this repository: its Kaggle licence is listed as "Unknown", so redistribution isn't clearly allowed. `uv run vgsales download` fetches it from Kaggle (no account or API token needed for public datasets) and checks it against a pinned SHA-256, so every run uses exactly the data behind `reports/findings.md`.

## Limitations

- Sales figures are web estimates from vgchartz.com, not audited numbers.
- Coverage ends in 2016, so recent platforms and years are incomplete.
- vgchartz mainly tracks boxed retail sales, so the fall after 2008 probably reflects the move to digital downloads as well as a real drop in sales.
- Some source values look wrong (for example a DS release in 1985). They are left as supplied and not corrected.
- Two games appear twice for the same platform and year (for example Madden NFL 13 on PS3, with 2.56 and 0.01 million sales). Both rows are kept, because the source doesn't say which is right.
- Local DuckDB only; there is no cloud deployment.

## Next steps

- Move the warehouse to Azure SQL or a Microsoft Fabric lakehouse, with the infrastructure defined in Terraform or Bicep.
- Orchestrate with Dagster or Azure Data Factory, with scheduling and alerting.
- Add a Power BI report over the gold layer.

## Licence

The code is released under the [MIT licence](LICENSE). The dataset is not part of this repository and keeps its own terms (see [Dataset](#dataset)).
