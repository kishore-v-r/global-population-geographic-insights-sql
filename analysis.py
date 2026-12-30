"""Global Population & Geographic Insights Using SQL — analysis pipeline.

Builds data/world.db (SQLite mirror of the MySQL World Database) from the
CSVs in data/, runs the analytical SQL queries, exports result CSVs and
insights.json to reports/, and generates charts in images/.

Run:  python analysis.py
"""
import json
import shutil
import sqlite3
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).resolve().parent
DATA, REPORTS, IMAGES = BASE / "data", BASE / "reports", BASE / "images"
DB_PATH = DATA / "world.db"

SCHEMA = """
DROP TABLE IF EXISTS countrylanguage;
DROP TABLE IF EXISTS city;
DROP TABLE IF EXISTS country;
DROP TABLE IF EXISTS population_audit_log;

CREATE TABLE country (
    Code           TEXT PRIMARY KEY,
    Name           TEXT NOT NULL,
    Continent      TEXT NOT NULL CHECK (Continent IN
        ('Asia','Europe','North America','Africa','Oceania','Antarctica','South America')),
    Region         TEXT NOT NULL,
    SurfaceArea    REAL NOT NULL,
    IndepYear      INTEGER,
    Population     INTEGER NOT NULL,
    LifeExpectancy REAL,
    GNP            REAL,
    GNPOld         REAL,
    LocalName      TEXT NOT NULL,
    GovernmentForm TEXT NOT NULL,
    HeadOfState    TEXT,
    Capital        INTEGER,
    Code2          TEXT NOT NULL
);

CREATE TABLE city (
    ID          INTEGER PRIMARY KEY,
    Name        TEXT NOT NULL,
    CountryCode TEXT NOT NULL REFERENCES country(Code),
    District    TEXT NOT NULL,
    Population  INTEGER NOT NULL
);

CREATE TABLE countrylanguage (
    CountryCode TEXT NOT NULL REFERENCES country(Code),
    Language    TEXT NOT NULL,
    IsOfficial  TEXT NOT NULL DEFAULT 'F' CHECK (IsOfficial IN ('T','F')),
    Percentage  REAL NOT NULL DEFAULT 0.0,
    PRIMARY KEY (CountryCode, Language)
);

CREATE TABLE population_audit_log (
    audit_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    table_name  TEXT NOT NULL,
    record_key  TEXT NOT NULL,
    action      TEXT NOT NULL CHECK (action IN ('INSERT','UPDATE','DELETE')),
    old_value   TEXT,
    new_value   TEXT,
    changed_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX idx_city_countrycode ON city(CountryCode);
CREATE INDEX idx_city_population  ON city(Population);
CREATE INDEX idx_country_continent ON country(Continent);
CREATE INDEX idx_country_population ON country(Population);

-- Views (report layer; see sql/07_views_reports.sql)
CREATE VIEW v_continent_summary AS
SELECT Continent,
       COUNT(*)                       AS countries,
       SUM(Population)                AS population,
       ROUND(100.0 * SUM(Population) / (SELECT SUM(Population) FROM country), 2)
                                      AS population_share_pct,
       ROUND(AVG(LifeExpectancy), 1)  AS avg_life_expectancy,
       ROUND(SUM(SurfaceArea), 0)     AS surface_area_km2
FROM country
GROUP BY Continent;

CREATE VIEW v_capital_cities AS
SELECT co.Code AS country_code, co.Name AS country, co.Continent,
       ci.Name AS capital_city, ci.Population AS capital_population,
       co.Population AS country_population,
       ROUND(100.0 * ci.Population / NULLIF(co.Population, 0), 2)
           AS capital_share_pct
FROM country co
JOIN city ci ON ci.ID = co.Capital;

CREATE VIEW v_language_speakers AS
SELECT cl.Language AS language,
       COUNT(*) AS countries,
       SUM(cl.IsOfficial = 'T') AS official_in_countries,
       ROUND(SUM(co.Population * cl.Percentage / 100.0)) AS estimated_speakers
FROM countrylanguage cl
JOIN country co ON co.Code = cl.CountryCode
GROUP BY cl.Language;

"""

