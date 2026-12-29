#!/usr/bin/env python
"""Deterministic synthetic dataset generator for the SaaS ARR dashboard package.

    python tools/gen_data.py

Writes:
  inputs/data/accounts.csv      60 accounts (id, name, plan, region, start_month, seats, price_per_seat, status)
  inputs/data/mrr_movements.csv monthly MRR movements (month, account_id, type, delta_usd)
  inputs/data/mrr_monthly.csv   derived all-account monthly summary (reference only)
  inputs/data/targets_2025.json quarter-end MRR targets
"""
import csv
import json
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "inputs", "data")
SEED = 20261229
MONTHS = ["2025-%02d" % m for m in range(1, 13)]
PRE_MONTHS = ["2024-%02d" % m for m in range(7, 13)]
ALL_MONTHS = PRE_MONTHS + MONTHS
PLANS = [("Starter", 39), ("Pro", 89), ("Scale", 149)]
REGIONS = ["华北", "华东", "华南", "西部"]
PREFIX = ["北辰", "云杉", "星桥", "远见", "蓝湾", "千帆", "栖梧", "海岳", "木棉", "同尘",
          "知行", "青禾", "启明", "拾光", "南山", "锦程", "流深", "观澜", "澄明", "合序"]
SUFFIX = ["科技", "数据", "智能", "信息", "网络", "软件", "智造", "云服"]


def main():
    os.makedirs(DATA, exist_ok=True)
    rng = random.Random(SEED)

    names = []
    for p in PREFIX:
        for s in SUFFIX:
            names.append(p + s)
    rng.shuffle(names)
    names = names[:60]

    accounts = []
    movements = []
    for i in range(60):
        aid = "C%03d" % (i + 1)
        name = names[i]
        r = rng.random()
        plan, price = PLANS[0] if r < 0.40 else (PLANS[1] if r < 0.80 else PLANS[2])
        region = rng.choice(REGIONS)
        # start month: more accounts in the pre-2025 base
        if i < 30:
            start = rng.choice(PRE_MONTHS)
        else:
            start = rng.choice(MONTHS[:10])
        seats = {"Starter": rng.randint(3, 15), "Pro": rng.randint(5, 40), "Scale": rng.randint(15, 120)}[plan]
        mrr = seats * price
        accounts.append({
            "account_id": aid, "name": name, "plan": plan, "region": region,
            "start_month": start, "seats": seats, "price_per_seat": price, "status": "active",
        })
        movements.append({"month": start, "account_id": aid, "type": "new", "delta_usd": mrr})
        churned = False
        for m in ALL_MONTHS:
            if m <= start:
                continue
            if churned:
                break
            x = rng.random()
            if x < 0.050:
                k = rng.randint(1, 5)
                add = min(k, max(1, seats // 4)) * price
                seats += add // price
                mrr += add
                movements.append({"month": m, "account_id": aid, "type": "expansion", "delta_usd": add})
            elif x < 0.085:
                k = rng.randint(1, 3)
                cut = min(k * price, mrr - price)
                if cut > 0:
                    seats = max(1, seats - cut // price)
                    mrr -= cut
                    movements.append({"month": m, "account_id": aid, "type": "contraction", "delta_usd": -cut})
            elif x < 0.105:
                movements.append({"month": m, "account_id": aid, "type": "churn", "delta_usd": -mrr})
                mrr = 0
                churned = True
        if churned:
            accounts[-1]["status"] = "churned"

    with open(os.path.join(DATA, "accounts.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["account_id", "name", "plan", "region", "start_month", "seats", "price_per_seat", "status"])
        w.writeheader()
        w.writerows(accounts)
    with open(os.path.join(DATA, "mrr_movements.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["month", "account_id", "type", "delta_usd"])
        w.writeheader()
        w.writerows(movements)

    # derived all-account monthly summary (reference)
    rows = []
    mrr_by_acct = {}
    for m in ALL_MONTHS:
        new = exp = con = chu = 0
        for mv in movements:
            if mv["month"] == m:
                mrr_by_acct[mv["account_id"]] = mrr_by_acct.get(mv["account_id"], 0) + mv["delta_usd"]
                if mv["type"] == "new":
                    new += mv["delta_usd"]
                elif mv["type"] == "expansion":
                    exp += mv["delta_usd"]
                elif mv["type"] == "contraction":
                    con += mv["delta_usd"]
                elif mv["type"] == "churn":
                    chu += mv["delta_usd"]
        ending = sum(v for v in mrr_by_acct.values() if v > 0)
        active = sum(1 for v in mrr_by_acct.values() if v > 0)
        rows.append({"month": m, "new_mrr": new, "expansion_mrr": exp, "contraction_mrr": con,
                     "churn_mrr": chu, "ending_mrr": ending, "active_accounts": active})
    with open(os.path.join(DATA, "mrr_monthly.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["month", "new_mrr", "expansion_mrr", "contraction_mrr", "churn_mrr", "ending_mrr", "active_accounts"])
        w.writeheader()
        w.writerows(rows)

    # quarter-end targets (rounded to thousands)
    by_month = {r["month"]: r for r in rows}
    targets = {}
    for qi, qm in enumerate(["2025-03", "2025-06", "2025-09", "2025-12"]):
        base = by_month[qm]["ending_mrr"]
        targets["Q%d" % (qi + 1)] = int(round(base * 1.08 / 1000.0) * 1000)
    targets["ALL"] = targets["Q4"]
    with open(os.path.join(DATA, "targets_2025.json"), "w", encoding="utf-8") as f:
        json.dump({"metric": "quarter_end_mrr_usd", "targets": targets}, f, ensure_ascii=False, indent=1)

    print("accounts", len(accounts), "movements", len(movements), "rows", len(rows))
    print("ending 2025-12:", rows[-1]["ending_mrr"], "targets:", targets)


if __name__ == "__main__":
    main()
