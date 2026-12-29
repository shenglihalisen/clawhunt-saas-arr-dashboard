# 数据说明 · 2025 云帆订阅收入数据集

## 文件

| 文件 | 行数 | 说明 |
|---|---|---|
| `accounts.csv` | 60 | `account_id, name, plan, region, start_month, seats, price_per_seat, status`（`seats` 与 `price_per_seat` 为开户时点值） |
| `mrr_movements.csv` | 120 | `month, account_id, type, delta_usd`；`month` 覆盖 2024-07 … 2025-12；`type ∈ {new, expansion, contraction, churn}`；`delta_usd` 为带符号整数（`contraction` / `churn` 为负） |
| `mrr_monthly.csv` | 18 | 全量口径的逐月汇总（参考用）：`month, new_mrr, expansion_mrr, contraction_mrr, churn_mrr, ending_mrr, active_accounts` |
| `targets_2025.json` | — | 季度末 MRR 目标：`targets = {Q1, Q2, Q3, Q4, ALL}`（单位 USD，`ALL` 等于 Q4 年末目标） |

## 口径（与 `inputs/design/spec.md` 一致）

- 套餐单价：Starter `$39`、Pro `$89`、Scale `$149` 每人每月；`new` 的 `delta_usd = seats × price_per_seat`。
- 账户某月末 MRR = 该账户所有 `month ≤ 月末` 的 `delta_usd` 之和；MRR > 0 记为活跃。
- 筛选维度：`quarter ∈ {Q1,Q2,Q3,Q4,ALL}`、`region ∈ {全部,华北,华东,华南,西部}`、`plan ∈ {全部,Starter,Pro,Scale}`。
- **期初 MRR**（所选区间）= 作用域内账户所有 `month < 区间首月` 的 `delta_usd` 之和。
- **区间变动** = 作用域内账户 `区间首月 ≤ month ≤ 区间末月` 的 `new / expansion / contraction / churn` 之和（后两者为负）。
- **期末 MRR** = 期初 + 新客 + 扩张 + 收缩 + 流失。
- **净新增 MRR** = 新客 + 扩张 + 收缩 + 流失；**NRR** = (期初 + 扩张 + 收缩 + 流失) / 期初 × 100%（期初为 0 时为空）；**毛流失率** = −流失 / 期初 × 100%。
- **目标完成率** = 期末 MRR / `targets[quarter]` × 100%（`ALL` 取 `targets.ALL`）；**年化 ARR** = 期末 MRR × 12。
- 逐月趋势：对作用域内（按区域、套餐筛选，忽略季度）账户，取各月月末累计 `delta_usd` 之和，共 12 个点（2025-01 … 2025-12）。
- 区域图：四个区域在所选期末（季度末或 2025-12）的账户 MRR 之和，仅应用套餐筛选（忽略区域筛选）。
- 套餐图：三个套餐在所选期末的账户 MRR 之和，仅应用区域筛选（忽略套餐筛选）。
- Top 8 账户：作用域内账户按期末 MRR 降序（并列按 `account_id` 升序），取前 8 个；占比 = 账户 MRR / 期末 MRR。
- 金额为整数美元；显示时 `$120,300` 千分位、百分比保留 1 位小数。
