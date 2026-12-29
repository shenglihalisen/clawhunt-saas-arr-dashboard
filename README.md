# 云帆订阅 2025 收入驾驶舱

![首屏截图](evidence/shot_1440.png)

![768px](evidence/shot_768.png) · ![390px](evidence/shot_390.png)


一个纯前端的 SaaS 收入看板：60 个账户、18 个月的 MRR 流水，按季度 / 区域 / 套餐随意切，看期末 MRR、期初、净新增、NRR、活跃账户和目标完成率，外加逐月趋势、瀑布、区域、套餐四张图。

## 怎么跑

双击 `solution/index.html`，或者 `cd solution && python -m http.server 8000`。

- `?quarter=Q2&region=华东&plan=Pro`：设定初始筛选
- `?diag=1`：页脚输出诊断 JSON

数据在 `inputs/data/`：`accounts.csv`（60 行）、`mrr_movements.csv`（120 行带符号流水）、`targets_2025.json`、`mrr_monthly.csv`（全量汇总，对账用）。口径写在 `data_dictionary.md`。

## 里面有什么

- `task/brief.md` —— 需求书（三轮：指标与筛选 → 图表与榜单 → 交互与交付）
- `inputs/data/` —— 合成数据与口径；`inputs/design/spec.md` 界面规格；`reference.png` 参考截图
- `solution/` —— `index.html` / `styles.css` / `data.js`（由 CSV 打包）/ `app.js`
- `rubric.md`、`tools/verify.py`（独立复算 + 无头浏览器）

## 指标口径（一句话版）

- 期初 MRR = 作用域内账户在区间首月之前的流水累计；期末 = 期初 + 新客 + 扩张 + 收缩 + 流失（后两项为负）。
- NRR = (期初 + 扩张 + 收缩 + 流失) / 期初 × 100%。
- 目标完成率 = 期末 MRR / `targets[quarter]`（ALL 用年末目标）。

## 实测

| 项 | 结果 |
|---|---|
| `python tools/verify.py` | 90/90 |
| 6 个筛选状态 KPI 与 Python 独立复算 | 差 ≤ 1e-6 |
| 趋势 / 区域 / 套餐 / Top 8 与复算 | 逐项一致 |
| 默认状态（ALL） | 期初 $86,451 → 期末 $120,300；NRR 47.4%；活跃 45；完成率 92.5% |
| 参考截图相似度 | 1.0000（两次加载 SHA 一致 `2e43d606…`） |
| 视口 | 390 / 768 / 1440 无横向滚动 |

## 说明

- 所有指标都从 CSV 算出来，没有硬编码；`solution/data.js` 由 `tools/build_data_js.py` 从 `inputs/data/` 生成，保证 `file://` 也能跑。
- 数据是 `tools/gen_data.py` 用固定随机种子（20261229）合成的，公司名、账户名都是虚构。重跑会得到同一份数据。

> 逐条验收自查：[ACCEPTANCE.md](ACCEPTANCE.md)

## 已知边界

- 数据为固定种子合成的示例数据（seed 20261229），不代表真实业务。
- 只验证了 Chromium 内核；未覆盖移动端触控手势。
- CSV 导出走内存 Blob，未测试超大账户量（>1 万）性能。

## 授权

MIT。合成数据，无真实企业数据。详见 `PROVENANCE.md`。

---

**English.** A zero-dependency cockpit for a fictional SaaS subscription business: 60 accounts, 18 months of signed MRR movements, filters by quarter / region / plan, six KPI cards (ending MRR, beginning MRR, net new, NRR with gross churn, active accounts, target attainment), four hand-written inline SVG charts (monthly trend, MRR waterfall, region bars, plan bars), a Top-8 table and CSV export. `tools/verify.py` recomputes every number independently from the CSV files and checks the live page in headless Chromium (90/90). All data is synthetic (seed 20261229). MIT.
