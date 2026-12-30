-- 02_basic_exploration.sql — first look at the data
USE world;

-- Row counts and headline totals
SELECT (SELECT COUNT(*) FROM country)         AS countries,
       (SELECT COUNT(*) FROM city)            AS cities,
       (SELECT COUNT(*) FROM countrylanguage) AS language_rows,
       (SELECT COUNT(DISTINCT Language) FROM countrylanguage)
                                              AS distinct_languages,
       (SELECT SUM(Population) FROM country)  AS world_population,
       (SELECT SUM(Population) FROM city)     AS listed_city_population;

-- Continents and regions present
SELECT DISTINCT Continent FROM country;
SELECT Continent, COUNT(DISTINCT Region) AS regions, COUNT(*) AS countries
FROM country GROUP BY Continent ORDER BY countries DESC;

-- Sample rows
SELECT * FROM country ORDER BY Population DESC LIMIT 5;
SELECT * FROM city ORDER BY Population DESC LIMIT 5;
SELECT * FROM countrylanguage WHERE CountryCode = 'IND';

-- Data-quality checks (missing capitals, zero population, gaps)
SELECT 'countries with zero population' AS check_name, COUNT(*) AS n
    FROM country WHERE Population = 0
UNION ALL SELECT 'countries without a capital', COUNT(*)
    FROM country WHERE Capital IS NULL
UNION ALL SELECT 'countries missing life expectancy', COUNT(*)
    FROM country WHERE LifeExpectancy IS NULL
UNION ALL SELECT 'countries missing GNP', COUNT(*)
    FROM country WHERE GNP IS NULL;
