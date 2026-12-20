-- Fact table: one row per silver row (a game on a platform), holding keys and sales in millions.
-- The game join uses IS NOT DISTINCT FROM so games with an unknown (NULL) year still match.
CREATE OR REPLACE TABLE gold.fact_sales AS
SELECT
    silver.Rank AS sales_rank,
    game.game_key,
    platform.platform_key,
    genre.genre_key,
    publisher.publisher_key,
    silver.NA_Sales AS na_sales,
    silver.EU_Sales AS eu_sales,
    silver.JP_Sales AS jp_sales,
    silver.Other_Sales AS other_sales,
    silver.Global_Sales AS global_sales
FROM silver.vgsales AS silver
INNER JOIN gold.dim_game AS game
    ON silver.Name = game.game_name
    AND silver.Year IS NOT DISTINCT FROM game.release_year
INNER JOIN gold.dim_platform AS platform
    ON silver.Platform = platform.platform
INNER JOIN gold.dim_genre AS genre
    ON silver.Genre = genre.genre
INNER JOIN gold.dim_publisher AS publisher
    ON silver.Publisher = publisher.publisher;
