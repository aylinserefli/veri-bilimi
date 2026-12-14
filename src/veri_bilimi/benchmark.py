"""Veri erisim yollari ve indeks etkisi icin olcumler.

Iki sey olcer:
1. Egitim verisini veritabanindan cekme suresi: dogrudan SQL ile API uzerinden.
2. Indeksin sorgu suresine etkisi (EXPLAIN ANALYZE ile).

Indeks denemesi bir islem (transaction) icinde yapilir ve sonunda geri alinir,
yani veritabaninda hicbir kalici degisiklik birakmaz.

Calistirmadan once API acik olmali:
    uv run uvicorn veri_bilimi.api:app --port 8000
Sonra:
    uv run python -m veri_bilimi.benchmark
"""

import json
import statistics
import time
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from veri_bilimi.api_client import load_data_from_api
from veri_bilimi.data_loader import load_data
from veri_bilimi.db import engine

PROJECT_DIR = Path(__file__).resolve().parents[2]

SQL_REPEATS = 3
INDEX_REPEATS = 5

INDEX_TESTS = [
    {
        "name": "lead_time >= 400 (secici sorgu)",
        "query": (
            "SELECT COUNT(*), AVG(is_canceled) FROM hotel_bookings WHERE lead_time >= 400"
        ),
        "index": "CREATE INDEX idx_bench_lead_time ON hotel_bookings (lead_time)",
    },
    {
        "name": "country = 'PRT' (secici olmayan sorgu)",
        "query": (
            "SELECT COUNT(*), AVG(is_canceled) FROM hotel_bookings WHERE country = 'PRT'"
        ),
        "index": "CREATE INDEX idx_bench_country ON hotel_bookings (country)",
    },
]


def timed(function):
    start = time.perf_counter()
    result = function()
    return time.perf_counter() - start, result


def measure_loading():
    rows = []

    sql_times = []
    sql_rows = 0
    for _ in range(SQL_REPEATS):
        seconds, df = timed(load_data)
        sql_times.append(seconds)
        sql_rows = len(df)
    rows.append(
        {
            "test": "Veri yukleme",
            "yontem": "Dogrudan SQL (pandas.read_sql)",
            "olcum": f"{statistics.median(sql_times):.2f} sn",
            "aciklama": f"{sql_rows} satir, {SQL_REPEATS} denemenin medyani",
        }
    )

    seconds, df = timed(load_data_from_api)
    rows.append(
        {
            "test": "Veri yukleme",
            "yontem": "FastAPI uzerinden (1000'erlik sayfalar)",
            "olcum": f"{seconds:.2f} sn",
            "aciklama": f"{len(df)} satir, tek olcum",
        }
    )
    return rows


def find_scan(node):
    if "Scan" in node["Node Type"]:
        return node["Node Type"]
    for child in node.get("Plans", []):
        found = find_scan(child)
        if found:
            return found
    return None


def explain(connection, query):
    raw = connection.execute(text(f"EXPLAIN (ANALYZE, FORMAT JSON) {query}")).scalar()
    plan = json.loads(raw) if isinstance(raw, str) else raw
    root = plan[0]
    return root["Execution Time"], find_scan(root["Plan"])


def median_execution(connection, query):
    explain(connection, query)  # ilk calistirma: onbellegi isitir, olculmez
    times = []
    scan = None
    for _ in range(INDEX_REPEATS):
        milliseconds, scan = explain(connection, query)
        times.append(milliseconds)
    return statistics.median(times), scan


def measure_indexes():
    rows = []

    with engine.connect() as connection:
        for test in INDEX_TESTS:
            before, scan_before = median_execution(connection, test["query"])

            connection.execute(text(test["index"]))
            connection.execute(text("ANALYZE hotel_bookings"))

            after, scan_after = median_execution(connection, test["query"])

            # Indeks bu islemin icinde olusturuldu, geri alinca kaybolur.
            connection.rollback()

            rows.append(
                {
                    "test": f"Indeks: {test['name']}",
                    "yontem": f"Indeksiz ({scan_before})",
                    "olcum": f"{before:.2f} ms",
                    "aciklama": f"{INDEX_REPEATS} denemenin medyani",
                }
            )
            rows.append(
                {
                    "test": f"Indeks: {test['name']}",
                    "yontem": f"Indeksli ({scan_after})",
                    "olcum": f"{after:.2f} ms",
                    "aciklama": f"{INDEX_REPEATS} denemenin medyani",
                }
            )
    return rows


def main():
    print("Veri yukleme olculuyor (API yuklemesi birkac dakika surebilir)...")
    rows = measure_loading()

    print("Indeks etkisi olculuyor...")
    rows += measure_indexes()

    result = pd.DataFrame(rows)
    print()
    print(result.to_string(index=False))

    output = PROJECT_DIR / "reports" / "benchmark.csv"
    result.to_csv(output, index=False)
    print("\nKaydedildi:", output)


if __name__ == "__main__":
    main()