# Created AFTER the data load so the initial bulk insert is not audited.
TRIGGERS = """
-- Triggers: audit population changes (see sql/09_triggers_audit_log.sql)
CREATE TRIGGER trg_country_population_update
AFTER UPDATE OF Population ON country
WHEN OLD.Population <> NEW.Population
BEGIN
    INSERT INTO population_audit_log (table_name, record_key, action, old_value, new_value)
    VALUES ('country', NEW.Code, 'UPDATE',
            CAST(OLD.Population AS TEXT), CAST(NEW.Population AS TEXT));
END;

CREATE TRIGGER trg_city_insert
AFTER INSERT ON city
BEGIN
    INSERT INTO population_audit_log (table_name, record_key, action, old_value, new_value)
    VALUES ('city', CAST(NEW.ID AS TEXT), 'INSERT', NULL,
            NEW.Name || ' (' || NEW.CountryCode || '): ' || NEW.Population);
END;

CREATE TRIGGER trg_city_population_update
AFTER UPDATE OF Population ON city
WHEN OLD.Population <> NEW.Population
BEGIN
    INSERT INTO population_audit_log (table_name, record_key, action, old_value, new_value)
    VALUES ('city', CAST(NEW.ID AS TEXT), 'UPDATE',
            CAST(OLD.Population AS TEXT), CAST(NEW.Population AS TEXT));
END;

CREATE TRIGGER trg_city_delete
AFTER DELETE ON city
BEGIN
    INSERT INTO population_audit_log (table_name, record_key, action, old_value, new_value)
    VALUES ('city', CAST(OLD.ID AS TEXT), 'DELETE',
            OLD.Name || ' (' || OLD.CountryCode || '): ' || OLD.Population, NULL);
END;
"""

