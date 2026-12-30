"""Parse the official MySQL World Database dump (data/world.sql) into CSVs.

The dump is parsed as text (INSERT value tuples only); no SQL from the file
is executed. Output: data/country.csv, data/city.csv, data/countrylanguage.csv
"""
import csv
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"

COLUMNS = {
    "country": ["Code", "Name", "Continent", "Region", "SurfaceArea", "IndepYear",
                "Population", "LifeExpectancy", "GNP", "GNPOld", "LocalName",
                "GovernmentForm", "HeadOfState", "Capital", "Code2"],
    "city": ["ID", "Name", "CountryCode", "District", "Population"],
    "countrylanguage": ["CountryCode", "Language", "IsOfficial", "Percentage"],
}


def parse_tuples(text):
    """Yield lists of Python values from a VALUES (...),(...) string."""
    i, n = 0, len(text)
    while i < n:
        if text[i] != "(":
            i += 1
            continue
        i += 1
        row, buf, in_str = [], "", False
        while i < n:
            ch = text[i]
            if in_str:
                if ch == "\\" and i + 1 < n:
                    nxt = text[i + 1]
                    buf += {"n": "\n", "t": "\t", "r": "\r"}.get(nxt, nxt)
                    i += 2
                    continue
                if ch == "'":
                    if i + 1 < n and text[i + 1] == "'":
                        buf += "'"
                        i += 2
                        continue
                    in_str = False
                    i += 1
                    continue
                buf += ch
                i += 1
                continue
            if ch == "'":
                in_str = True
                i += 1
            elif ch == ",":
                row.append(buf.strip())
                buf = ""
                i += 1
            elif ch == ")":
                row.append(buf.strip())
                i += 1
                break
            else:
                buf += ch
                i += 1
        yield row


def clean(value):
    if value.upper() == "NULL":
        return ""
    return value


def main():
    sql = (DATA / "world.sql").read_text(encoding="utf-8", errors="replace")
    for table, cols in COLUMNS.items():
        rows = []
        for match in re.finditer(
            r"INSERT INTO `" + table + r"` VALUES (.*?);\s*\n", sql, re.S
        ):
            for tup in parse_tuples(match.group(1)):
                assert len(tup) == len(cols), (table, tup)
                rows.append([clean(v) for v in tup])
        out = DATA / f"{table}.csv"
        with out.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(cols)
            writer.writerows(rows)
        print(f"{table}: {len(rows)} rows -> {out.name}")


if __name__ == "__main__":
    main()
