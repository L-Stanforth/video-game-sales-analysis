-- First, last and peak sales year per platform, using known and complete years only.
CREATE OR ALTER VIEW gold.vw_platform_lifecycle AS
WITH platform_year_sales AS (
    SELECT
        platform.platform,
        game.release_year,
        SUM(fact.global_sales) AS global_sales
    FROM gold.fact_sales AS fact
    INNER JOIN gold.dim_platform AS platform
        ON fact.platform_key = platform.platform_key
    INNER JOIN gold.dim_game AS game
        ON fact.game_key = game.game_key
    WHERE game.release_year IS NOT NULL
        AND game.is_incomplete_year = 0
    GROUP BY platform.platform, game.release_year
),
ranked AS (
    SELECT
        platform,
        release_year,
        global_sales,
        ROW_NUMBER() OVER (PARTITION BY platform ORDER BY global_sales DESC) AS peak_rank
    FROM platform_year_sales
)
SELECT
    platform,
    MIN(release_year) AS first_year,
    MAX(release_year) AS last_year,
    MAX(CASE WHEN peak_rank = 1 THEN release_year END) AS peak_year,
    SUM(global_sales) AS total_global_sales_m
FROM ranked
GROUP BY platform;
