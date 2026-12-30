-- ============================================================
-- 08_stored_procedures.sql — automating reports
-- MySQL stored procedures (run in MySQL 8+).
-- SQLite has no stored procedures: analysis.py provides the exact
-- parameterised equivalents as Python functions country_report(),
-- continent_report() and top_cities(), and exports demo outputs to
-- reports/sp_country_report_IND.csv, reports/sp_continent_report_Asia.csv
-- and reports/sp_top_cities_Asia.csv.
-- ============================================================
USE world;

DELIMITER //

-- Full report for one country, e.g. CALL sp_country_report('IND');
DROP PROCEDURE IF EXISTS sp_country_report //
CREATE PROCEDURE sp_country_report(IN p_code CHAR(3))
BEGIN
    SELECT co.Code, co.Name AS country, co.Continent, co.Region,
           co.Population, co.SurfaceArea,
           ROUND(co.Population / co.SurfaceArea, 1) AS density_per_km2,
           co.LifeExpectancy, co.GNP,
           ROUND(co.GNP * 1000000.0 / NULLIF(co.Population, 0))
               AS gnp_per_capita_usd,
           co.GovernmentForm, co.HeadOfState,
           cap.Name AS capital_city, cap.Population AS capital_population
    FROM country co
    LEFT JOIN city cap ON cap.ID = co.Capital
    WHERE co.Code = p_code;

    SELECT Language, IsOfficial, Percentage
    FROM countrylanguage
    WHERE CountryCode = p_code
    ORDER BY Percentage DESC;

    SELECT Name AS city, District, Population
    FROM city
    WHERE CountryCode = p_code
    ORDER BY Population DESC
    LIMIT 10;
END //

-- All countries of a continent, e.g. CALL sp_continent_report('Asia');
DROP PROCEDURE IF EXISTS sp_continent_report //
CREATE PROCEDURE sp_continent_report(IN p_continent VARCHAR(30))
BEGIN
    SELECT Name AS country, Region, Population, LifeExpectancy, GNP
    FROM country
    WHERE Continent = p_continent
    ORDER BY Population DESC;
END //

-- Top N cities of a continent, e.g. CALL sp_top_cities('Asia', 10);
DROP PROCEDURE IF EXISTS sp_top_cities //
CREATE PROCEDURE sp_top_cities(IN p_continent VARCHAR(30), IN p_limit INT)
BEGIN
    SELECT ci.Name AS city, co.Name AS country, ci.Population
    FROM city ci
    JOIN country co ON co.Code = ci.CountryCode
    WHERE co.Continent = p_continent
    ORDER BY ci.Population DESC
    LIMIT p_limit;
END //

-- Management summary: one row per continent with share of world
DROP PROCEDURE IF EXISTS sp_management_summary //
CREATE PROCEDURE sp_management_summary()
BEGIN
    SELECT * FROM v_continent_summary ORDER BY population DESC;
    SELECT Name AS country, Population
    FROM country ORDER BY Population DESC LIMIT 5;
END //

DELIMITER ;

-- Demo calls
CALL sp_country_report('IND');
CALL sp_continent_report('Asia');
CALL sp_top_cities('Asia', 10);
CALL sp_management_summary();