QUERIES = {
    "kpi_summary": """
        SELECT (SELECT COUNT(*) FROM country)          AS countries,
               (SELECT COUNT(*) FROM city)             AS cities,
               (SELECT COUNT(*) FROM countrylanguage)  AS language_rows,
               (SELECT COUNT(DISTINCT Language) FROM countrylanguage)
                                                       AS distinct_languages,
               (SELECT SUM(Population) FROM country)   AS world_population,
               (SELECT SUM(Population) FROM city)      AS listed_city_population,
               (SELECT COUNT(DISTINCT Continent) FROM country) AS continents,
               (SELECT COUNT(DISTINCT Region) FROM country)    AS regions
    """,
    "top20_countries_by_population": """
        SELECT Code, Name AS country, Continent, Region, Population,
               ROUND(100.0 * Population / (SELECT SUM(Population) FROM country), 2)
                   AS world_share_pct,
               ROUND(Population / SurfaceArea, 1) AS density_per_km2,
               LifeExpectancy, GNP
        FROM country ORDER BY Population DESC LIMIT 20
    """,
    "top20_cities_by_population": """
        SELECT ci.Name AS city, co.Name AS country, co.Continent,
               ci.District, ci.Population,
               ROUND(100.0 * ci.Population / NULLIF(co.Population, 0), 2)
                   AS share_of_country_pct
        FROM city ci JOIN country co ON co.Code = ci.CountryCode
        ORDER BY ci.Population DESC LIMIT 20
    """,
    "population_by_continent": """
        SELECT * FROM v_continent_summary ORDER BY population DESC
    """,
    "population_by_region": """
        SELECT Continent, Region, COUNT(*) AS countries,
               SUM(Population) AS population,
               ROUND(100.0 * SUM(Population) / (SELECT SUM(Population) FROM country), 2)
                   AS world_share_pct,
               ROUND(AVG(LifeExpectancy), 1) AS avg_life_expectancy
        FROM country GROUP BY Continent, Region
        ORDER BY population DESC
    """,
    "capital_cities_top20": """
        SELECT * FROM v_capital_cities
        ORDER BY capital_population DESC LIMIT 20
    """,
    "capital_share_of_country_top20": """
        SELECT * FROM v_capital_cities
        WHERE country_population > 0
        ORDER BY capital_share_pct DESC LIMIT 20
    """,
    "cities_per_country_top20": """
        SELECT co.Code, co.Name AS country, co.Continent,
               COUNT(ci.ID) AS listed_cities,
               SUM(ci.Population) AS listed_city_population,
               co.Population AS country_population,
               ROUND(100.0 * SUM(ci.Population) / NULLIF(co.Population, 0), 2)
                   AS listed_city_share_pct
        FROM country co LEFT JOIN city ci ON ci.CountryCode = co.Code
        GROUP BY co.Code
        ORDER BY listed_cities DESC, listed_city_population DESC LIMIT 20
    """,
    "top20_languages_by_speakers": """
        SELECT * FROM v_language_speakers
        ORDER BY estimated_speakers DESC LIMIT 20
    """,
    "most_multilingual_countries": """
        SELECT co.Code, co.Name AS country, co.Continent,
               COUNT(*) AS languages_listed,
               SUM(cl.IsOfficial = 'T') AS official_languages
        FROM countrylanguage cl JOIN country co ON co.Code = cl.CountryCode
        GROUP BY co.Code
        ORDER BY languages_listed DESC, official_languages DESC LIMIT 20
    """,
    "population_density_top20": """
        SELECT Code, Name AS country, Continent, Population, SurfaceArea,
               ROUND(Population / SurfaceArea, 1) AS density_per_km2
        FROM country WHERE Population > 0
        ORDER BY density_per_km2 DESC LIMIT 20
    """,
    "life_expectancy_and_gnp": """
        SELECT Code, Name AS country, Continent, Population, LifeExpectancy,
               GNP, ROUND(GNP * 1000000.0 / NULLIF(Population, 0)) AS gnp_per_capita_usd
        FROM country
        WHERE LifeExpectancy IS NOT NULL AND GNP IS NOT NULL AND Population > 0
        ORDER BY LifeExpectancy DESC LIMIT 20
    """,
    "government_forms": """
        SELECT GovernmentForm, COUNT(*) AS countries,
               SUM(Population) AS population
        FROM country GROUP BY GovernmentForm
        ORDER BY countries DESC LIMIT 15
    """,
    "independence_by_decade": """
        SELECT (IndepYear / 10) * 10 AS decade, COUNT(*) AS countries
        FROM country WHERE IndepYear IS NOT NULL AND IndepYear > 0
        GROUP BY decade ORDER BY decade
    """,
    "data_quality_checks": """
        SELECT 'countries with zero population' AS check_name, COUNT(*) AS n
            FROM country WHERE Population = 0
        UNION ALL SELECT 'countries without a capital', COUNT(*)
            FROM country WHERE Capital IS NULL
        UNION ALL SELECT 'countries with no listed city', COUNT(*)
            FROM country co WHERE NOT EXISTS
                (SELECT 1 FROM city ci WHERE ci.CountryCode = co.Code)
        UNION ALL SELECT 'countries missing life expectancy', COUNT(*)
            FROM country WHERE LifeExpectancy IS NULL
        UNION ALL SELECT 'countries missing GNP', COUNT(*)
            FROM country WHERE GNP IS NULL
        UNION ALL SELECT 'language rows at 0.0 percent', COUNT(*)
            FROM countrylanguage WHERE Percentage = 0.0
    """,
}


# --- Stored-procedure equivalents (SQLite has no procedures; these are the
#     parameterised reports that sql/08_stored_procedures.sql defines for
#     MySQL as sp_country_report / sp_continent_report / sp_top_cities). ---
def country_report(conn, code):
    return pd.read_sql_query(
        """SELECT co.*, ci.Name AS capital_city
           FROM country co LEFT JOIN city ci ON ci.ID = co.Capital
           WHERE co.Code = ?""", conn, params=[code])


def continent_report(conn, continent):
    return pd.read_sql_query(
        """SELECT Name AS country, Region, Population, LifeExpectancy
           FROM country WHERE Continent = ?
           ORDER BY Population DESC""", conn, params=[continent])


def top_cities(conn, continent, limit=10):
    return pd.read_sql_query(
        """SELECT ci.Name AS city, co.Name AS country, ci.Population
           FROM city ci JOIN country co ON co.Code = ci.CountryCode
           WHERE co.Continent = ? ORDER BY ci.Population DESC LIMIT ?""",
        conn, params=[continent, limit])


