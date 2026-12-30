-- 05_joins_capitals_and_cities.sql — joining the three tables
USE world;

-- Capital cities: country.Capital -> city.ID (INNER JOIN)
SELECT co.Code AS country_code, co.Name AS country, co.Continent,
       ci.Name AS capital_city, ci.Population AS capital_population,
       co.Population AS country_population,
       ROUND(100.0 * ci.Population / NULLIF(co.Population, 0), 2)
           AS capital_share_pct
FROM country co
JOIN city ci ON ci.ID = co.Capital
ORDER BY capital_population DESC
LIMIT 20;

-- Capitals that dominate their country (highest share)
SELECT co.Name AS country, ci.Name AS capital_city,
       ci.Population AS capital_population, co.Population AS country_population,
       ROUND(100.0 * ci.Population / co.Population, 2) AS capital_share_pct
FROM country co JOIN city ci ON ci.ID = co.Capital
WHERE co.Population > 0
ORDER BY capital_share_pct DESC
LIMIT 20;

-- Cities per country (LEFT JOIN keeps countries with no listed city)
SELECT co.Code, co.Name AS country, co.Continent,
       COUNT(ci.ID) AS listed_cities,
       COALESCE(SUM(ci.Population), 0) AS listed_city_population,
       co.Population AS country_population,
       ROUND(100.0 * COALESCE(SUM(ci.Population), 0)
             / NULLIF(co.Population, 0), 2) AS listed_city_share_pct
FROM country co
LEFT JOIN city ci ON ci.CountryCode = co.Code
GROUP BY co.Code, co.Name, co.Continent, co.Population
ORDER BY listed_cities DESC, listed_city_population DESC
LIMIT 20;

-- Countries with no listed city at all (anti-join)
SELECT co.Code, co.Name AS country, co.Continent, co.Population
FROM country co
WHERE NOT EXISTS (SELECT 1 FROM city ci WHERE ci.CountryCode = co.Code)
ORDER BY co.Population DESC;

-- Full country profile: capital + language count in one report row
SELECT co.Name AS country, co.Continent, co.Population,
       cap.Name AS capital_city,
       (SELECT COUNT(*) FROM countrylanguage cl
         WHERE cl.CountryCode = co.Code) AS languages_listed,
       (SELECT COUNT(*) FROM city ci
         WHERE ci.CountryCode = co.Code) AS cities_listed
FROM country co
LEFT JOIN city cap ON cap.ID = co.Capital
ORDER BY co.Population DESC
LIMIT 20;
