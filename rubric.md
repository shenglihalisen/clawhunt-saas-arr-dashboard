# 验收 Rubric · 2025 云帆订阅收入驾驶舱（SaaS 销售分析看板）

> 每项均为可判定「是 / 否」的达标条件；复验命令 `python tools/verify.py`。

## 视觉 V1–V5

| ID | 判定条件 | 验证位置 |
|---|---|---|
| V1 | 页面默认展示 6 张 KPI 卡（`#kpi-ending` … `#kpi-attain`）、4 张图、Top 8 表，标题含「云帆订阅」 | `verify.py` DOM checks |
| V2 | 趋势图 12 个 `circle.trend-pt` + `polyline.trend-line`；瀑布 6 根 `rect.wf-bar`；区域 4 根 `rect.region-bar`；套餐 3 根 `rect.plan-bar` | `verify.py` chart element checks |
| V3 | 1440×900 整页截图与 `inputs/design/reference.png` 相似度 ≥ 0.99 | `verify.py` reference similarity |
| V4 | 390 / 768 / 1440 三档视口均无横向溢出（宽表在 `.table-wrap` 内滚动） | `verify.py` viewport checks |
| V5 | 暗色主题、KPI 主值等宽数字、配色与 `inputs/design/spec.md` §6 一致 | `inputs/design/spec.md`、`evidence/shot_1440.png` 目检 |

## 功能 F1–F6

| ID | 判定条件 | 验证位置 |
|---|---|---|
| F1 | 默认状态 `ALL/全部/全部`；`#kpi-ending` 为 `$120,300`，`#kpi-begin` `$xx,xxx`，`#kpi-active` 45，`#kpi-nrr` 1 位小数，`#kpi-attain` 1 位小数，`periodLabel` 为 `2025 全年（1–12 月）` | `verify.py` default DOM checks |
| F2 | 点击 Q2 → `state().quarter == "Q2"`，KPI 与 Python 复算一致，`periodLabel` 为 `2025 Q2（4–6 月）`，按钮 active | `verify.py` Q2 checks |
| F3 | 区域选「华东」、套餐选「Pro」→ 状态 `Q2/华东/Pro`，KPI 与 Python 复算一致，`#tableHint` 含华东与 Pro，表格行数 = min(8, 作用域活跃数) | `verify.py` filtered checks |
| F4 | 「重置筛选」恢复默认且 KPI 回到默认值；「导出当前视图 CSV」使 `lastCsvRows == 活跃账户数`，CSV 含表头与首行 = 第 1 名账户，`#exportStatus` 含「已导出」 | `verify.py` reset / CSV checks |
| F5 | URL `?quarter=Q3&region=华南&plan=Scale` 直接落到对应状态且 KPI 正确；`?diag=1` 输出可解析 JSON | `verify.py` URL / diag checks |
| F6 | 控制台错误 0；资源全部来自 `127.0.0.1`；无 `package.json` / `node_modules` | `verify.py` console / resource checks |

## 定量 Q1–Q6

| ID | 判定条件 | 验证位置 |
|---|---|---|
| Q1 | 6 个筛选状态（ALL/Q1/Q2+华东/Q3+Pro/Q4+华南+Scale/ALL+西部+Starter）的 `begin, new, expansion, contraction, churn, netNew, ending, active, target` 与 Python 独立复算差 ≤ 1e-6，`nrr, churnRate, attain` 同 | `verify.py` metrics parity checks |
| Q2 | `trend()` 12 个点与 Python 独立复算一致（ALL、Q1 两状态） | `verify.py` trend parity |
| Q3 | `regionBars()` 4 项、`planBars()` 3 项与 Python 独立复算一致（ALL、Q1 两状态） | `verify.py` region/plan parity |
| Q4 | `topAccounts()` 排序与金额与 Python 独立复算一致（默认与 Q4+华南+Scale 两状态） | `verify.py` topAccounts parity |
| Q5 | 恒等式 `期末 = 期初 + 新客 + 扩张 + 收缩 + 流失` 在 Python 侧与 JS `metrics()` 均成立（diff = 0） | 同上 parity + `data_dictionary.md` |
| Q6 | 确定性：同一状态两次加载 1440×900 截图 SHA-256 相同；`python tools/verify.py` 末行 `ALL CHECKS PASSED (n/n)` | `verify.py` determinism check |

## 反向检查

- 若任一指标由硬编码常量而非数据计算得出，或与 `data_dictionary.md` 口径不符，判否。
- 若季度/区域/套餐筛选后 KPI、图表、表格未同步重算，判否。
- 若页面依赖外链字体、CDN、图片或外部脚本，判否。
- 若参考图与参考成品截图不一致，或复验脚本以假断言代替独立复算，判否。
