(function () {
  "use strict";

  var D = window.DASH_DATA;
  var MONTHS = D.months;
  var ACCTS = D.accounts;
  var MV = D.movements;
  var TARGETS = D.targets;
  var REGIONS = ["华北", "华东", "华南", "西部"];
  var PLANS = ["Starter", "Pro", "Scale"];
  var QMONTHS = {
    Q1: ["2025-01", "2025-02", "2025-03"],
    Q2: ["2025-04", "2025-05", "2025-06"],
    Q3: ["2025-07", "2025-08", "2025-09"],
    Q4: ["2025-10", "2025-11", "2025-12"]
  };
  var PERIOD_LABEL = {
    Q1: "2025 Q1（1–3 月）", Q2: "2025 Q2（4–6 月）",
    Q3: "2025 Q3（7–9 月）", Q4: "2025 Q4（10–12 月）", ALL: "2025 全年（1–12 月）"
  };

  var AIDX = {};
  (function () { for (var i = 0; i < ACCTS.length; i++) AIDX[ACCTS[i].account_id] = ACCTS[i]; })();

  function $(id) { return document.getElementById(id); }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  function money(v) { return "$" + Math.round(v).toLocaleString("en-US"); }
  function moneyK(v) {
    if (Math.abs(v) >= 1000) return "$" + (v / 1000).toFixed(1) + "k";
    return "$" + Math.round(v);
  }
  function signedK(v) { return (v >= 0 ? "+" : "−") + moneyK(Math.abs(v)); }
  function pct(v, d) { return (v === null || v === undefined) ? "—" : v.toFixed(d === undefined ? 1 : d) + "%"; }

  function inScope(a, region, plan) {
    return (region === "全部" || a.region === region) && (plan === "全部" || a.plan === plan);
  }
  function mrrThrough(aid, endMonth) {
    var s = 0;
    for (var i = 0; i < MV.length; i++) {
      var m = MV[i];
      if (m.account_id === aid && m.month <= endMonth) s += m.delta_usd;
    }
    return s;
  }
  function endMonthOf(st) { return st.quarter === "ALL" ? MONTHS[11] : QMONTHS[st.quarter][2]; }

  function metrics(st) {
    var months = st.quarter === "ALL" ? MONTHS : QMONTHS[st.quarter];
    var first = months[0], last = months[months.length - 1];
    var scoped = [], i;
    for (i = 0; i < ACCTS.length; i++) if (inScope(ACCTS[i], st.region, st.plan)) scoped.push(ACCTS[i]);
    var inSet = {};
    for (i = 0; i < scoped.length; i++) inSet[scoped[i].account_id] = 1;
    var begin = 0, nw = 0, ex = 0, co = 0, ch = 0;
    for (i = 0; i < MV.length; i++) {
      var mv = MV[i];
      if (!inSet[mv.account_id]) continue;
      if (mv.month < first) { begin += mv.delta_usd; }
      else if (mv.month <= last) {
        if (mv.type === "new") nw += mv.delta_usd;
        else if (mv.type === "expansion") ex += mv.delta_usd;
        else if (mv.type === "contraction") co += mv.delta_usd;
        else if (mv.type === "churn") ch += mv.delta_usd;
      }
    }
    var ending = begin + nw + ex + co + ch;
    var active = 0;
    for (i = 0; i < scoped.length; i++) if (mrrThrough(scoped[i].account_id, last) > 0) active++;
    var nrr = begin > 0 ? (begin + ex + co + ch) / begin * 100 : null;
    var churnRate = begin > 0 ? -ch / begin * 100 : null;
    var target = TARGETS[st.quarter === "ALL" ? "ALL" : st.quarter];
    var attain = target > 0 ? ending / target * 100 : null;
    return {
      quarter: st.quarter, region: st.region, plan: st.plan, first: first, last: last,
      begin: begin, new: nw, expansion: ex, contraction: co, churn: ch,
      netNew: nw + ex + co + ch, ending: ending, active: active,
      nrr: nrr, churnRate: churnRate, target: target, attain: attain
    };
  }

  function trend(st) {
    var out = [];
    for (var j = 0; j < MONTHS.length; j++) {
      var m = MONTHS[j], s = 0;
      for (var i = 0; i < MV.length; i++) {
        var mv = MV[i];
        if (mv.month > m) continue;
        var a = AIDX[mv.account_id];
        if (!a || !inScope(a, st.region, st.plan)) continue;
        s += mv.delta_usd;
      }
      out.push({ month: m, mrr: s });
    }
    return out;
  }

  function regionBars(st) {
    var last = endMonthOf(st), out = [];
    for (var r = 0; r < REGIONS.length; r++) {
      var reg = REGIONS[r], s = 0;
      for (var i = 0; i < ACCTS.length; i++) {
        var a = ACCTS[i];
        if (a.region !== reg) continue;
        if (st.plan !== "全部" && a.plan !== st.plan) continue;
        s += mrrThrough(a.account_id, last);
      }
      out.push({ region: reg, mrr: s });
    }
    return out;
  }

  function planBars(st) {
    var last = endMonthOf(st), out = [];
    for (var p = 0; p < PLANS.length; p++) {
      var pl = PLANS[p], s = 0;
      for (var i = 0; i < ACCTS.length; i++) {
        var a = ACCTS[i];
        if (a.plan !== pl) continue;
        if (st.region !== "全部" && a.region !== st.region) continue;
        s += mrrThrough(a.account_id, last);
      }
      out.push({ plan: pl, mrr: s });
    }
    return out;
  }

  function topAccounts(st) {
    var last = endMonthOf(st), rows = [];
    for (var i = 0; i < ACCTS.length; i++) {
      var a = ACCTS[i];
      if (!inScope(a, st.region, st.plan)) continue;
      var mrr = mrrThrough(a.account_id, last);
      if (mrr > 0) rows.push({ account_id: a.account_id, name: a.name, plan: a.plan, region: a.region, seats: a.seats, mrr: mrr });
    }
    rows.sort(function (x, y) { return (y.mrr - x.mrr) || (x.account_id < y.account_id ? -1 : 1); });
    return rows.slice(0, 8);
  }

  // ---------- SVG charts ----------
  function chartTrend(data) {
    var W = 1160, H = 250, l = 58, r = 20, t = 18, b = 32;
    var iw = W - l - r, ih = H - t - b;
    var max = 0, i;
    for (i = 0; i < data.length; i++) if (data[i].mrr > max) max = data[i].mrr;
    var yMax = Math.ceil(max * 1.12 / 1000) * 1000;
    if (yMax <= 0) yMax = 1000;
    var pts = [];
    for (i = 0; i < data.length; i++) {
      var x = l + iw * i / (data.length - 1);
      var y = t + ih * (1 - data[i].mrr / yMax);
      pts.push([x, y]);
    }
    var line = pts.map(function (p) { return p[0].toFixed(1) + "," + p[1].toFixed(1); }).join(" ");
    var area = "M" + pts[0][0].toFixed(1) + "," + (t + ih) + " " +
      pts.map(function (p) { return "L" + p[0].toFixed(1) + "," + p[1].toFixed(1); }).join(" ") +
      " L" + pts[pts.length - 1][0].toFixed(1) + "," + (t + ih) + " Z";
    var s = '<svg viewBox="0 0 1160 250" role="img" aria-label="逐月期末 MRR 折线图">';
    for (var g = 0; g <= 4; g++) {
      var gy = t + ih * g / 4, gv = yMax * (1 - g / 4);
      s += '<line x1="' + l + '" y1="' + gy.toFixed(1) + '" x2="' + (W - r) + '" y2="' + gy.toFixed(1) + '" stroke="#1b2942" stroke-width="1"/>';
      s += '<text x="' + (l - 8) + '" y="' + (gy + 4).toFixed(1) + '" text-anchor="end" font-size="11" fill="#8a9cbc">' + (gv / 1000).toFixed(0) + 'k</text>';
    }
    s += '<path d="' + area + '" fill="rgba(78,168,255,0.12)" stroke="none"/>';
    s += '<polyline class="trend-line" points="' + line + '" fill="none" stroke="#4ea8ff" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>';
    for (i = 0; i < pts.length; i++) {
      s += '<circle class="trend-pt" cx="' + pts[i][0].toFixed(1) + '" cy="' + pts[i][1].toFixed(1) + '" r="3" fill="#0a1120" stroke="#4ea8ff" stroke-width="2"><title>' + data[i].month + ' · ' + money(data[i].mrr) + '</title></circle>';
      s += '<text x="' + pts[i][0].toFixed(1) + '" y="' + (H - 10) + '" text-anchor="middle" font-size="10" fill="#8a9cbc">' + (i + 1) + '月</text>';
    }
    return s + "</svg>";
  }

  function chartWaterfall(m) {
    var W = 360, H = 230, l = 12, r = 12, t = 20, b = 36;
    var iw = W - l - r, ih = H - t - b;
    var r1 = m.begin + m.new, r2 = r1 + m.expansion, r3 = r2 + m.contraction;
    var bars = [
      { label: "期初", from: 0, to: m.begin, kind: "total", val: m.begin },
      { label: "新客", from: m.begin, to: r1, kind: "pos", val: m.new },
      { label: "扩张", from: r1, to: r2, kind: "pos", val: m.expansion },
      { label: "收缩", from: r3, to: r2, kind: "neg", val: m.contraction },
      { label: "流失", from: m.ending, to: r3, kind: "neg", val: m.churn },
      { label: "期末", from: 0, to: m.ending, kind: "total", val: m.ending }
    ];
    var max = 0;
    for (var i = 0; i < bars.length; i++) max = Math.max(max, bars[i].from, bars[i].to);
    var yMax = max > 0 ? max * 1.16 : 1;
    function yOf(v) { return t + ih * (1 - v / yMax); }
    var slot = iw / bars.length, bw = 30;
    var colors = { total: "#4ea8ff", pos: "#3fd6b4", neg: "#f4717a" };
    var s = '<svg viewBox="0 0 360 230" role="img" aria-label="MRR 变动瀑布图">';
    var base = t + ih;
    s += '<line x1="' + l + '" y1="' + base + '" x2="' + (W - r) + '" y2="' + base + '" stroke="#223250" stroke-width="1"/>';
    for (i = 0; i < bars.length; i++) {
      var b = bars[i];
      var x = l + slot * i + (slot - bw) / 2;
      var yA = yOf(b.to), yB = yOf(b.from);
      var yTop = Math.min(yA, yB), hgt = Math.max(2, Math.abs(yB - yA));
      s += '<rect class="wf-bar" data-kind="' + b.kind + '" data-label="' + b.label + '" x="' + x.toFixed(1) + '" y="' + yTop.toFixed(1) + '" width="' + bw + '" height="' + hgt.toFixed(1) + '" rx="4" fill="' + colors[b.kind] + '"/>';
      var lbl = b.kind === "total" ? moneyK(b.val) : signedK(b.val);
      s += '<text x="' + (x + bw / 2).toFixed(1) + '" y="' + (yTop - 5).toFixed(1) + '" text-anchor="middle" font-size="10" fill="#e9effa">' + lbl + '</text>';
      s += '<text x="' + (x + bw / 2).toFixed(1) + '" y="' + (H - 12) + '" text-anchor="middle" font-size="11" fill="#8a9cbc">' + b.label + '</text>';
    }
    return s + "</svg>";
  }

  function chartRegion(data, st) {
    var W = 360, H = 230, l = 54, r = 62, t = 16;
    var iw = W - l - r;
    var max = 0, i;
    for (i = 0; i < data.length; i++) max = Math.max(max, data[i].mrr);
    if (max <= 0) max = 1;
    var rowH = 48;
    var s = '<svg viewBox="0 0 360 230" role="img" aria-label="区域期末 MRR 条形图">';
    for (i = 0; i < data.length; i++) {
      var cy = t + 26 + i * rowH;
      var w = Math.max(2, iw * data[i].mrr / max);
      var sel = st.region === data[i].region;
      s += '<text x="' + (l - 8) + '" y="' + (cy + 4) + '" text-anchor="end" font-size="12" fill="' + (sel ? "#f3b45a" : "#8a9cbc") + '">' + data[i].region + '</text>';
      s += '<rect x="' + l + '" y="' + (cy - 10) + '" width="' + iw + '" height="20" rx="10" fill="#16223a"/>';
      s += '<rect class="region-bar" data-region="' + data[i].region + '" x="' + l + '" y="' + (cy - 10) + '" width="' + w.toFixed(1) + '" height="20" rx="10" fill="' + (sel ? "#f3b45a" : "#4ea8ff") + '"/>';
      s += '<text x="' + (l + iw + 8) + '" y="' + (cy + 4) + '" font-size="11" fill="#e9effa">' + moneyK(data[i].mrr) + '</text>';
    }
    return s + "</svg>";
  }

  function chartPlan(data) {
    var W = 360, H = 230, l = 12, r = 12, t = 22, b = 40;
    var iw = W - l - r, ih = H - t - b;
    var max = 0, i;
    for (i = 0; i < data.length; i++) max = Math.max(max, data[i].mrr);
    var yMax = max > 0 ? max * 1.16 : 1;
    var slot = iw / data.length, bw = 56;
    var colors = ["#4ea8ff", "#3fd6b4", "#f3b45a"];
    var s = '<svg viewBox="0 0 360 230" role="img" aria-label="套餐结构柱状图">';
    var base = t + ih;
    s += '<line x1="' + l + '" y1="' + base + '" x2="' + (W - r) + '" y2="' + base + '" stroke="#223250" stroke-width="1"/>';
    for (i = 0; i < data.length; i++) {
      var x = l + slot * i + (slot - bw) / 2;
      var hgt = Math.max(2, ih * data[i].mrr / yMax);
      var y = base - hgt;
      s += '<rect class="plan-bar" data-plan="' + data[i].plan + '" x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '" width="' + bw + '" height="' + hgt.toFixed(1) + '" rx="5" fill="' + colors[i] + '"/>';
      s += '<text x="' + (x + bw / 2).toFixed(1) + '" y="' + (y - 6).toFixed(1) + '" text-anchor="middle" font-size="10" fill="#e9effa">' + moneyK(data[i].mrr) + '</text>';
      s += '<text x="' + (x + bw / 2).toFixed(1) + '" y="' + (H - 16) + '" text-anchor="middle" font-size="11" fill="#8a9cbc">' + data[i].plan + '</text>';
    }
    return s + "</svg>";
  }

  // ---------- state ----------
  var q = new URLSearchParams(location.search);
  var S = { quarter: "ALL", region: "全部", plan: "全部" };
  if (q.get("quarter") && (q.get("quarter") === "ALL" || QMONTHS[q.get("quarter")])) S.quarter = q.get("quarter");
  if (q.get("region") && (q.get("region") === "全部" || REGIONS.indexOf(q.get("region")) >= 0)) S.region = q.get("region");
  if (q.get("plan") && (q.get("plan") === "全部" || PLANS.indexOf(q.get("plan")) >= 0)) S.plan = q.get("plan");
  var LAST = null;

  function syncFilterUI() {
    var btns = document.querySelectorAll("#qBtns button");
    for (var i = 0; i < btns.length; i++) btns[i].classList.toggle("active", btns[i].getAttribute("data-quarter") === S.quarter);
    $("selRegion").value = S.region;
    $("selPlan").value = S.plan;
    $("periodLabel").textContent = PERIOD_LABEL[S.quarter];
  }

  function render() {
    var m = metrics(S);
    var tr = trend(S);
    var rb = regionBars(S);
    var pb = planBars(S);
    var top = topAccounts(S);
    LAST = { m: m, trend: tr, region: rb, plan: pb, top: top };

    $("kpi-ending").textContent = money(m.ending);
    $("kpi-arr").textContent = "年化 ARR " + money(m.ending * 12);
    $("kpi-begin").textContent = money(m.begin);
    $("kpi-net").textContent = (m.netNew >= 0 ? "+" : "−") + money(Math.abs(m.netNew));
    $("kpi-net-note").textContent = "新客 " + signedK(m.new) + " · 扩张 " + signedK(m.expansion) + " · 收缩 " + signedK(m.contraction) + " · 流失 " + signedK(m.churn);
    $("kpi-nrr").textContent = pct(m.nrr, 1);
    $("kpi-churn").textContent = "毛流失率 " + pct(m.churnRate, 1);
    $("kpi-active").textContent = String(m.active);
    $("kpi-attain").textContent = pct(m.attain, 1);
    $("kpi-target").textContent = "目标 " + money(m.target);

    $("chart-trend").innerHTML = chartTrend(tr);
    $("chart-waterfall").innerHTML = chartWaterfall(m);
    $("chart-region").innerHTML = chartRegion(rb, S);
    $("chart-plan").innerHTML = chartPlan(pb);
    $("trendHint").textContent = "区域=" + S.region + " · 套餐=" + S.plan + " · 全年 12 个月";
    $("regionHint").textContent = "套餐=" + S.plan + " · 期末=" + m.last;
    $("planHint").textContent = "区域=" + S.region + " · 期末=" + m.last;
    $("tableHint").textContent = "区域=" + S.region + " · 套餐=" + S.plan + " · 期末=" + m.last;

    var html = "";
    for (var i = 0; i < top.length; i++) {
      var r = top[i];
      var share = m.ending > 0 ? r.mrr / m.ending * 100 : 0;
      html += "<tr data-account=\"" + r.account_id + "\">" +
        "<td>" + (i + 1) + "</td>" +
        "<td>" + esc(r.name) + "</td>" +
        "<td><span class=\"plan plan-" + r.plan + "\">" + r.plan + "</span></td>" +
        "<td>" + r.region + "</td>" +
        "<td class=\"num\">" + r.seats + "</td>" +
        "<td class=\"num\">" + money(r.mrr) + "</td>" +
        "<td class=\"num\">" + share.toFixed(1) + "%</td>" +
        "</tr>";
    }
    if (!html) html = '<tr><td colspan="7">当前筛选下没有账户</td></tr>';
    $("acctRows").innerHTML = html;
    syncFilterUI();
    syncDiag();
  }

  function setState(patch) {
    if (patch.quarter !== undefined) S.quarter = patch.quarter;
    if (patch.region !== undefined) S.region = patch.region;
    if (patch.plan !== undefined) S.plan = patch.plan;
    render();
  }

  function exportCsv() {
    var m = LAST.m;
    var lines = [];
    lines.push("# 云帆订阅 2025 收入驾驶舱 / SaaS MRR cockpit export");
    lines.push("# quarter=" + S.quarter + " region=" + S.region + " plan=" + S.plan + " period=" + m.first + ".." + m.last);
    lines.push("metric,value");
    lines.push("begin_mrr," + Math.round(m.begin));
    lines.push("new_mrr," + Math.round(m.new));
    lines.push("expansion_mrr," + Math.round(m.expansion));
    lines.push("contraction_mrr," + Math.round(m.contraction));
    lines.push("churn_mrr," + Math.round(m.churn));
    lines.push("net_new_mrr," + Math.round(m.netNew));
    lines.push("ending_mrr," + Math.round(m.ending));
    lines.push("nrr_pct," + (m.nrr === null ? "" : m.nrr.toFixed(2)));
    lines.push("active_accounts," + m.active);
    lines.push("target_mrr," + Math.round(m.target));
    lines.push("attainment_pct," + (m.attain === null ? "" : m.attain.toFixed(2)));
    lines.push("");
    lines.push("account_id,name,plan,region,seats,mrr,share_pct");
    var last = endMonthOf(S);
    var rows = [];
    for (var i = 0; i < ACCTS.length; i++) {
      var a = ACCTS[i];
      if (!inScope(a, S.region, S.plan)) continue;
      var mrr = mrrThrough(a.account_id, last);
      if (mrr > 0) rows.push({ a: a, mrr: mrr });
    }
    rows.sort(function (x, y) { return (y.mrr - x.mrr) || (x.a.account_id < y.a.account_id ? -1 : 1); });
    for (i = 0; i < rows.length; i++) {
      var share = m.ending > 0 ? rows[i].mrr / m.ending * 100 : 0;
      lines.push([rows[i].a.account_id, rows[i].a.name, rows[i].a.plan, rows[i].a.region, rows[i].a.seats,
        Math.round(rows[i].mrr), share.toFixed(2)].join(","));
    }
    var csv = lines.join("\n") + "\n";
    window.__app.lastCsv = csv;
    window.__app.lastCsvRows = rows.length;
    $("exportStatus").textContent = "已导出 " + rows.length + " 条账户记录（CSV · " + S.quarter + " / " + S.region + " / " + S.plan + "）";
  }

  // ---------- wiring ----------
  var qbtns = document.querySelectorAll("#qBtns button");
  for (var qi = 0; qi < qbtns.length; qi++) {
    (function (b) {
      b.addEventListener("click", function () { setState({ quarter: b.getAttribute("data-quarter") }); });
    })(qbtns[qi]);
  }
  $("selRegion").addEventListener("change", function () { setState({ region: $("selRegion").value }); });
  $("selPlan").addEventListener("change", function () { setState({ plan: $("selPlan").value }); });
  $("btn-reset").addEventListener("click", function () { setState({ quarter: "ALL", region: "全部", plan: "全部" }); $("exportStatus").textContent = ""; });
  $("btn-csv").addEventListener("click", function () { exportCsv(); });

  function diag() {
    var m = LAST ? LAST.m : metrics(S);
    return {
      quarter: S.quarter, region: S.region, plan: S.plan,
      ending: m.ending, begin: m.begin, nrr: m.nrr, active: m.active,
      scrollWidth: document.documentElement.scrollWidth, innerWidth: window.innerWidth,
      errors: window.__consoleErrors || 0
    };
  }
  function syncDiag() {
    if (q.get("diag") === "1" && $("diagFlag")) $("diagFlag").textContent = JSON.stringify(diag());
  }

  window.__app = {
    ready: true,
    state: function () { return { quarter: S.quarter, region: S.region, plan: S.plan }; },
    setState: setState,
    metrics: function (st) { return metrics(st || S); },
    trend: function (st) { return trend(st || S); },
    regionBars: function (st) { return regionBars(st || S); },
    planBars: function (st) { return planBars(st || S); },
    topAccounts: function (st) { return topAccounts(st || S); },
    exportCsv: exportCsv,
    diag: diag,
    lastCsv: null,
    lastCsvRows: 0
  };

  render();
})();
