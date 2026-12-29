# 参考成品实现对照 / Reference Implementation Map

| 原始需求 | 实现位置 |
|---|---|
| R1 数据装载（accounts / movements / targets） | `data.js` `window.DASH_DATA`；`app.js` `MONTHS`、`ACCTS`、`MV`、`TARGETS` |
| R2 三维筛选与 URL 初始化 | `app.js` `S`、`setState()`、`URLSearchParams`、`#qBtns` / `#selRegion` / `#selPlan` |
| R3 六张 KPI 卡与口径 | `metrics()`、`render()` → `#kpi-ending` `#kpi-begin` `#kpi-net` `#kpi-nrr` `#kpi-active` `#kpi-attain` |
| R4 逐月趋势折线（12 点） | `trend()`、`chartTrend()` → `#chart-trend` |
| R5 MRR 变动瀑布（6 柱） | `metrics()`、`chartWaterfall()` → `#chart-waterfall` |
| R6 区域横条 / 套餐竖柱 | `regionBars()` / `planBars()`、`chartRegion()` / `chartPlan()` |
| R7 Top 8 账户表 | `topAccounts()`、`#acctRows` 渲染 |
| R8 重置与 CSV 导出 | `#btn-reset`、`exportCsv()`、`#exportStatus`、`window.__app.lastCsv` |
| R9 诊断与自检接口 | `diag()`、`#diagFlag`、`window.__app` |
| R10 交付结构 / 授权 | 仓库根 `README.md`、`rubric.md`、`PROVENANCE.md`、`LICENSE`、`tools/`、`evidence/` |

## 运行

直接双击打开 `index.html`，或在 `solution/` 目录执行 `python -m http.server 8000` 后访问 `http://127.0.0.1:8000/`。
URL：`?quarter=Q2&region=华东&plan=Pro` 初始化筛选；`?diag=1` 页脚输出诊断 JSON。
