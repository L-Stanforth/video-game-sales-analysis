-- Game dimension: one row per game name and release year.
-- release_year is NULL when unknown. is_incomplete_year comes from the silver layer, so the
-- 2017 cut-off lives in one place (config.py).
CREATE OR REPLACE TABLE gold.dim_game AS
SELECT
    ROW_NUMBER() OVER (ORDER BY game_name, release_year NULLS LAST) AS game_key,
    game_name,
    release_year,
    is_incomplete_year
FROM (
    SELECT DISTINCT
        Name AS game_name,
        Year AS release_year,
        is_incomplete_year
    FROM silver.vgsales
) AS games;
