-- 03_most_populated.sql — most populated countries and cities
USE world;

-- Top 20 countries by population, with world share and density
SELECT Code, Name AS country, Continent, Region, Population,
       ROUND(100.0 * Population / (SELECT SUM(Population) FROM country), 2)
           AS world_share_pct,
       ROUND(Population / SurfaceArea, 1) AS density_per_km2,
       LifeExpectancy, GNP
FROM country
ORDER BY Population DESC
LIMIT 20;

-- Top 20 cities by population (JOIN to show their country)
SELECT ci.Name AS city, co.Name AS country, co.Continent,
       ci.District, ci.Population,
       ROUND(100.0 * ci.Population / NULLIF(co.Population, 0), 2)
           AS share_of_country_pct
FROM city ci
JOIN country co ON co.Code = ci.CountryCode
ORDER BY ci.Population DESC
LIMIT 20;

-- Largest city in each continent (window function, MySQL 8+ / SQLite 3.25+)
SELECT Continent, city, country, Population FROM (
    SELECT co.Continent, ci.Name AS city, co.Name AS country, ci.Population,
           ROW_NUMBER() OVER (PARTITION BY co.Continent
                              ORDER BY ci.Population DESC) AS rn
    FROM city ci JOIN country co ON co.Code = ci.CountryCode
) ranked
WHERE rn = 1
ORDER BY Population DESC;

-- Smallest countries by population (excluding zero-population territories)
SELECT Code, Name AS country, Continent, Population
FROM country WHERE Population > 0
ORDER BY Population ASC LIMIT 10;
