"""Показатели прогонов Locust из CSV (строка Aggregated) и фактическая длительность по *_stats_history.csv.

Запуск: python metrics.py <каталог load-results> P1 P5 P10 ...
"""
import csv
import sys
from pathlib import Path

d = Path(sys.argv[1])
runs = sys.argv[2:]


def agg(name):
    with open(d / f"{name}_stats.csv", encoding="utf-8") as f:
        return next(r for r in csv.DictReader(f) if r["Name"] == "Aggregated")


def history(name):
    with open(d / f"{name}_stats_history.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    ts = [int(r["Timestamp"]) for r in rows]
    users = max(int(r["User Count"]) for r in rows)
    return ts[-1] - ts[0], users


hdr = f"{'Прогон':<7}{'польз.':>7}{'длит.,с':>8}{'N':>6}{'F':>4}{'RPS':>7}{'E,%':>7}{'avg':>7}{'p50':>6}{'p95':>6}{'p99':>6}{'max':>7}"
print(hdr)
print("-" * len(hdr))
for r in runs:
    a = agg(r)
    n, fl = int(a["Request Count"]), int(a["Failure Count"])
    dur, users = history(r)
    e = f"{fl / n * 100:.2f}" if n else "—"
    print(f"{r:<7}{users:>7}{dur:>8}{n:>6}{fl:>4}{float(a['Requests/s']):>7.2f}{e:>7}"
          f"{float(a['Average Response Time']):>7.1f}{a['50%']:>6}{a['95%']:>6}{a['99%']:>6}"
          f"{float(a['Max Response Time']):>7.1f}")
