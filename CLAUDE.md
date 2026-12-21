# CLAUDE.md: video-game-sales-analysis

Small data engineering pipeline: raw CSV -> DuckDB bronze/silver/gold -> SQL analyses -> `reports/`.

## Commands
- Install: `uv sync`
- Get the data: `uv run vgsales download` (Kaggle CSV, SHA-256 checked, not committed)
- Run pipeline: `uv run vgsales run` (works from any directory; paths resolve from `config.py`)
- Test: `uv run pytest` (add `-m slow` to select the real-CSV smoke test)
- Lint/format: `uv run ruff check .` and `uv run ruff format .`

## Architecture
`extract.py` (read + validate columns) -> `transform.py` (pure pandas cleaning) -> `quality.py` (raises `DataQualityError`) -> `load.py` (DuckDB) -> `report.py` (`reports/findings.md` + PNGs). `pipeline.py` wires these up; `cli.py` is the entry point.
- Warehouse: `data/processed/vgsales.duckdb` (gitignored). Schemas `bronze` (raw as-is), `silver` (cleaned), `gold` (star schema: `fact_sales` + `dim_game/platform/genre/publisher`).
- SQL lives in `sql/gold/*.sql` (run in filename order, all `CREATE OR REPLACE`) and `sql/analysis/*.sql` (read-only queries on gold).

## Conventions
- Type hints, docstrings on public functions, `logging` not `print`, `pathlib` paths, exceptions not `None` returns.
- SQL: uppercase keywords, one clause per line, CTEs, meaningful aliases, no `SELECT *` in analyses.
- Tests use small in-memory fixtures in `tests/conftest.py`, not the full CSV.
- Conventional Commits, feature branches, commit/push only when asked.
- `reports/findings.md` and `reports/figures/*.png` are committed (the README links to them); regenerate with the pipeline.

## Gotchas
- The data was scraped part-way through 2016: years >= 2016 (`INCOMPLETE_YEAR_FROM`) are flagged `is_incomplete_year` and excluded from year-based analyses.
- 271 games have an unknown `Year`: it stays `NULL` (`Int64`), never 0. Report it separately.
- Missing `Publisher` becomes `'Unknown'`.
- Global_Sales vs the regional sum differs by up to 0.02 from rounding; tolerance is 0.025 (`quality.py`).
- Some platform first years look wrong in the source (e.g. DS in 1985); this is a source data issue, not fixed here.

## Agent skills

### Issue tracker

Issues live in this repo's GitHub Issues, managed with the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Uses the five default triage labels (needs-triage, needs-info, ready-for-agent, ready-for-human, wontfix). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root, created when first needed. See `docs/agents/domain.md`.
