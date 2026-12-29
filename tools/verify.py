#!/usr/bin/env python
"""Reproducible acceptance harness for saas-arr-dashboard.

Pure Python stdlib loads inputs/data/*.csv + targets_2025.json and independently
recomputes every KPI, trend point, region/plan bar and Top-8 ranking; Pillow +
websocket-client + Chromium (CDP) drive the real dashboard for interaction,
layout, determinism and reference-similarity checks.

    python tools/verify.py
"""
import base64
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOL = os.path.join(ROOT, "solution")
DATA = os.path.join(ROOT, "inputs", "data")
DESIGN = os.path.join(ROOT, "inputs", "design")
EVID = os.path.join(ROOT, "evidence")
PORT = 8172
MONTHS = ["2025-%02d" % m for m in range(1, 13)]
QMONTHS = {
    "Q1": ["2025-01", "2025-02", "2025-03"], "Q2": ["2025-04", "2025-05", "2025-06"],
    "Q3": ["2025-07", "2025-08", "2025-09"], "Q4": ["2025-10", "2025-11", "2025-12"],
}
REGIONS = ["华北", "华东", "华南", "西部"]
PLANS = ["Starter", "Pro", "Scale"]

results = []


def check(name, ok, detail=""):
    results.append({"name": name, "ok": bool(ok), "detail": str(detail)[:400]})
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + str(detail)[:200]) if detail and not ok else ""))
    return bool(ok)


def serve(directory, port):
    class H(SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=directory, **kw)

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    srv.handle_error = lambda *a: None
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv


