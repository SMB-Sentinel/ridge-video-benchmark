"""Summarize six completed trials. Run with Python 3.11 or later."""

import csv, sys, statistics
from pathlib import Path

file = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("results/trials.csv")
with file.open() as f:
    rows = list(csv.DictReader(f))
engines = ("Ridge", "Remotion")
if len(rows) != 6 or {(r["pair"], r["engine"]) for r in rows} != {
    (str(i), e) for i in range(1, 4) for e in engines
}:
    raise SystemExit("Expected three complete trial pairs")
print("Metric                  Ridge   Remotion   Remotion/Ridge")
for field in [
    "footage_s",
    "layout_s",
    "prep_s",
    "render_s",
    "end_to_end_s",
    "prep_peak_MiB",
    "render_peak_MiB",
    "overall_peak_MiB",
]:
    a, b = [
        statistics.median(float(r[field]) for r in rows if r["engine"] == engine)
        for engine in engines
    ]
    print(f"{field:<21} {a:7.2f}  {b:9.2f}   {b / a:.3f}x")
