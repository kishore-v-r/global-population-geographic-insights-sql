"""Build the PDF report and the executed Jupyter notebook.

Run after analysis.py:  python build_deliverables.py
Outputs:
  reports/Global_Population_Geographic_Insights_Report.pdf
  Global_Population_Geographic_Insights.ipynb  (cells executed, outputs embedded)
"""
import contextlib
import io
import json
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import nbformat
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages

BASE = Path(__file__).resolve().parent
REPORTS, IMAGES = BASE / "reports", BASE / "images"
INSIGHTS = json.loads((REPORTS / "insights.json").read_text())
KPI = INSIGHTS["kpis"]


def fmt(n):
    return f"{int(n):,}"


def text_page(pdf, title, lines):
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.text(0.08, 0.94, title, fontsize=17, weight="bold", color="#17365d")
    y = 0.89
    for line in lines:
        if line == "":
            y -= 0.018
            continue
        wrapped = textwrap.wrap(line, width=95) or [""]
        for w in wrapped:
            fig.text(0.08, y, w, fontsize=10.5)
            y -= 0.024
        y -= 0.006
    fig.text(0.08, 0.04, "Kishore V R | Sapphire IQ AI/ML Internship - Project 5",
             fontsize=8, color="gray")
    pdf.savefig(fig)
    plt.close(fig)


def chart_page(pdf, title, image, caption_lines):
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.text(0.08, 0.94, title, fontsize=16, weight="bold", color="#17365d")
    ax = fig.add_axes([0.06, 0.42, 0.88, 0.46])
    ax.imshow(mpimg.imread(IMAGES / image))
    ax.axis("off")
    y = 0.36
    for line in caption_lines:
        for w in textwrap.wrap(line, width=95):
            fig.text(0.08, y, w, fontsize=10.5)
            y -= 0.024
        y -= 0.008
    fig.text(0.08, 0.04, "Kishore V R | Sapphire IQ AI/ML Internship - Project 5",
             fontsize=8, color="gray")
    pdf.savefig(fig)
    plt.close(fig)


