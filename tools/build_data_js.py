#!/usr/bin/env python
"""Pack inputs/data/*.csv + targets_2025.json into solution/data.js.

    python tools/build_data_js.py
"""
import csv
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "inputs", "data")
OUT = os.path.join(ROOT, "solution", "data.js")


def read_csv(name, ints):
    with open(os.path.join(DATA, name), encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ints:
            if k in r:
                r[k] = int(r[k])
    return rows


def main():
    payload = {
        "months": ["2025-%02d" % m for m in range(1, 13)],
        "accounts": read_csv("accounts.csv", ["seats", "price_per_seat"]),
        "movements": read_csv("mrr_movements.csv", ["delta_usd"]),
        "targets": json.load(open(os.path.join(DATA, "targets_2025.json"), encoding="utf-8"))["targets"],
    }
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("window.DASH_DATA = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n")
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
