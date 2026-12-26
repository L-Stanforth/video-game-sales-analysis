-- Gold star schema for SQL Server and Azure SQL. `vgsales publish` runs this and the load in one
-- transaction, so readers see either the old tables or the new ones.
-- Sales are DECIMAL, not FLOAT: the source has two decimal places, so totals stay exact.
IF SCHEMA_ID(N'gold') IS NULL
    EXEC (N'CREATE SCHEMA gold');

-- The fact table goes first because its foreign keys point at the dimensions.
DROP TABLE IF EXISTS gold.fact_sales;
DROP TABLE IF EXISTS gold.dim_game;
DROP TABLE IF EXISTS gold.dim_platform;
DROP TABLE IF EXISTS gold.dim_genre;
DROP TABLE IF EXISTS gold.dim_publisher;

CREATE TABLE gold.dim_platform (
    platform_key INT NOT NULL CONSTRAINT pk_dim_platform PRIMARY KEY,
    platform NVARCHAR(10) NOT NULL
);

CREATE TABLE gold.dim_genre (
    genre_key INT NOT NULL CONSTRAINT pk_dim_genre PRIMARY KEY,
    genre NVARCHAR(50) NOT NULL
);

CREATE TABLE gold.dim_publisher (
    publisher_key INT NOT NULL CONSTRAINT pk_dim_publisher PRIMARY KEY,
    publisher NVARCHAR(100) NOT NULL
);

CREATE TABLE gold.dim_game (
    game_key INT NOT NULL CONSTRAINT pk_dim_game PRIMARY KEY,
    game_name NVARCHAR(200) NOT NULL,
    release_year SMALLINT NULL, -- NULL means the year is unknown
    is_incomplete_year BIT NOT NULL
);

CREATE TABLE gold.fact_sales (
    sales_rank INT NOT NULL CONSTRAINT pk_fact_sales PRIMARY KEY,
    game_key INT NOT NULL
        CONSTRAINT fk_fact_sales_game REFERENCES gold.dim_game (game_key),
    platform_key INT NOT NULL
        CONSTRAINT fk_fact_sales_platform REFERENCES gold.dim_platform (platform_key),
    genre_key INT NOT NULL
        CONSTRAINT fk_fact_sales_genre REFERENCES gold.dim_genre (genre_key),
    publisher_key INT NOT NULL
        CONSTRAINT fk_fact_sales_publisher REFERENCES gold.dim_publisher (publisher_key),
    na_sales DECIMAL(9, 2) NOT NULL,
    eu_sales DECIMAL(9, 2) NOT NULL,
    jp_sales DECIMAL(9, 2) NOT NULL,
    other_sales DECIMAL(9, 2) NOT NULL,
    global_sales DECIMAL(9, 2) NOT NULL
);
