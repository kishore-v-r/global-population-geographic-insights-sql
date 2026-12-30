# Global Population & Geographic Insights Using SQL

Sapphire IQ AI/ML Internship — **Project 5** | Kishore V R

SQL analysis of the **MySQL World Database** (`country`, `city`,
`countrylanguage`) to understand where people live: the most populated
countries and cities, population distribution across continents and regions,
capital-city concentration, and the world's most spoken languages — with
reporting automated through **views** and **stored procedures**, and data
changes tracked with **triggers + an audit log**.

**Report:** `reports/Global_Population_Geographic_Insights_Report.pdf` ·
**Notebook:** `Global_Population_Geographic_Insights.ipynb` ·
**SQL:** `sql/01`–`sql/09`

> ⚠️ **Data vintage:** the World Database is a sample dataset (based on
> Statistics Finland figures). Its population values are **circa 2000** —
> world total ≈ 6.08 billion, China ahead of India. Results describe that
> snapshot, not current census data. Refresh the data before any real
> decision.

## Key numbers

| Metric | Value |
|---|---|
| Countries / territories | **239** |
| Cities listed | **4,079** |
| Language rows (distinct languages) | **984** (458) |
| World population (dataset) | **6,078,749,450** |
| Population in listed cities | **1,429,559,884** (23.52% of world) |
| Continents / regions | 7 / 25 |

## Dataset & schema

Source: official MySQL World Database (`data/world.sql`, downloaded from
MySQL's sample-database distribution — the same `world.sql` shared in the
Sapphire IQ study-material Drive folder). `prepare_data.py` parses the dump
into CSVs; `analysis.py` builds a SQLite mirror at `data/world.db` with the
same schema, so every query runs without a MySQL server. MySQL users can load
`data/world.sql` directly and run the files in `sql/`.

```
country (239 rows)                     city (4,079 rows)
┌──────────────────────────────┐       ┌─────────────────────────┐
│ Code (PK)          CHAR(3)   │◄──┐   │ ID (PK)                 │
│ Name, Continent, Region      │   └───│ CountryCode (FK)        │
│ SurfaceArea, IndepYear       │       │ Name, District          │
│ Population, LifeExpectancy   │       │ Population              │
│ GNP, GNPOld, LocalName       │       └───────────▲─────────────┘
│ GovernmentForm, HeadOfState  │                   │
│ Capital (FK → city.ID) ──────┼───────────────────┘
│ Code2                        │
└──────────────▲───────────────┘       countrylanguage (984 rows)
               │                       ┌─────────────────────────┐
               └───────────────────────│ CountryCode (PK, FK)    │
                                       │ Language (PK)           │
                                       │ IsOfficial (T/F)        │
                                       │ Percentage              │
                                       └─────────────────────────┘
```

| Table | Columns |
|---|---|
| `country` | Code, Name, Continent, Region, SurfaceArea, IndepYear, Population, LifeExpectancy, GNP, GNPOld, LocalName, GovernmentForm, HeadOfState, Capital, Code2 |
| `city` | ID, Name, CountryCode, District, Population |
| `countrylanguage` | CountryCode, Language, IsOfficial, Percentage |

## Tools

MySQL 8 (SQL files, stored procedures, triggers) · SQLite (executable mirror
in `data/world.db`) · Python (pandas, matplotlib) for running queries,
exporting report CSVs, charts, PDF report and notebook.

## How to run

```bash
pip install -r requirements.txt
python prepare_data.py       # data/world.sql -> country/city/countrylanguage CSVs
python analysis.py           # build data/world.db, run SQL queries,
                             # export reports/*.csv + insights.json, charts in images/
python build_deliverables.py # PDF report + executed notebook
```

MySQL route:

```bash
mysql -u root -p < data/world.sql
mysql -u root -p world < sql/03_most_populated.sql   # etc.
```

## SQL coverage (`sql/`)

