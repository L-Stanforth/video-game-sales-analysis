-- Best year for global sales, using only known years that the 2016 scrape fully covers,
-- alongside the size of the unknown-year group so it is never silently dropped.
CREATE OR ALTER VIEW gold.vw_best_year AS
WITH top_year AS (
    SELECT TOP (1)
        game.release_year,
        SUM(fact.global_sales) AS global_sales
    FROM gold.fact_sales AS fact
    INNER JOIN gold.dim_game AS game
        ON fact.game_key = game.game_key
    WHERE game.release_year IS NOT NULL
        AND game.is_incomplete_year = 0
    GROUP BY game.release_year
    ORDER BY SUM(fact.global_sales) DESC
),
unknown_year AS (
    SELECT
        COUNT(*) AS game_count,
        COALESCE(SUM(fact.global_sales), 0) AS global_sales
    FROM gold.fact_sales AS fact
    INNER JOIN gold.dim_game AS game
        ON fact.game_key = game.game_key
    WHERE game.release_year IS NULL
)
SELECT
    top_year.release_year AS top_year,
    top_year.global_sales AS top_year_global_sales_m,
    unknown_year.game_count AS unknown_year_games,
    unknown_year.global_sales AS unknown_year_global_sales_m
FROM top_year
CROSS JOIN unknown_year;
