-- 06_language_analysis.sql — languages of the world
USE world;

-- Estimated speakers per language:
--   speakers ~= SUM(country population * language percentage / 100)
SELECT cl.Language AS language,
       COUNT(*) AS countries,
       SUM(cl.IsOfficial = 'T') AS official_in_countries,
       ROUND(SUM(co.Population * cl.Percentage / 100.0)) AS estimated_speakers
FROM countrylanguage cl
JOIN country co ON co.Code = cl.CountryCode
GROUP BY cl.Language
ORDER BY estimated_speakers DESC
LIMIT 20;
-- SQLite note: SUM(cl.IsOfficial = 'T') also works in SQLite.

-- Most multilingual countries
SELECT co.Code, co.Name AS country, co.Continent,
       COUNT(*) AS languages_listed,
       SUM(cl.IsOfficial = 'T') AS official_languages
FROM countrylanguage cl
JOIN country co ON co.Code = cl.CountryCode
GROUP BY co.Code, co.Name, co.Continent
ORDER BY languages_listed DESC, official_languages DESC
LIMIT 20;

-- Official languages of India (example country deep-dive)
SELECT cl.Language, cl.IsOfficial, cl.Percentage,
       ROUND(co.Population * cl.Percentage / 100.0) AS estimated_speakers
FROM countrylanguage cl
JOIN country co ON co.Code = cl.CountryCode
WHERE cl.CountryCode = 'IND'
ORDER BY cl.Percentage DESC;

-- Languages official in the most countries
SELECT Language, COUNT(*) AS official_in_countries
FROM countrylanguage
WHERE IsOfficial = 'T'
GROUP BY Language
ORDER BY official_in_countries DESC
LIMIT 15;

-- Language diversity by continent
SELECT co.Continent,
       COUNT(DISTINCT cl.Language) AS distinct_languages,
       COUNT(*) AS language_rows
FROM countrylanguage cl
JOIN country co ON co.Code = cl.CountryCode
GROUP BY co.Continent
ORDER BY distinct_languages DESC;