def build_pdf():
    cont = pd.read_csv(REPORTS / "population_by_continent.csv")
    top_c = pd.read_csv(REPORTS / "top20_countries_by_population.csv")
    top_city = pd.read_csv(REPORTS / "top20_cities_by_population.csv")
    lang = pd.read_csv(REPORTS / "top20_languages_by_speakers.csv")
    dq = pd.read_csv(REPORTS / "data_quality_checks.csv")
    out = REPORTS / "Global_Population_Geographic_Insights_Report.pdf"
    with PdfPages(out) as pdf:
        text_page(pdf, "Global Population & Geographic\nInsights Using SQL", [
            "Sapphire IQ AI/ML Internship - Project 5",
            "Author: Kishore V R",
            "",
            "Objective: analyse the MySQL World Database (country, city and",
            "countrylanguage tables) with SQL to understand where people live,",
            "which countries and cities are most populated, how population is",
            "distributed across continents and regions, and which languages are",
            "spoken most - then automate the reporting with views and stored",
            "procedures and track data changes with triggers and an audit log.",
            "",
            "KEY NUMBERS (World Database, population figures circa 2000)",
            f"- Countries / territories: {KPI['countries']}",
            f"- Cities listed: {fmt(KPI['cities'])}",
            f"- Language rows: {KPI['language_rows']} "
            f"({KPI['distinct_languages']} distinct languages)",
            f"- World population in dataset: {fmt(KPI['world_population'])}",
            f"- Population in listed cities: {fmt(KPI['listed_city_population'])} "
            f"({INSIGHTS['listed_city_share_of_world_pct']}% of world)",
            f"- Continents: {KPI['continents']}   Regions: {KPI['regions']}",
            "",
            "Note on data vintage: the World Database is a sample dataset",
            "(based on Statistics Finland figures). Its population values are",
            "circa 2000 - China and India are the top two countries, and the",
            "world total is about 6.08 billion. Treat results as a SQL",
            "analysis exercise on that snapshot, not as current census data.",
        ])
        lines = ["Population by continent (SQL GROUP BY on country):", ""]
        for r in cont.itertuples():
            lines.append(
                f"- {r.Continent}: {fmt(r.population)} people "
                f"({r.population_share_pct}% of world), {r.countries} countries")
        lines += [
            "",
            "Asia alone holds about 61% of the dataset's world population -",
            "more than Africa, Europe and the Americas combined. Any global",
            "product, language or infrastructure decision in this snapshot is",
            "dominated by Asia, while Oceania is only 0.5% and Antarctica has",
            "no permanent population.",
        ]
        text_page(pdf, "1. Population Distribution by Continent", lines)
        chart_page(pdf, "Continent Chart", "population_by_continent.png", [
            "Asia: 3.71 billion (60.95%). Africa: 784 million (12.91%).",
            "Europe: 730 million (12.01%). North America: 483 million (7.95%).",
            "South America: 346 million (5.69%). Oceania: 30 million (0.50%).",
        ])
        lines = ["Top 10 countries by population:", ""]
        for i, r in enumerate(top_c.head(10).itertuples(), 1):
            lines.append(f"{i}. {r.country} ({r.Continent}) - "
                         f"{fmt(r.Population)} ({r.world_share_pct}% of world)")
        lines += [
            "",
            "China (1.278B, 21.02%) and India (1.014B, 16.68%) together are",
            "37.7% of the world in this snapshot - over one in three people.",
            "The next country, the United States (278M), is under a quarter",
            "of India's population, so the top two are in a league of their own.",
        ]
        text_page(pdf, "2. Most Populated Countries", lines)
        chart_page(pdf, "Top Countries Chart", "top10_countries.png", [
            "Six of the top 10 countries are in Asia (China, India, Indonesia,",
            "Pakistan, Bangladesh, Japan), which explains Asia's continent share.",
        ])
        lines = ["Top 10 cities by population (JOIN city -> country):", ""]
        for i, r in enumerate(top_city.head(10).itertuples(), 1):
            lines.append(f"{i}. {r.city}, {r.country} - {fmt(r.Population)} "
                         f"({r.share_of_country_pct}% of its country)")
        lines += [
            "",
            "Mumbai (Bombay) is the largest listed city at 10.5 million, just",
            "ahead of Seoul (9.98M) and Sao Paulo (9.97M). Seoul is 21.31% of",
            "South Korea's population, while Mumbai is only 1.04% of India -",
            "city size and national concentration are very different stories.",
            "Listed cities together hold 23.52% of world population; the rest",
            "live outside the listed cities (smaller towns and rural areas).",
        ]
        text_page(pdf, "3. Most Populated Cities", lines)
        chart_page(pdf, "Top Cities Chart", "top10_cities.png", [
            "Seven of the top 10 cities are in Asia. City populations here are",
            "city-proper figures from the sample data, not metro-area totals.",
        ])
        lines = ["Estimated speakers = SUM(country population x language % / 100):",
                 ""]
        for i, r in enumerate(lang.head(10).itertuples(), 1):
            lines.append(f"{i}. {r.language} - {fmt(r.estimated_speakers)} "
                         f"speakers, listed in {r.countries} countries, "
                         f"official in {r.official_in_countries}")
        lines += [
            "",
            "Chinese is by far the most spoken language in this snapshot",
            "(about 1.19B estimated speakers), followed by Hindi (406M) and",
            "Spanish (355M). English is only 4th by speakers (347M) but is",
            "official in the most countries (44 of the 60 where it is listed),",
            "which is why it works as a global business language. Canada,",
            "China, India, Russia and the USA each list 12 languages - the",
            "most multilingual entries in the dataset.",
        ]
        text_page(pdf, "4. Language Insights", lines)
        chart_page(pdf, "Languages Chart", "top10_languages.png", [
            "Speaker estimates assume the language percentage applies evenly",
            "to each country's whole population, so they are approximations.",
        ])
        chart_page(pdf, "Capital City Dominance", "capital_share.png", [
            "In city-states and small territories the capital is most of the",
            "country: Macao 92.49%, Pitcairn 84.0%, Saint-Pierre 82.97%.",
            "Singapore (112.64%) and Gibraltar (108.1%) exceed 100% in the",
            "source data - a known inconsistency in the sample dataset where",
            "city and country figures come from different reference years.",
            "Flagging this is part of the data-quality check in the project.",
        ])
        chart_page(pdf, "Population Density", "population_density.png", [
            "Macao (26,278 people/km2) and Monaco (22,667/km2) are the densest",
            "entries, followed by Hong Kong (6,309/km2) and Singapore",
            "(5,772/km2). Among large countries, Bangladesh (897/km2) is",
            "exceptionally dense for its size.",
        ])
        text_page(pdf, "5. Reporting Automation: Views, Procedures, Triggers", [
            "Views (sql/07_views_reports.sql) package the repeated reports:",
            "v_continent_summary, v_capital_cities, v_language_speakers and",
            "v_country_report, so management queries stay one line long.",
            "",
            "Stored procedures (sql/08_stored_procedures.sql, MySQL syntax):",
            "- sp_country_report(code): country profile + languages + top cities",
            "- sp_continent_report(continent): all countries of a continent",
            "- sp_top_cities(continent, n): largest cities of a continent",
            "- sp_management_summary(): continent summary + top 5 countries",
            "SQLite has no stored procedures, so analysis.py provides the same",
            "parameterised reports as Python functions and exports demo CSVs.",
            "",
            "Triggers + audit log (sql/09_triggers_audit_log.sql): every INSERT,",
            "population UPDATE or DELETE on city, and every population UPDATE",
            "on country, writes a row to population_audit_log with old and new",
            "values and a timestamp. Tested on a copy of the database: insert",
            "Testville (123,456), update it to 130,000, update India's",
            "population by +1, delete Testville -> exactly 4 audit rows with",
            "the correct old/new values (see reports/insights.json).",
            "",
            "Recommendations for management use of this snapshot:",
            "- Prioritise Asia (61% of population) for reach; localise first",
            "  into Chinese, Hindi, Spanish and English.",
            "- Treat capital-city concentration as a risk/opportunity signal:",
            "  in small states one city is the whole market.",
            "- Refresh the dataset before real decisions - figures are circa",
            "  2000 (India has since passed China in current estimates).",
        ])
        lines = ["Data-quality checks (SQL, see reports/data_quality_checks.csv):",
                 ""]
        for r in dq.itertuples():
            lines.append(f"- {r.check_name}: {r.n}")
        lines += [
            "",
            "The 7 zero-population entries are Antarctic territories and",
            "similar uninhabited territories; they also have no capital and",
            "no listed city. 65 language rows sit at 0.0% (languages present",
            "but below rounding), so speaker estimates slightly undercount",
            "small language communities.",
            "",
            "How to reproduce: python prepare_data.py (CSV export from",
            "data/world.sql), python analysis.py (build data/world.db, run",
            "queries, charts, reports), python build_deliverables.py",
            "(this PDF + notebook). MySQL users can load data/world.sql",
            "directly and run the numbered files in sql/.",
        ]
        text_page(pdf, "6. Data Quality & Reproducibility", lines)
    print("PDF:", out, out.stat().st_size, "bytes")


