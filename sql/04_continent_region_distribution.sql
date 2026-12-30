-- 04_continent_region_distribution.sql — where people live
USE world;

-- Population distribution across continents
SELECT Continent,
       COUNT(*) AS countries,
       SUM(Population) AS population,
       ROUND(100.0 * SUM(Population) / (SELECT SUM(Population) FROM country), 2)
           AS population_share_pct,
       ROUND(AVG(LifeExpectancy), 1) AS avg_life_expectancy,
       ROUND(SUM(SurfaceArea), 0) AS surface_area_km2,
       ROUND(SUM(Population) / SUM(SurfaceArea), 1) AS people_per_km2
FROM country
GROUP BY Continent
ORDER BY population DESC;

-- Population distribution across regions
SELECT Continent, Region, COUNT(*) AS countries,
       SUM(Population) AS population,
       ROUND(100.0 * SUM(Population) / (SELECT SUM(Population) FROM country), 2)
           AS world_share_pct,
       ROUND(AVG(LifeExpectancy), 1) AS avg_life_expectancy
FROM country
GROUP BY Continent, Region
ORDER BY population DESC;

-- Population density leaders
SELECT Code, Name AS country, Continent, Population, SurfaceArea,
       ROUND(Population / SurfaceArea, 1) AS density_per_km2
FROM country WHERE Population > 0
ORDER BY density_per_km2 DESC LIMIT 20;

-- Countries by independence decade
SELECT FLOOR(IndepYear / 10) * 10 AS decade, COUNT(*) AS countries
FROM country WHERE IndepYear IS NOT NULL AND IndepYear > 0
GROUP BY decade ORDER BY decade;
-- SQLite equivalent: SELECT (IndepYear / 10) * 10 AS decade, ...