| File | Covers |
|---|---|
| `01_schema_and_load.sql` | Schema mirroring MySQL world + load instructions (MySQL & CSV) |
| `02_basic_exploration.sql` | Row counts, headline totals, data-quality checks |
| `03_most_populated.sql` | Top countries/cities, world share, largest city per continent (window function) |
| `04_continent_region_distribution.sql` | Continent/region distribution, density, independence decades |
| `05_joins_capitals_and_cities.sql` | Capital JOIN (`Capital = city.ID`), cities per country (LEFT JOIN), anti-join |
| `06_language_analysis.sql` | Estimated speakers, multilingual countries, official languages |
| `07_views_reports.sql` | `v_continent_summary`, `v_capital_cities`, `v_language_speakers`, `v_country_report` |
| `08_stored_procedures.sql` | MySQL procedures `sp_country_report`, `sp_continent_report`, `sp_top_cities`, `sp_management_summary` (SQLite equivalents in `analysis.py`) |
| `09_triggers_audit_log.sql` | `population_audit_log` + INSERT/UPDATE/DELETE triggers (MySQL + tested SQLite version) |

Example — estimated speakers per language:

```sql
SELECT cl.Language,
       COUNT(*) AS countries,
       SUM(cl.IsOfficial = 'T') AS official_in_countries,
       ROUND(SUM(co.Population * cl.Percentage / 100.0)) AS estimated_speakers
FROM countrylanguage cl
JOIN country co ON co.Code = cl.CountryCode
GROUP BY cl.Language
ORDER BY estimated_speakers DESC
LIMIT 20;
```

## Results

### Population by continent

| Continent | Countries | Population | Share |
|---|---:|---:|---:|
| Asia | 51 | 3,705,025,700 | **60.95%** |
| Africa | 58 | 784,475,000 | 12.91% |
| Europe | 46 | 730,074,600 | 12.01% |
| North America | 37 | 482,993,000 | 7.95% |
| South America | 14 | 345,780,000 | 5.69% |
| Oceania | 28 | 30,401,150 | 0.50% |
| Antarctica | 5 | 0 | 0.00% |

### Top 10 countries

| # | Country | Continent | Population | World share |
|---:|---|---|---:|---:|
| 1 | China | Asia | 1,277,558,000 | 21.02% |
| 2 | India | Asia | 1,013,662,000 | 16.68% |
| 3 | United States | North America | 278,357,000 | 4.58% |
| 4 | Indonesia | Asia | 212,107,000 | 3.49% |
| 5 | Brazil | South America | 170,115,000 | 2.80% |
| 6 | Pakistan | Asia | 156,483,000 | 2.57% |
| 7 | Russian Federation | Europe | 146,934,000 | 2.42% |
| 8 | Bangladesh | Asia | 129,155,000 | 2.12% |
| 9 | Japan | Asia | 126,714,000 | 2.08% |
| 10 | Nigeria | Africa | 111,506,000 | 1.83% |

### Top 10 cities

| # | City | Country | Population | Share of country |
|---:|---|---|---:|---:|
| 1 | Mumbai (Bombay) | India | 10,500,000 | 1.04% |
| 2 | Seoul | South Korea | 9,981,619 | 21.31% |
| 3 | São Paulo | Brazil | 9,968,485 | 5.86% |
| 4 | Shanghai | China | 9,696,300 | 0.76% |
| 5 | Jakarta | Indonesia | 9,604,900 | 4.53% |
| 6 | Karachi | Pakistan | 9,269,265 | 5.92% |
| 7 | Istanbul | Turkey | 8,787,958 | 13.20% |
| 8 | Ciudad de México | Mexico | 8,591,309 | 8.69% |
| 9 | Moscow | Russian Federation | 8,389,200 | 5.71% |
| 10 | New York | United States | 8,008,278 | 2.88% |

### Top 10 languages by estimated speakers

| # | Language | Est. speakers | Countries | Official in |
|---:|---|---:|---:|---:|
| 1 | Chinese | 1,191,843,539 | 19 | 2 |
| 2 | Hindi | 405,633,070 | 8 | 1 |
| 3 | Spanish | 355,029,462 | 28 | 20 |
| 4 | English | 347,077,867 | 60 | 44 |
| 5 | Arabic | 233,839,239 | 33 | 22 |
| 6 | Bengali | 209,304,719 | 2 | 1 |
| 7 | Portuguese | 177,595,269 | 12 | 6 |
| 8 | Russian | 160,807,561 | 17 | 3 |
| 9 | Japanese | 126,814,108 | 4 | 1 |
| 10 | Punjabi | 104,025,371 | 3 | 0 |

