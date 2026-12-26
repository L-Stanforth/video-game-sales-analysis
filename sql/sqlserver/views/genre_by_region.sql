-- Share of each region's total sales that each genre accounts for (percentages).
CREATE OR ALTER VIEW gold.vw_genre_by_region AS
WITH genre_sales AS (
    SELECT
        genre.genre,
        SUM(fact.na_sales) AS na_sales,
        SUM(fact.eu_sales) AS eu_sales,
        SUM(fact.jp_sales) AS jp_sales,
        SUM(fact.other_sales) AS other_sales
    FROM gold.fact_sales AS fact
    INNER JOIN gold.dim_genre AS genre
        ON fact.genre_key = genre.genre_key
    GROUP BY genre.genre
)
SELECT
    genre,
    CAST(100 * na_sales / SUM(na_sales) OVER () AS DECIMAL(4, 1)) AS na_share_pct,
    CAST(100 * eu_sales / SUM(eu_sales) OVER () AS DECIMAL(4, 1)) AS eu_share_pct,
    CAST(100 * jp_sales / SUM(jp_sales) OVER () AS DECIMAL(4, 1)) AS jp_share_pct,
    CAST(100 * other_sales / SUM(other_sales) OVER () AS DECIMAL(4, 1)) AS other_share_pct
FROM genre_sales;
