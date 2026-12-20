-- Genre dimension: one row per genre with a surrogate integer key.
CREATE OR REPLACE TABLE gold.dim_genre AS
SELECT
    ROW_NUMBER() OVER (ORDER BY genre) AS genre_key,
    genre
FROM (
    SELECT DISTINCT Genre AS genre
    FROM silver.vgsales
) AS genres;