## Key insights

- **Asia dominates:** 60.95% of world population — more than Africa, Europe
  and the Americas combined. Eastern Asia (24.80%) and Southern & Central
  Asia (24.52%) are the two largest regions.
- **China + India = 37.7% of humanity** in this snapshot (21.02% + 16.68%);
  the #3 country (USA, 4.58%) is less than a quarter of India's population.
- **Mumbai is the largest listed city (10.5M)**, but only 1.04% of India,
  while Seoul is 21.31% of South Korea — city size ≠ national concentration.
  Seoul is also the largest capital city; Beijing ("Peking", 7.47M) is only
  0.58% of China.
- **Listed cities hold 23.52% of world population** (1.43B of 6.08B); China
  lists the most cities (363), then India (341) and the USA (274). Japan's
  listed cities cover 61.53% of its population vs China's 13.77%.
- **Chinese is the most spoken language (~1.19B est. speakers)**, then Hindi
  (406M) and Spanish (355M). English is 4th by speakers (347M) but official
  in the most countries (44) — reach vs. official status are different
  advantages. Canada, China, India, Russia and the USA each list 12
  languages, the most in the dataset.
- **Density extremes:** Macao (26,278/km²) and Monaco (22,667/km²) lead;
  Bangladesh (897/km²) is exceptionally dense for a large country.
- **Data-quality flags found by SQL:** 7 zero-population territories (also no
  capital/city), 17 countries missing life expectancy, 65 language rows at
  0.0%, and Singapore/Gibraltar capitals exceeding 100% of country
  population (112.64% / 108.10%) — a reference-year inconsistency in the
  source data, caught by the capital-share query.

## Reporting automation & change tracking

- **Views** package the repeated reports so management queries stay one line:
  `SELECT * FROM v_continent_summary ORDER BY population DESC;`
- **Stored procedures** (MySQL, `sql/08_stored_procedures.sql`):
  `CALL sp_country_report('IND');`, `CALL sp_top_cities('Asia', 10);` etc.
  SQLite has no procedures, so `analysis.py` provides identical parameterised
  functions (`country_report`, `continent_report`, `top_cities`) and exports
  demo outputs to `reports/sp_*.csv`.
- **Triggers + audit log** (`sql/09_triggers_audit_log.sql`): INSERT / UPDATE /
  DELETE on `city` and population UPDATE on `country` write old/new values to
  `population_audit_log`. Verified on a throwaway DB copy in `analysis.py`:
  insert Testville (123,456) → update to 130,000 → India population +1 →
  delete Testville produced exactly 4 correct audit rows
  (`reports/insights.json` → `trigger_audit_test`). The shipped
  `data/world.db` starts with an empty audit log and triggers installed.

## Project structure

```
prepare_data.py        parse data/world.sql -> CSVs
analysis.py            build SQLite DB, run queries, export reports + charts,
                       stored-procedure equivalents, trigger test
build_deliverables.py  PDF report + executed notebook
Global_Population_Geographic_Insights.ipynb
data/                  world.sql, country.csv, city.csv, countrylanguage.csv, world.db
sql/                   01 schema/load ... 09 triggers/audit log
images/                8 charts
reports/               PDF report, insights.json, 18 result CSVs
```

## Charts

![Population by continent](images/population_by_continent.png)
![Continent share](images/continent_population_share.png)
![Top 10 countries](images/top10_countries.png)
![Top 10 cities](images/top10_cities.png)
![Top 10 languages](images/top10_languages.png)
![Capital share](images/capital_share.png)
![Population density](images/population_density.png)
![Life expectancy vs GNP](images/life_expectancy_vs_gnp.png)

---

**Author:** Kishore V R · AI & Data Science, Velammal Engineering College ·
Sapphire IQ AI/ML Internship, Project 5
