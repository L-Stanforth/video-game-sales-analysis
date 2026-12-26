-- Top 10 publishers by global sales and their share of all global sales.
CREATE OR ALTER VIEW gold.vw_publisher_share AS
WITH publisher_sales AS (
    SELECT
        publisher.publisher,
        SUM(fact.global_sales) AS global_sales,
        COUNT(*) AS title_count
    FROM gold.fact_sales AS fact
    INNER JOIN gold.dim_publisher AS publisher
        ON fact.publisher_key = publisher.publisher_key
    GROUP BY publisher.publisher
)
SELECT TOP (10)
    publisher,
    title_count,
    global_sales AS global_sales_m,
    CAST(100 * global_sales / SUM(global_sales) OVER () AS DECIMAL(4, 1)) AS share_pct
FROM publisher_sales
ORDER BY global_sales DESC;
