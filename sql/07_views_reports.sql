-- 07_views_reports.sql — reusable report views (MySQL + SQLite compatible)
USE world;

-- Continent summary report
CREATE OR REPLACE VIEW v_continent_summary AS
SELECT Continent,
       COUNT(*) AS countries,
       SUM(Population) AS population,
       ROUND(100.0 * SUM(Population)
             / (SELECT SUM(Population) FROM country), 2) AS population_share_pct,
       ROUND(AVG(LifeExpectancy), 1) AS avg_life_expectancy,
       ROUND(SUM(SurfaceArea), 0) AS surface_area_km2
FROM country
GROUP BY Continent;

-- Capital cities report
CREATE OR REPLACE VIEW v_capital_cities AS
SELECT co.Code AS country_code, co.Name AS country, co.Continent,
       ci.Name AS capital_city, ci.Population AS capital_population,
       co.Population AS country_population,
       ROUND(100.0 * ci.Population / NULLIF(co.Population, 0), 2)
           AS capital_share_pct
FROM country co
JOIN city ci ON ci.ID = co.Capital;

-- Language speakers report
CREATE OR REPLACE VIEW v_language_speakers AS
SELECT cl.Language AS language,
       COUNT(*) AS countries,
       SUM(cl.IsOfficial = 'T') AS official_in_countries,
       ROUND(SUM(co.Population * cl.Percentage / 100.0)) AS estimated_speakers
FROM countrylanguage cl
JOIN country co ON co.Code = cl.CountryCode
GROUP BY cl.Language;

-- Country report card (one row per country, management-ready)
CREATE OR REPLACE VIEW v_country_report AS
SELECT co.Code, co.Name AS country, co.Continent, co.Region,
       co.Population, co.LifeExpectancy, co.GNP,
       ROUND(co.GNP * 1000000.0 / NULLIF(co.Population, 0)) AS gnp_per_capita_usd,
       cap.Name AS capital_city,
       (SELECT COUNT(*) FROM city ci WHERE ci.CountryCode = co.Code)
           AS cities_listed,
       (SELECT COUNT(*) FROM countrylanguage cl WHERE cl.CountryCode = co.Code)
           AS languages_listed
FROM country co
LEFT JOIN city cap ON cap.ID = co.Capital;

-- Using the views
SELECT * FROM v_continent_summary ORDER BY population DESC;
SELECT * FROM v_capital_cities ORDER BY capital_population DESC LIMIT 10;
SELECT * FROM v_language_speakers ORDER BY estimated_speakers DESC LIMIT 10;
SELECT * FROM v_country_report WHERE Continent = 'Asia'
ORDER BY Population DESC LIMIT 10;

-- SQLite note: replace CREATE OR REPLACE VIEW with CREATE VIEW
-- (analysis.py creates these three views in data/world.db).
