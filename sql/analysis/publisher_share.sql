-- Top 10 publishers by global sales and their share of all global sales.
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
SELECT
    publisher,
    title_count,
    ROUND(global_sales, 2) AS global_sales_m,
    ROUND(100 * global_sales / SUM(global_sales) OVER (), 1) AS share_pct
FROM publisher_sales
ORDER BY global_sales DESC
LIMIT 10;
