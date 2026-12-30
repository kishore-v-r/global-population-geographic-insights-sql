-- ============================================================
-- 01_schema_and_load.sql
-- Global Population & Geographic Insights Using SQL
-- MySQL World Database: schema + how to load the data
-- ============================================================
-- OPTION A (recommended, MySQL): load the official dump
--   mysql -u root -p < data/world.sql
--   USE world;
--
-- OPTION B (SQLite, used by analysis.py): data/world.db is built
-- automatically from data/country.csv, data/city.csv and
-- data/countrylanguage.csv when you run:  python analysis.py
--
-- Schema below mirrors the MySQL world database exactly.

CREATE DATABASE IF NOT EXISTS world;
USE world;

CREATE TABLE IF NOT EXISTS country (
    Code           CHAR(3)      NOT NULL,
    Name           CHAR(52)     NOT NULL,
    Continent      ENUM('Asia','Europe','North America','Africa',
                        'Oceania','Antarctica','South America')
                                NOT NULL DEFAULT 'Asia',
    Region         CHAR(26)     NOT NULL,
    SurfaceArea    DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    IndepYear      SMALLINT     DEFAULT NULL,
    Population     INT          NOT NULL DEFAULT 0,
    LifeExpectancy DECIMAL(3,1) DEFAULT NULL,
    GNP            DECIMAL(10,2) DEFAULT NULL,
    GNPOld         DECIMAL(10,2) DEFAULT NULL,
    LocalName      CHAR(45)     NOT NULL,
    GovernmentForm CHAR(45)     NOT NULL,
    HeadOfState    CHAR(60)     DEFAULT NULL,
    Capital        INT          DEFAULT NULL,  -- FK -> city.ID
    Code2          CHAR(2)      NOT NULL,
    PRIMARY KEY (Code)
);

CREATE TABLE IF NOT EXISTS city (
    ID          INT      NOT NULL AUTO_INCREMENT,
    Name        CHAR(35) NOT NULL,
    CountryCode CHAR(3)  NOT NULL,             -- FK -> country.Code
    District    CHAR(20) NOT NULL,
    Population  INT      NOT NULL DEFAULT 0,
    PRIMARY KEY (ID),
    KEY idx_city_countrycode (CountryCode)
);

CREATE TABLE IF NOT EXISTS countrylanguage (
    CountryCode CHAR(3)  NOT NULL,             -- FK -> country.Code
    Language    CHAR(30) NOT NULL,
    IsOfficial  ENUM('T','F') NOT NULL DEFAULT 'F',
    Percentage  DECIMAL(4,1) NOT NULL DEFAULT 0.0,
    PRIMARY KEY (CountryCode, Language)
);

-- Loading from CSV in MySQL (after creating the tables):
-- LOAD DATA INFILE 'country.csv' INTO TABLE country
--   FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
--   LINES TERMINATED BY '\n' IGNORE 1 LINES;
-- (repeat for city.csv and countrylanguage.csv)

-- Sanity checks: expect 239 / 4079 / 984
SELECT COUNT(*) AS countries FROM country;
SELECT COUNT(*) AS cities FROM city;
SELECT COUNT(*) AS language_rows FROM countrylanguage;
