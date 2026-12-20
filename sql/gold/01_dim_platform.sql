-- Platform dimension: one row per platform with a surrogate integer key.
CREATE OR REPLACE TABLE gold.dim_platform AS
SELECT
    ROW_NUMBER() OVER (ORDER BY platform) AS platform_key,
    platform
FROM (
    SELECT DISTINCT Platform AS platform
    FROM silver.vgsales
) AS platforms;