NOTEBOOK_CELLS = [
    ("md", "# Global Population & Geographic Insights Using SQL\n\n"
           "**Sapphire IQ AI/ML Internship - Project 5** | Kishore V R\n\n"
           "Analysis of the MySQL World Database (`country`, `city`, "
           "`countrylanguage`) using SQL. Population figures in this sample "
           "dataset are circa 2000 (world total ~6.08B), so results describe "
           "that snapshot, not current census values.\n\n"
           "Run `python analysis.py` first to build `data/world.db`, or run "
           "the setup cell below."),
    ("code", "import sqlite3\nimport pandas as pd\n\n"
             "conn = sqlite3.connect('data/world.db')\n"
             "pd.read_sql_query(\"SELECT name, type FROM sqlite_master \"\n"
             "                  \"WHERE type IN ('table','view','trigger') \"\n"
             "                  \"ORDER BY type, name\", conn)"),
    ("md", "## 1. Headline numbers"),
    ("code", "pd.read_sql_query('''\n"
             "SELECT (SELECT COUNT(*) FROM country) AS countries,\n"
             "       (SELECT COUNT(*) FROM city) AS cities,\n"
             "       (SELECT COUNT(*) FROM countrylanguage) AS language_rows,\n"
             "       (SELECT COUNT(DISTINCT Language) FROM countrylanguage)\n"
             "           AS distinct_languages,\n"
             "       (SELECT SUM(Population) FROM country) AS world_population\n"
             "''', conn)"),
    ("md", "## 2. Population distribution by continent"),
    ("code", "pd.read_sql_query(\n"
             "    'SELECT * FROM v_continent_summary ORDER BY population DESC', conn)"),
    ("md", "Asia holds ~61% of the snapshot's world population - more than "
           "Africa, Europe and the Americas combined."),
    ("md", "## 3. Most populated countries"),
    ("code", "pd.read_sql_query('''\n"
             "SELECT Name AS country, Continent, Population,\n"
             "       ROUND(100.0 * Population /\n"
             "             (SELECT SUM(Population) FROM country), 2) AS world_share_pct\n"
             "FROM country ORDER BY Population DESC LIMIT 10\n"
             "''', conn)"),
    ("md", "## 4. Most populated cities (JOIN city -> country)"),
    ("code", "pd.read_sql_query('''\n"
             "SELECT ci.Name AS city, co.Name AS country, ci.Population,\n"
             "       ROUND(100.0 * ci.Population / co.Population, 2)\n"
             "           AS share_of_country_pct\n"
             "FROM city ci JOIN country co ON co.Code = ci.CountryCode\n"
             "ORDER BY ci.Population DESC LIMIT 10\n"
             "''', conn)"),
    ("md", "## 5. Capital cities (JOIN on country.Capital = city.ID)"),
    ("code", "pd.read_sql_query(\n"
             "    'SELECT * FROM v_capital_cities ORDER BY capital_population DESC LIMIT 10',\n"
             "    conn)"),
    ("md", "## 6. Languages by estimated speakers"),
    ("code", "pd.read_sql_query(\n"
             "    'SELECT * FROM v_language_speakers ORDER BY estimated_speakers DESC LIMIT 10',\n"
             "    conn)"),
    ("md", "Chinese (~1.19B) leads, then Hindi and Spanish. English is 4th by "
           "speakers but official in the most countries (44)."),
    ("md", "## 7. Stored-procedure equivalent: country report for India\n\n"
           "MySQL version: `CALL sp_country_report('IND');` "
           "(see `sql/08_stored_procedures.sql`). SQLite equivalent below."),
    ("code", "from analysis import country_report, top_cities\n"
             "country_report(conn, 'IND')[['Code', 'Name', 'Continent', 'Region',\n"
             "                            'Population', 'capital_city']]"),
    ("code", "top_cities(conn, 'Asia', 10)"),
    ("md", "## 8. Triggers + audit log test\n\n"
           "Insert/update/delete on a throwaway copy of the DB; every change "
           "must land in `population_audit_log`."),
    ("code", "from analysis import test_triggers\n"
             "for row in test_triggers():\n"
             "    print(row)"),
    ("md", "## Conclusion\n\n"
           "- Asia = 60.95% of world population in this snapshot; China + India "
           "= 37.7%.\n"
           "- Mumbai is the largest listed city (10.5M); listed cities hold "
           "23.52% of world population.\n"
           "- Chinese, Hindi, Spanish and English are the top languages by "
           "estimated speakers; English is official in the most countries.\n"
           "- Views, stored procedures (MySQL) and triggers + audit log "
           "automate reporting and change tracking.\n"
           "- Caveat: data vintage is circa 2000 - refresh before real "
           "decisions."),
]


