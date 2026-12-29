# 设计规范 · 2025 云帆订阅收入驾驶舱（SaaS 销售分析看板）

## 1. 数据集与口径

数据位于 `inputs/data/`（字段与口径见 `data_dictionary.md`）：

- `accounts.csv` 60 个账户（plan / region / start_month / seats / price_per_seat）
- `mrr_movements.csv` 120 条 MRR 变动流水（2024-07 … 2025-12；new / expansion / contraction / churn）
- `targets_2025.json` 季度末 MRR 目标：Q1 $104,000、Q2 $109,000、Q3 $116,000、Q4 $130,000、ALL = Q4
- `mrr_monthly.csv` 全量逐月汇总（仅供对账，不必在页面展示）

核心恒等式（任何筛选状态都必须成立）：**期末 MRR = 期初 MRR + 新客 + 扩张 + 收缩 + 流失**。

## 2. 筛选状态与 URL

- 状态三元组：`quarter ∈ {Q1,Q2,Q3,Q4,ALL}`（默认 `ALL`）、`region ∈ {全部,华北,华东,华南,西部}`（默认 `全部`）、`plan ∈ {全部,Starter,Pro,Scale}`（默认 `全部`）。
- URL 参数初始化：`?quarter=Q2&region=华东&plan=Pro`；非法值忽略并回落默认；`?diag=1` 在页脚输出诊断 JSON。
- 季度 → 月份：Q1 = 01–03，Q2 = 04–06，Q3 = 07–09，Q4 = 10–12，ALL = 01–12。

## 3. 指标卡（6 张）

| 卡片 | 元素 id | 主值格式 | 副文案 |
|---|---|---|---|
| 期末 MRR | `#kpi-ending` | `$120,300`（千分位，四舍五入） | `#kpi-arr`：`年化 ARR $1,443,600` |
| 期初 MRR | `#kpi-begin` | 同上 | 固定「期初留存基数」 |
| 净新增 MRR | `#kpi-net` | 带符号：正 `+$6,300` / 负 `−$1,200` | 新客 / 扩张 / 收缩 / 流失 四项紧凑值（`$x.xk` 或 `$n`） |
| 净收入留存 NRR | `#kpi-nrr` | `101.2%`（1 位小数）；期初为 0 显示 `—` | `#kpi-churn`：`毛流失率 3.2%`（−流失 / 期初 × 100） |
| 期末活跃账户 | `#kpi-active` | 整数 | 「MRR > 0 的账户数」 |
| 期末 MRR 目标完成率 | `#kpi-attain` | `92.5%`（1 位小数） | `#kpi-target`：`目标 $130,000` |

## 4. 图表（内联 SVG，由 JS 字符串生成）

| 图 | 容器 | 规格 |
|---|---|---|
| 逐月期末 MRR | `#chart-trend` | `viewBox 0 0 640 230`；12 个 `circle.trend-pt` + `polyline.trend-line` + 面积填充 `rgba(78,168,255,0.12)`；4 条水平网格线（0 / 25% / 50% / 75% / 100% 取整到 1k）；x 轴 `1月…12月`；**仅受区域 / 套餐筛选影响，展示全年 12 个月** |
| MRR 变动瀑布 | `#chart-waterfall` | `viewBox 0 0 360 230`；6 根 `rect.wf-bar`（`data-label` = 期初 / 新客 / 扩张 / 收缩 / 流失 / 期末；`data-kind` = total / pos / neg）；颜色 total `#4ea8ff`、pos `#3fd6b4`、neg `#f4717a`；柱顶标值（`$x.xk` / `+$x` / `−$x`） |
| 区域期末 MRR | `#chart-region` | 4 根 `rect.region-bar[data-region]` 横条；所选区域用 `#f3b45a`，其余 `#4ea8ff`；数值标右侧；**仅受套餐筛选影响** |
| 套餐结构 | `#chart-plan` | 3 根 `rect.plan-bar[data-plan]` 竖柱；Starter `#4ea8ff` / Pro `#3fd6b4` / Scale `#f3b45a`；**仅受区域筛选影响** |

## 5. 表格与导出

- `#acctRows` 渲染 Top 8：列 `# / 账户 / 套餐 / 区域 / 席位 / 期末 MRR / 占比`，占比 1 位小数，账户名 HTML 转义；不足 8 行按实际渲染。
- `#btn-csv` 生成当前筛选视图的 CSV 并写入 `window.__app.lastCsv`、`window.__app.lastCsvRows`，`#exportStatus` 显示「已导出 N 条账户记录（CSV · quarter / region / plan）」。CSV 结构：注释行 → `metric,value` 11 行 → 空行 → `account_id,name,plan,region,seats,mrr,share_pct` → 作用域内全部活跃账户按 MRR 降序。

## 6. 颜色与布局

| Token | 值 | 用途 |
|---|---|---|
| bg | `#0a1120` | 页面背景 |
| panel | `#111a2c` | 卡片 / 面板 |
| panel2 | `#16223a` | 控件 / 轨道 |
| line | `#223250` | 边框 |
| text | `#e9effa` | 主文字 |
| muted | `#8a9cbc` | 次要文字 |
| accent | `#4ea8ff` | 主强调、折线、主柱 |
| teal | `#3fd6b4` | 正向变动 |
| amber | `#f3b45a` | 选中区域、Scale |
| red | `#f4717a` | 负向变动 |

- 桌面（≥1100）：KPI 6 列；图表 3 列（趋势图整行 3 列）。
- 1100–760：KPI 3 列；图表 2 列；≤760：KPI 2 列；图表 1 列。
- 390 / 768 / 1440 均不得横向滚动（表格在窄屏内部横向滚动）。

## 7. 自检接口（`window.__app`）

`state()`、`setState({quarter?,region?,plan?})`、`metrics(st?)`、`trend(st?)`、`regionBars(st?)`、`planBars(st?)`、`topAccounts(st?)`、`exportCsv()`、`diag()`、`lastCsv`、`lastCsvRows`。
诊断 JSON 字段：`quarter, region, plan, ending, begin, nrr, active, scrollWidth, innerWidth, errors`。