class Browser:
    def __init__(self, profile):
        self.edge = os.environ.get("VERIFY_BROWSER") or self._find_browser()
        self.port = 9410 + (os.getpid() % 150)
        self.profile = profile
        self.proc = subprocess.Popen(
            [self.edge, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars",
             "--remote-allow-origins=*", f"--remote-debugging-port={self.port}",
             f"--user-data-dir={profile}", "--window-size=1440,900", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        info = None
        for _ in range(150):
            try:
                info = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/version", timeout=1).read())
                break
            except Exception:
                time.sleep(0.2)
        if not info:
            raise RuntimeError("headless browser did not start: " + self.edge)
        import websocket
        self.ws = websocket.create_connection(info["webSocketDebuggerUrl"], timeout=60)
        self.n = 0
        t = self._send("Target.createTarget", {"url": "about:blank"})
        self.session = self._send("Target.attachToTarget", {"targetId": t["targetId"], "flatten": True})["sessionId"]
        self._send("Page.enable", session=self.session)
        self._send("Runtime.enable", session=self.session)
        self._send("Page.addScriptToEvaluateOnNewDocument",
                   {"source": "window.__consoleErrors=0;window.addEventListener('error',function(){window.__consoleErrors++;});"},
                   session=self.session)

    @staticmethod
    def _find_browser():
        cands = [
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        ]
        for c in cands:
            if os.path.exists(c):
                return c
        for n in ("msedge", "chrome", "chromium", "chromium-browser", "google-chrome"):
            p = shutil.which(n)
            if p:
                return p
        raise RuntimeError("no Chromium-based browser found; set VERIFY_BROWSER")

    def _send(self, method, params=None, session=None):
        self.n += 1
        msg = {"id": self.n, "method": method, "params": params or {}}
        if session:
            msg["sessionId"] = session
        self.ws.send(json.dumps(msg))
        deadline = time.time() + 60
        while time.time() < deadline:
            resp = json.loads(self.ws.recv())
            if resp.get("id") == self.n:
                if "error" in resp:
                    raise RuntimeError(f"{method}: {resp['error']}")
                return resp.get("result", {})
        raise RuntimeError("CDP timeout: " + method)

    def viewport(self, w, h):
        self._send("Emulation.setDeviceMetricsOverride",
                   {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": False}, session=self.session)
        time.sleep(0.12)

    def go(self, url, settle=0.35):
        self._send("Page.navigate", {"url": url}, session=self.session)
        time.sleep(settle)
        self.wait_for("document.readyState === 'complete' && !!window.__app", 8.0)

    def wait_for(self, expr, timeout=6.0):
        end = time.time() + timeout
        while time.time() < end:
            try:
                if self.ev("(function(){try{return !!(" + expr + ");}catch(e){return false;}})()"):
                    return True
            except Exception:
                pass
            time.sleep(0.1)
        raise RuntimeError("wait_for timeout: " + expr)

    def ev(self, expr):
        r = self._send("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True}, session=self.session)
        if "exceptionDetails" in r:
            raise RuntimeError("JS exception: " + json.dumps(r["exceptionDetails"], ensure_ascii=False)[:400])
        return r.get("result", {}).get("value")

    def shot(self, path):
        data = self._send("Page.captureScreenshot", {"format": "png"}, session=self.session)["data"]
        with open(path, "wb") as f:
            f.write(base64.b64decode(data))
        return hashlib.sha256(base64.b64decode(data)).hexdigest()

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass
        try:
            self.proc.terminate()
            self.proc.wait(timeout=5)
        except Exception:
            try:
                self.proc.kill()
            except Exception:
                pass


# ---------- independent recomputation from inputs/data ----------
def load_data():
    with open(os.path.join(DATA, "accounts.csv"), encoding="utf-8", newline="") as f:
        accounts = list(csv.DictReader(f))
    for a in accounts:
        a["seats"] = int(a["seats"])
        a["price_per_seat"] = int(a["price_per_seat"])
    with open(os.path.join(DATA, "mrr_movements.csv"), encoding="utf-8", newline="") as f:
        movements = list(csv.DictReader(f))
    for m in movements:
        m["delta_usd"] = int(m["delta_usd"])
    targets = json.load(open(os.path.join(DATA, "targets_2025.json"), encoding="utf-8"))["targets"]
    return accounts, movements, targets


ACCOUNTS, MOVEMENTS, TARGETS = load_data()
AIDX = {a["account_id"]: a for a in ACCOUNTS}


def in_scope(a, region, plan):
    return (region == "全部" or a["region"] == region) and (plan == "全部" or a["plan"] == plan)


def mrr_through(aid, end_month):
    return sum(m["delta_usd"] for m in MOVEMENTS if m["account_id"] == aid and m["month"] <= end_month)


def end_month_of(st):
    return MONTHS[-1] if st["quarter"] == "ALL" else QMONTHS[st["quarter"]][2]


def metrics(st):
    months = MONTHS if st["quarter"] == "ALL" else QMONTHS[st["quarter"]]
    first, last = months[0], months[-1]
    scoped = [a for a in ACCOUNTS if in_scope(a, st["region"], st["plan"])]
    ids = {a["account_id"] for a in scoped}
    begin = nw = ex = co = ch = 0
    for mv in MOVEMENTS:
        if mv["account_id"] not in ids:
            continue
        if mv["month"] < first:
            begin += mv["delta_usd"]
        elif mv["month"] <= last:
            if mv["type"] == "new":
                nw += mv["delta_usd"]
            elif mv["type"] == "expansion":
                ex += mv["delta_usd"]
            elif mv["type"] == "contraction":
                co += mv["delta_usd"]
            elif mv["type"] == "churn":
                ch += mv["delta_usd"]
    ending = begin + nw + ex + co + ch
    active = sum(1 for a in scoped if mrr_through(a["account_id"], last) > 0)
    nrr = (begin + ex + co + ch) / begin * 100 if begin > 0 else None
    churn_rate = -ch / begin * 100 if begin > 0 else None
    target = TARGETS["ALL" if st["quarter"] == "ALL" else st["quarter"]]
    attain = ending / target * 100 if target > 0 else None
    return {
        "quarter": st["quarter"], "region": st["region"], "plan": st["plan"], "first": first, "last": last,
        "begin": begin, "new": nw, "expansion": ex, "contraction": co, "churn": ch,
        "netNew": nw + ex + co + ch, "ending": ending, "active": active,
        "nrr": nrr, "churnRate": churn_rate, "target": target, "attain": attain,
    }


def trend(st):
    out = []
    for m in MONTHS:
        s = 0
        for mv in MOVEMENTS:
            if mv["month"] > m:
                continue
            a = AIDX.get(mv["account_id"])
            if a and in_scope(a, st["region"], st["plan"]):
                s += mv["delta_usd"]
        out.append({"month": m, "mrr": s})
    return out


def region_bars(st):
    last = end_month_of(st)
    out = []
    for reg in REGIONS:
        s = 0
        for a in ACCOUNTS:
            if a["region"] != reg:
                continue
            if st["plan"] != "全部" and a["plan"] != st["plan"]:
                continue
            s += mrr_through(a["account_id"], last)
        out.append({"region": reg, "mrr": s})
    return out


def plan_bars(st):
    last = end_month_of(st)
    out = []
    for pl in PLANS:
        s = 0
        for a in ACCOUNTS:
            if a["plan"] != pl:
                continue
            if st["region"] != "全部" and a["region"] != st["region"]:
                continue
            s += mrr_through(a["account_id"], last)
        out.append({"plan": pl, "mrr": s})
    return out


def top_accounts(st):
    last = end_month_of(st)
    rows = []
    for a in ACCOUNTS:
        if not in_scope(a, st["region"], st["plan"]):
            continue
        mrr = mrr_through(a["account_id"], last)
        if mrr > 0:
            rows.append({"account_id": a["account_id"], "name": a["name"], "plan": a["plan"],
                         "region": a["region"], "seats": a["seats"], "mrr": mrr})
    rows.sort(key=lambda r: (-r["mrr"], r["account_id"]))
    return rows[:8]


def money(v):
    return "$" + "{:,}".format(int(round(v)))


def similarity(a, b):
    from PIL import Image
    ia = Image.open(a).convert("RGB")
    ib = Image.open(b).convert("RGB")
    if ia.size != ib.size:
        return 0.0, "size %s vs %s" % (ia.size, ib.size)
    pa, pb = ia.load(), ib.load()
    w, h = ia.size
    total = 0
    big = 0
    n = 0
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            d = max(abs(pa[x, y][i] - pb[x, y][i]) for i in range(3))
            total += d
            if d > 12:
                big += 1
            n += 1
    return 1 - total / (255.0 * n), "px_diff>12=%.3f%%" % (100.0 * big / n)


REQUIRED = [
    "README.md", "LICENSE", "PROVENANCE.md", "rubric.md",
    "task/brief.md", "inputs/design/spec.md", "inputs/design/reference.png",
    "inputs/data/accounts.csv", "inputs/data/mrr_movements.csv", "inputs/data/mrr_monthly.csv",
    "inputs/data/targets_2025.json", "inputs/data/data_dictionary.md",
    "solution/README.md", "solution/index.html", "solution/styles.css", "solution/data.js", "solution/app.js",
    "tools/gen_data.py", "tools/build_data_js.py", "tools/capture_reference.py", "tools/verify.py",
]

METRIC_KEYS = ["begin", "new", "expansion", "contraction", "churn", "netNew", "ending", "active", "target"]
RATIO_KEYS = ["nrr", "churnRate", "attain"]


def close_enough(a, b, tol=1e-6):
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) <= tol


def main():
    print("== saas-arr-dashboard acceptance harness ==")
    for rel in REQUIRED:
        check("file exists: " + rel, os.path.isfile(os.path.join(ROOT, rel)))

    external = []
    for fn in ("index.html", "styles.css", "app.js"):
        txt = open(os.path.join(SOL, fn), encoding="utf-8").read()
        for m in re.finditer(r"https?://[^\s\"'<>)]+", txt):
            external.append(fn + ": " + m.group(0)[:60])
    check("solution has no http(s) references", not external, external[:3])
    check("no package.json / node_modules", not os.path.exists(os.path.join(ROOT, "package.json"))
          and not os.path.exists(os.path.join(ROOT, "node_modules")))
    rubric = open(os.path.join(ROOT, "rubric.md"), encoding="utf-8").read()
    check("rubric defines V1-V5 / F1-F6 / Q1-Q6 / negative checks",
          all(t in rubric for t in ["V1", "V5", "F1", "F6", "Q1", "Q6", "反向检查"]))
    brief = open(os.path.join(ROOT, "task/brief.md"), encoding="utf-8").read()
    check("brief covers R1-R10", all(("R%d" % i) in brief for i in range(1, 11)))
    check("README is bilingual", "English" in open(os.path.join(ROOT, "README.md"), encoding="utf-8").read())

    check("dataset sanity: 60 accounts, 12 months, targets Q1-Q4+ALL",
          len(ACCOUNTS) == 60 and len(MONTHS) == 12 and all(k in TARGETS for k in ("Q1", "Q2", "Q3", "Q4", "ALL")))

    states = [
        {"quarter": "ALL", "region": "全部", "plan": "全部"},
        {"quarter": "Q1", "region": "全部", "plan": "全部"},
        {"quarter": "Q2", "region": "华东", "plan": "全部"},
        {"quarter": "Q3", "region": "全部", "plan": "Pro"},
        {"quarter": "Q4", "region": "华南", "plan": "Scale"},
        {"quarter": "ALL", "region": "西部", "plan": "Starter"},
    ]

    os.makedirs(EVID, exist_ok=True)
    srv = serve(ROOT, PORT)
    tmp = tempfile.mkdtemp(prefix="dash_verify_")
    base = f"http://127.0.0.1:{PORT}/solution/index.html"
    b = Browser(tmp)
    ref_sim = 0.0
    det_sha = ""
    try:
        b.viewport(1440, 900)
        b.go(base)
        check("page loads with zero console errors", b.ev("window.__consoleErrors") == 0, b.ev("window.__consoleErrors"))
        check("title mentions 云帆订阅", "云帆订阅" in (b.ev("document.title") or ""))
        check("default state is ALL/全部/全部", b.ev("window.__app.state()") == states[0])

        # ---------- independent metric parity for 6 filter states ----------
        for st in states:
            jsm = b.ev("window.__app.metrics(%s)" % json.dumps(st, ensure_ascii=False))
            pym = metrics(st)
            ok = all(close_enough(float(jsm.get(k)), float(pym[k])) for k in METRIC_KEYS) \
                and all(close_enough(jsm.get(k), pym[k]) for k in RATIO_KEYS)
            check("metrics parity %s/%s/%s (ending=%s)" % (st["quarter"], st["region"], st["plan"], pym["ending"]), ok,
                  {k: (jsm.get(k), pym[k]) for k in METRIC_KEYS + RATIO_KEYS if not close_enough(jsm.get(k), pym[k])})

        for st in states[:2]:
            jst = b.ev("window.__app.trend(%s)" % json.dumps(st, ensure_ascii=False))
            pyt = trend(st)
            ok = len(jst) == 12 and all(abs(jst[i]["mrr"] - pyt[i]["mrr"]) < 1e-6 for i in range(12))
            check("trend parity %s (12 points)" % st["quarter"], ok, str(jst)[:100])
        for st in states[:2]:
            jsr = b.ev("window.__app.regionBars(%s)" % json.dumps(st, ensure_ascii=False))
            pyr = region_bars(st)
            ok = all(jsr[i]["region"] == pyr[i]["region"] and abs(jsr[i]["mrr"] - pyr[i]["mrr"]) < 1e-6 for i in range(4))
            check("regionBars parity %s" % st["quarter"], ok, str(jsr)[:100])
        for st in states[:2]:
            jsp = b.ev("window.__app.planBars(%s)" % json.dumps(st, ensure_ascii=False))
            pyp = plan_bars(st)
            ok = all(jsp[i]["plan"] == pyp[i]["plan"] and abs(jsp[i]["mrr"] - pyp[i]["mrr"]) < 1e-6 for i in range(3))
            check("planBars parity %s" % st["quarter"], ok, str(jsp)[:100])
        for st in (states[0], states[4]):
            jst = b.ev("window.__app.topAccounts(%s)" % json.dumps(st, ensure_ascii=False))
            pyt = top_accounts(st)
            ok = [x["account_id"] for x in jst] == [x["account_id"] for x in pyt] \
                and all(jst[i]["mrr"] == pyt[i]["mrr"] for i in range(len(pyt)))
            check("topAccounts parity %s/%s/%s" % (st["quarter"], st["region"], st["plan"]), ok,
                  ([x["account_id"] for x in jst], [x["account_id"] for x in pyt]))

        # ---------- default DOM rendering ----------
        m0 = metrics(states[0])
        check("KPI ending text = %s" % money(m0["ending"]), b.ev("document.getElementById('kpi-ending').textContent") == money(m0["ending"]),
              b.ev("document.getElementById('kpi-ending').textContent"))
        check("KPI begin text = %s" % money(m0["begin"]), b.ev("document.getElementById('kpi-begin').textContent") == money(m0["begin"]),
              b.ev("document.getElementById('kpi-begin').textContent"))
        check("KPI active text = %d" % m0["active"], b.ev("document.getElementById('kpi-active').textContent") == str(m0["active"]),
              b.ev("document.getElementById('kpi-active').textContent"))
        check("KPI NRR text = %.1f%%" % m0["nrr"], b.ev("document.getElementById('kpi-nrr').textContent") == ("%.1f%%" % m0["nrr"]),
              b.ev("document.getElementById('kpi-nrr').textContent"))
        check("KPI attainment text = %.1f%%" % m0["attain"], b.ev("document.getElementById('kpi-attain').textContent") == ("%.1f%%" % m0["attain"]),
              b.ev("document.getElementById('kpi-attain').textContent"))
        check("period label = 2025 全年（1–12 月）", b.ev("document.getElementById('periodLabel').textContent") == "2025 全年（1–12 月）")
        check("trend chart has 12 points + polyline",
              b.ev("document.querySelectorAll('#chart-trend circle.trend-pt').length") == 12
              and b.ev("!!document.querySelector('#chart-trend polyline.trend-line')"))
        check("waterfall chart has 6 bars", b.ev("document.querySelectorAll('#chart-waterfall rect.wf-bar').length") == 6)
        check("region chart has 4 bars", b.ev("document.querySelectorAll('#chart-region rect.region-bar').length") == 4)
        check("plan chart has 3 bars", b.ev("document.querySelectorAll('#chart-plan rect.plan-bar').length") == 3)
        top0 = top_accounts(states[0])
        check("Top 8 table renders 8 rows", b.ev("document.querySelectorAll('#acctRows tr').length") == 8,
              b.ev("document.querySelectorAll('#acctRows tr').length"))
        check("first table row matches #1 account (%s)" % top0[0]["name"],
              top0[0]["name"] in (b.ev("document.getElementById('acctRows').rows[0].textContent") or ""),
              b.ev("document.getElementById('acctRows').rows[0].textContent"))

        # ---------- interactions ----------
        b.ev("document.querySelector('#qBtns button[data-quarter=\"Q2\"]').click()")
        time.sleep(0.1)
        m_q2 = metrics({"quarter": "Q2", "region": "全部", "plan": "全部"})
        check("Q2 button updates state", b.ev("window.__app.state().quarter") == "Q2")
        check("Q2 KPI ending = %s" % money(m_q2["ending"]),
              b.ev("document.getElementById('kpi-ending').textContent") == money(m_q2["ending"]),
              b.ev("document.getElementById('kpi-ending').textContent"))
        check("Q2 period label", b.ev("document.getElementById('periodLabel').textContent") == "2025 Q2（4–6 月）")
        check("Q2 button is active", b.ev("document.querySelector('#qBtns button[data-quarter=\"Q2\"]').classList.contains('active')") is True)

        b.ev("(function(){var el=document.getElementById('selRegion');el.value='华东';el.dispatchEvent(new Event('change',{bubbles:true}));return 1;})()")
        b.ev("(function(){var el=document.getElementById('selPlan');el.value='Pro';el.dispatchEvent(new Event('change',{bubbles:true}));return 1;})()")
        time.sleep(0.1)
        st3 = {"quarter": "Q2", "region": "华东", "plan": "Pro"}
        m_st3 = metrics(st3)
        check("select filters update state to Q2/华东/Pro", b.ev("window.__app.state()") == st3)
        check("filtered KPI ending = %s" % money(m_st3["ending"]),
              b.ev("document.getElementById('kpi-ending').textContent") == money(m_st3["ending"]),
              b.ev("document.getElementById('kpi-ending').textContent"))
        check("filtered table hint mentions 华东/Pro", "华东" in (b.ev("document.getElementById('tableHint').textContent") or "")
              and "Pro" in (b.ev("document.getElementById('tableHint').textContent") or ""))
        py_top3 = top_accounts(st3)
        check("filtered table row count = %d" % min(8, len(py_top3)), b.ev("document.querySelectorAll('#acctRows tr').length") == min(8, len(py_top3)),
              b.ev("document.querySelectorAll('#acctRows tr').length"))

        b.ev("document.getElementById('btn-reset').click()")
        time.sleep(0.1)
        check("reset restores ALL/全部/全部 and KPI ending",
              b.ev("window.__app.state()") == states[0]
              and b.ev("document.getElementById('kpi-ending').textContent") == money(m0["ending"]))

        b.ev("document.getElementById('btn-csv').click()")
        time.sleep(0.15)
        csv_text = b.ev("window.__app.lastCsv") or ""
        nrows = b.ev("window.__app.lastCsvRows")
        body = csv_text.split("account_id,name,plan,region,seats,mrr,share_pct")[-1].strip().splitlines()
        check("CSV export header + %d account rows" % m0["active"], "account_id,name,plan,region,seats,mrr,share_pct" in csv_text and nrows == m0["active"] and len(body) == m0["active"], (nrows, len(body)))
        check("CSV export status message shown", "已导出" in (b.ev("document.getElementById('exportStatus').textContent") or ""))
        check("CSV top row = #1 account", body and body[0].startswith(top0[0]["account_id"] + ","), body[0] if body else "")
        check("no console errors after interactions", b.ev("window.__consoleErrors") == 0, b.ev("window.__consoleErrors"))

        # ---------- URL params / diag ----------
        b.go(base + "?quarter=Q3&region=华南&plan=Scale")
        st_u = {"quarter": "Q3", "region": "华南", "plan": "Scale"}
        m_u = metrics(st_u)
        check("URL params initialise filters Q3/华南/Scale", b.ev("window.__app.state()") == st_u)
        check("URL param KPI ending = %s" % money(m_u["ending"]),
              b.ev("document.getElementById('kpi-ending').textContent") == money(m_u["ending"]),
              b.ev("document.getElementById('kpi-ending').textContent"))
        b.go(base + "?quarter=Q2&region=华东&plan=Pro&diag=1")
        dg = b.ev("document.getElementById('diagFlag').textContent")
        try:
            dd = json.loads(dg)
            okd = dd["quarter"] == "Q2" and dd["region"] == "华东" and dd["plan"] == "Pro" and dd["scrollWidth"] <= dd["innerWidth"]
        except Exception:
            okd = False
        check("?diag=1 emits parseable diagnostics", okd, dg[:120])

        hosts = b.ev("performance.getEntriesByType('resource').map(function(r){return r.name})")
        check("all loaded resources come from 127.0.0.1", all(h.startswith(f"http://127.0.0.1:{PORT}/") for h in hosts), hosts)

        # ---------- determinism / reference / viewports ----------
        b.go(base)
        b.viewport(1440, 900)
        time.sleep(0.3)
        det_sha = b.shot(os.path.join(EVID, "shot_1440.png"))
        b.go(base)
        time.sleep(0.3)
        sha2 = b.shot(os.path.join(EVID, "_det2.png"))
        check("deterministic screenshot: two loads share SHA-256", det_sha == sha2, (det_sha[:16], sha2[:16]))
        os.remove(os.path.join(EVID, "_det2.png"))
        ref = os.path.join(DESIGN, "reference.png")
        if os.path.isfile(ref):
            ref_sim, det = similarity(ref, os.path.join(EVID, "shot_1440.png"))
            check("reference.png similarity >= 0.99", ref_sim >= 0.99, "%.4f %s" % (ref_sim, det))
        else:
            check("reference.png exists", False)

        for w, h, name in ((768, 1024, "shot_768.png"), (390, 844, "shot_390.png")):
            b.viewport(w, h)
            b.go(base)
            time.sleep(0.25)
            sw = b.ev("document.documentElement.scrollWidth")
            iw = b.ev("window.innerWidth")
            check("%d px viewport has no horizontal overflow" % w, sw <= iw, (sw, iw))
            b.shot(os.path.join(EVID, name))
        for name in ("shot_390.png", "shot_768.png", "shot_1440.png"):
            check("evidence exists: " + name, os.path.isfile(os.path.join(EVID, name)))

        # ---- round-2 additions: accessibility, reduced motion, docs, edge ----
        css_txt = open(os.path.join(ROOT, "solution", "styles.css"), encoding="utf-8").read()
        rd_txt = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
        check("a11y: CSS defines :focus-visible styles", ":focus-visible" in css_txt)
        check("a11y: CSS honours prefers-reduced-motion", "prefers-reduced-motion" in css_txt)
        check("a11y: page exposes keyboard-focusable controls", b.ev("document.querySelectorAll('button, a[href], input, select, textarea, [tabindex]').length") > 0)
        check("docs: README embeds a screenshot", "![" in rd_txt and "evidence/" in rd_txt)
        check("docs: README has a known-limits section", "已知边界" in rd_txt)

        b.go(base)
        b.ev("window.__app.setState({quarter:'Q1',region:'西部',plan:'Scale'})")
        time.sleep(0.1)
        zt = b.ev("document.getElementById('kpi-ending').textContent + '|' + document.getElementById('kpi-nrr').textContent + '|' + document.getElementById('kpi-attain').textContent")
        check("edge: extreme filter renders no NaN/undefined", ("NaN" not in zt) and ("undefined" not in zt) and ("null" not in zt), zt)


        # ---- round-3 additions: markup hygiene, tab order, numeric stability ----
        html_txt = open(os.path.join(ROOT, "solution", "index.html"), encoding="utf-8").read()
        check("markup: <html lang> and viewport meta present", ("lang=\"zh-CN\"" in html_txt) and ("name=\"viewport\"" in html_txt))
        check("markup: no inline onclick handlers", "onclick=" not in html_txt)
        check("a11y: every control stays in the tab order", b.ev("Array.prototype.every.call(document.querySelectorAll('button, a[href], input, select'), function (el) { return el.tabIndex >= 0; })"))

        check("stability: all 100 filter combos return finite numbers", b.ev("(function(){var qs=['Q1','Q2','Q3','Q4','ALL'],rs=['全部','华北','华东','华南','西部'],ps=['全部','Starter','Pro','Scale'];var n=0;for(var a=0;a<qs.length;a++)for(var b2=0;b2<rs.length;b2++)for(var c=0;c<ps.length;c++){var m=window.__app.metrics({quarter:qs[a],region:rs[b2],plan:ps[c]});if(!isFinite(m.ending)||!isFinite(m.begin)||!isFinite(m.active))return false;n++;}return n;})()") == 100)

    finally:
        b.close()
        srv.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)

    passed = sum(1 for r in results if r["ok"])
    total = len(results)
    out = {
        "task": "saas-arr-dashboard",
        "checks_total": total,
        "passed": passed,
        "all_passed": passed == total,
        "checks": results,
        "reference_similarity": round(ref_sim, 4),
        "determinism_sha256": det_sha,
        "headline": {k: metrics(states[0])[k] for k in ("begin", "ending", "nrr", "active", "attain")},
    }
    with open(os.path.join(ROOT, "verification-evidence.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(("ALL CHECKS PASSED (%d/%d)" % (passed, total)) if passed == total else ("CHECKS FAILED (%d/%d)" % (passed, total)))
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