def build_notebook():
    nb = nbformat.v4.new_notebook()
    nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python",
                                  "name": "python3"},
                   "language_info": {"name": "python"}}
    namespace = {}
    count = 0
    for kind, source in NOTEBOOK_CELLS:
        if kind == "md":
            nb.cells.append(nbformat.v4.new_markdown_cell(source))
            continue
        count += 1
        cell = nbformat.v4.new_code_cell(source)
        cell.execution_count = count
        stdout = io.StringIO()
        result_repr = None
        try:
            import ast
            with contextlib.redirect_stdout(stdout), contextlib.chdir(BASE):
                tree = ast.parse(source)
                if tree.body and isinstance(tree.body[-1], ast.Expr):
                    body = ast.Module(body=tree.body[:-1], type_ignores=[])
                    exec(compile(body, "<cell>", "exec"), namespace)
                    expr = ast.Expression(tree.body[-1].value)
                    value = eval(compile(expr, "<cell>", "eval"), namespace)
                    if value is not None:
                        result_repr = repr(value)
                else:
                    exec(compile(tree, "<cell>", "exec"), namespace)
        except Exception as exc:  # keep notebook honest if a cell fails
            result_repr = f"ERROR: {type(exc).__name__}: {exc}"
        outputs = []
        if stdout.getvalue():
            outputs.append(nbformat.v4.new_output(
                "stream", name="stdout", text=stdout.getvalue()))
        if result_repr:
            outputs.append(nbformat.v4.new_output(
                "execute_result", execution_count=count,
                data={"text/plain": result_repr}, metadata={}))
        cell.outputs = outputs
        nb.cells.append(cell)
    out = BASE / "Global_Population_Geographic_Insights.ipynb"
    nbformat.write(nb, out)
    print("Notebook:", out, out.stat().st_size, "bytes,", count, "code cells executed")


if __name__ == "__main__":
    build_pdf()
    build_notebook()