def build_database():
    REPORTS.mkdir(exist_ok=True)
    IMAGES.mkdir(exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    for table in ("country", "city", "countrylanguage"):
        df = pd.read_csv(DATA / f"{table}.csv", keep_default_na=False)
        # Empty cells become NULL only for nullable columns; text columns
        # like city.District legitimately hold '' in the source data.
        nullable = {"IndepYear", "LifeExpectancy", "GNP", "GNPOld",
                    "HeadOfState", "Capital"}
        for col in df.columns:
            if col in nullable:
                df[col] = df[col].replace("", None)
        df.to_sql(table, conn, if_exists="append", index=False)
        print(f"loaded {table}: {len(df)} rows")
    conn.executescript(TRIGGERS)
    conn.commit()
    return conn


def test_triggers():
    """Exercise insert/update/delete triggers on a throwaway copy of the DB."""
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "world_test.db"
        shutil.copy(DB_PATH, copy)
        conn = sqlite3.connect(copy)
        conn.execute(
            "INSERT INTO city VALUES (99999, 'Testville', 'IND', 'Test District', 123456)")
        conn.execute("UPDATE city SET Population = 130000 WHERE ID = 99999")
        conn.execute("UPDATE country SET Population = Population + 1 WHERE Code = 'IND'")
        conn.execute("DELETE FROM city WHERE ID = 99999")
        conn.commit()
        rows = conn.execute(
            "SELECT table_name, record_key, action, old_value, new_value "
            "FROM population_audit_log ORDER BY audit_id").fetchall()
        conn.close()
    return [{"table": r[0], "key": r[1], "action": r[2],
             "old": r[3], "new": r[4]} for r in rows]


def make_charts(results):
    plt.rcParams.update({"figure.dpi": 150, "font.size": 10})
    teal, navy, amber = "#0e7c7b", "#17365d", "#e8a13a"

    def save(fig, name):
        fig.tight_layout()
        fig.savefig(IMAGES / name, bbox_inches="tight")
        plt.close(fig)
        print("chart:", name)

    cont = results["population_by_continent"]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(cont["Continent"], cont["population"] / 1e9, color=teal)
    ax.set_ylabel("Population (billions)")
    ax.set_title("Population by Continent (World Database, ~2000 vintage)")
    for x, y in zip(cont["Continent"], cont["population"] / 1e9):
        ax.text(x, y + 0.05, f"{y:.2f}B", ha="center", fontsize=9)
    plt.setp(ax.get_xticklabels(), rotation=20, ha="right")
    save(fig, "population_by_continent.png")

    fig, ax = plt.subplots(figsize=(6.5, 5))
    nonzero = cont[cont["population"] > 0]
    ax.pie(nonzero["population"], labels=nonzero["Continent"],
           autopct="%1.1f%%", startangle=90,
           colors=[teal, navy, amber, "#7fb3b2", "#c96f4a", "#8e9aaf"])
    ax.set_title("Share of World Population by Continent")
    save(fig, "continent_population_share.png")

    top_c = results["top20_countries_by_population"].head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(top_c["country"], top_c["Population"] / 1e6, color=navy)
    ax.set_xlabel("Population (millions)")
    ax.set_title("Top 10 Most Populated Countries")
    for y, v in enumerate(top_c["Population"] / 1e6):
        ax.text(v + 15, y, f"{v:,.0f}M", va="center", fontsize=9)
    save(fig, "top10_countries.png")

    top_city = results["top20_cities_by_population"].head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(top_city["city"] + " (" + top_city["country"] + ")",
            top_city["Population"] / 1e6, color=amber)
    ax.set_xlabel("Population (millions)")
    ax.set_title("Top 10 Most Populated Cities (as listed in World DB)")
    for y, v in enumerate(top_city["Population"] / 1e6):
        ax.text(v + 0.15, y, f"{v:.1f}M", va="center", fontsize=9)
    save(fig, "top10_cities.png")

    lang = results["top20_languages_by_speakers"].head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(lang["language"], lang["estimated_speakers"] / 1e6, color=teal)
    ax.set_xlabel("Estimated speakers (millions)")
    ax.set_title("Top 10 Languages by Estimated Speakers\n(country population x language %)")
    for y, v in enumerate(lang["estimated_speakers"] / 1e6):
        ax.text(v + 12, y, f"{v:,.0f}M", va="center", fontsize=9)
    save(fig, "top10_languages.png")

    cap = results["capital_share_of_country_top20"].head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(cap["capital_city"] + " (" + cap["country"] + ")",
            cap["capital_share_pct"], color="#c96f4a")
    ax.set_xlabel("Capital population as % of country population")
    ax.set_title("Capitals That Dominate Their Country")
    for y, v in enumerate(cap["capital_share_pct"]):
        ax.text(v + 1, y, f"{v:.1f}%", va="center", fontsize=9)
    save(fig, "capital_share.png")

    dens = results["population_density_top20"].head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(dens["country"], dens["density_per_km2"], color=navy)
    ax.set_xlabel("People per km2")
    ax.set_title("Top 10 Countries by Population Density")
    for y, v in enumerate(dens["density_per_km2"]):
        ax.text(v + 250, y, f"{v:,.0f}", va="center", fontsize=9)
    save(fig, "population_density.png")

    le = results["life_expectancy_and_gnp"]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(le["gnp_per_capita_usd"], le["LifeExpectancy"],
               s=le["Population"] / 2e6 + 30, color=teal, alpha=0.7,
               edgecolors=navy)
    for _, r in le.head(6).iterrows():
        ax.annotate(r["country"], (r["gnp_per_capita_usd"], r["LifeExpectancy"]),
                    fontsize=8, xytext=(4, 4), textcoords="offset points")
    ax.set_xlabel("GNP per capita (USD, World DB vintage)")
    ax.set_ylabel("Life expectancy (years)")
    ax.set_title("Life Expectancy vs GNP per Capita (top-20 life expectancy)")
    save(fig, "life_expectancy_vs_gnp.png")


def main():
    conn = build_database()
    results = {}
    for name, sql in QUERIES.items():
        df = pd.read_sql_query(sql, conn)
        results[name] = df
        df.to_csv(REPORTS / f"{name}.csv", index=False)
        print(f"query {name}: {len(df)} rows")

    # Stored-procedure-equivalent demo outputs
    country_report(conn, "IND").to_csv(REPORTS / "sp_country_report_IND.csv", index=False)
    continent_report(conn, "Asia").to_csv(REPORTS / "sp_continent_report_Asia.csv", index=False)
    top_cities(conn, "Asia", 10).to_csv(REPORTS / "sp_top_cities_Asia.csv", index=False)

    audit_test = test_triggers()
    print("trigger audit test rows:", len(audit_test))
    for row in audit_test:
        print("  ", row)

    kpi = results["kpi_summary"].iloc[0].to_dict()
    cont = results["population_by_continent"]
    top_country = results["top20_countries_by_population"].iloc[0]
    second_country = results["top20_countries_by_population"].iloc[1]
    top_city = results["top20_cities_by_population"].iloc[0]
    top_lang = results["top20_languages_by_speakers"].iloc[0]
    insights = {
        "kpis": {k: int(v) for k, v in kpi.items()},
        "listed_city_share_of_world_pct": round(
            100.0 * kpi["listed_city_population"] / kpi["world_population"], 2),
        "continent_population": {
            r.Continent: {"population": int(r.population),
                          "share_pct": float(r.population_share_pct),
                          "countries": int(r.countries)}
            for r in cont.itertuples()},
        "most_populated_country": {
            "country": top_country["country"],
            "population": int(top_country["Population"]),
            "world_share_pct": float(top_country["world_share_pct"])},
        "second_most_populated_country": {
            "country": second_country["country"],
            "population": int(second_country["Population"]),
            "world_share_pct": float(second_country["world_share_pct"])},
        "most_populated_city": {
            "city": top_city["city"], "country": top_city["country"],
            "population": int(top_city["Population"])},
        "top_language_by_speakers": {
            "language": top_lang["language"],
            "estimated_speakers": int(top_lang["estimated_speakers"]),
            "countries": int(top_lang["countries"])},
        "trigger_audit_test": audit_test,
        "dataset_vintage_note": (
            "MySQL World Database sample data (Statistics Finland based); "
            "population figures are circa 2000, not current census values."),
    }
    (REPORTS / "insights.json").write_text(json.dumps(insights, indent=2))
    print(json.dumps(insights, indent=2))

    make_charts(results)
    conn.close()
    print("Done. DB:", DB_PATH)


if __name__ == "__main__":
    main()
