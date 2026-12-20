-- Publisher dimension: one row per publisher ('Unknown' is a real member, not a NULL).
CREATE OR REPLACE TABLE gold.dim_publisher AS
SELECT
    ROW_NUMBER() OVER (ORDER BY publisher) AS publisher_key,
    publisher
FROM (
    SELECT DISTINCT Publisher AS publisher
    FROM silver.vgsales
) AS publishers;
