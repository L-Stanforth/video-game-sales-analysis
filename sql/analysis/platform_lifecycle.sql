-- First, last and peak sales year per platform, using known and complete years only.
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
        AND NOT game.is_incomplete_year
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
    MAX(release_year) FILTER (WHERE peak_rank = 1) AS peak_year,
    ROUND(SUM(global_sales), 2) AS total_global_sales_m
FROM ranked
GROUP BY platform
ORDER BY total_global_sales_m DESC;
