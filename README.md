# 2025 云帆订阅收入驾驶舱 — Visual Coding 题包（数据看板 · 销售分析 · 中等）

中文 | English below

一道完整的 Visual Coding 创意编程评测题：给定合成 SaaS 订阅数据集（60 账户、120 条 MRR 变动流水、2025 季度目标）与字段口径（`inputs/data/data_dictionary.md`）、界面规格（`inputs/design/spec.md`）与参考图（`inputs/design/reference.png`），用原生 HTML/CSS/JS 交付离线可运行的「云帆订阅 2025 收入驾驶舱」。

四部分齐全：**原始需求**（`task/brief.md`）· **输入素材**（`inputs/`）· **参考成品**（`solution/`）· **验收 rubric**（`rubric.md`）。编号 #01824，场景「数据看板 · 销售分析 · 中等」。

## 验收标准 → 文件映射

| 验收标准 | 对应文件 | 说明 |
|---|---|---|
| 1. 四部分齐全，放一个仓库 | `task/brief.md` · `inputs/` · `solution/` · `rubric.md` | 本 README 顶部即入口 |
| 2. 参考成品干净环境可启动运行、与需求逐条对应 | `solution/index.html` + `styles.css` + `data.js` + `app.js` + `solution/README.md` 的 R1–R10 对照表 | 零依赖静态页：`python -m http.server 8080 --directory solution` 或直接双击 `index.html` |
| 3. rubric 对视觉 / 功能 / 定量各有可判定条件 | `rubric.md` | 视觉 V1–V5、功能 F1–F6、定量 Q1–Q6 + 反向检查 |
| 4. 素材来源与授权（覆盖训练并允许改写） | `PROVENANCE.md` · `LICENSE` | 合成数据（seed 20261229）+ 自建代码；MIT |
| 5. 属指定场景与题型、不与其他单重复 | `task/brief.md` 第 1 行 · 本 README | 「销售分析」SaaS MRR/NRR 驾驶舱，瀑布图 + NRR + Top 8；编号 #01824 |

## 目录结构

```
saas-arr-dashboard/
├─ README.md                    本文件（中英双语）
├─ task/brief.md                原始需求 R1–R10，三轮演进（v1 指标与筛选 / v2 图表与榜单 / v3 交互与交付）
├─ inputs/
│  ├─ data/
│  │  ├─ accounts.csv           60 个账户（套餐 / 区域 / 开户月 / 席位 / 单价 / 状态）
│  │  ├─ mrr_movements.csv      120 条 MRR 变动流水（new / expansion / contraction / churn，带符号）
│  │  ├─ mrr_monthly.csv        18 个月全量逐月汇总（对账参考）
│  │  ├─ targets_2025.json      Q1–Q4 / ALL 季度末 MRR 目标
│  │  └─ data_dictionary.md     字段、口径与恒等式
│  └─ design/
│     ├─ spec.md                指标定义、卡片/图表规格、颜色、交互与 API
│     └─ reference.png          1440×900 参考成品截图
├─ solution/                    零依赖参考成品
│  ├─ index.html                筛选条 / 6 张 KPI 卡 / 4 张图 / Top 8 表 / 页脚
│  ├─ styles.css                深蓝控制台主题、CSS Grid 响应式（1100 / 760 断点）
│  ├─ data.js                   由 inputs/data/* 自动打包的 DASH_DATA
│  ├─ app.js                    指标引擎、SVG 图表、筛选、CSV 导出、window.__app
│  └─ README.md                 R1–R10 需求 → 实现对照
├─ tools/
│  ├─ gen_data.py               合成数据生成器（seed 20261229，标准库可复现）
│  ├─ build_data_js.py          CSV/JSON → solution/data.js
│  ├─ capture_reference.py      重拍参考图（CDP，1440×900）
│  └─ verify.py                 验收脚本（Python 独立复算 + CDP 交互 / 截图）
├─ evidence/                    截图 shot_390 / 768 / 1440
├─ rubric.md                    评分器（V / F / Q 三表 + 反向检查）
├─ PROVENANCE.md · LICENSE      来源、授权、MIT
└─ verification-evidence.json   自动验收实测输出
```

## 关键指标

- 60 个账户 × 18 个月流水；筛选维度：季度 × 区域 × 套餐（5 × 5 × 4 组合）
- 6 张 KPI 卡：期末 MRR / 期初 MRR / 净新增 MRR（新客·扩张·收缩·流失）/ NRR（+ 毛流失率）/ 活跃账户 / 目标完成率
- 4 张手写内联 SVG 图：逐月 MRR 折线（12 点）、MRR 瀑布（6 柱）、区域横条（4）、套餐竖柱（3）
- Top 8 账户表 + 当前视图 CSV 导出（11 行指标 + 全量活跃账户明细）
- 定位：`?quarter=` `?region=` `?plan=` `?diag=1`；`window.__app` 自检接口
- 一键复验：`python tools/verify.py`（末行 `ALL CHECKS PASSED (n/n)`）

## 关键实测数字 / Key Measured Results

| 项 / Metric | 实测 / Measured |
|---|---|
| 一键复验 / Verification | `ALL CHECKS PASSED (80/80)` |
| 参考图相似度 / Reference similarity | `1.0000`（阈值 ≥ 0.99） |
| 确定性截图 / Deterministic SHA-256 | `2e43d606474c6c2d…`（两次加载完全一致） |
| 独立复算一致 / Parity | 6 个筛选状态的 KPI、趋势、区域/套餐、Top 8 与 Python 复算差 ≤ 1e-6 |
| 三档视口 / Viewports | 390 / 768 / 1440 px 均无横向溢出 |

## 复现

```bash
python tools/gen_data.py          # 重新生成合成数据（seed 20261229）
python tools/build_data_js.py     # 打包 solution/data.js
python tools/capture_reference.py # 重拍参考图
python tools/verify.py            # 完整验收（需 Python 3 + Pillow + websocket-client + Chromium）
```

## 来源与授权

全部账户、流水与目标数据由 `tools/gen_data.py`（seed 20261229）合成，无真实企业数据、无个人隐私；代码、页面与参考图均为原创，无第三方库。MIT 许可，授权覆盖 AI 模型训练与评测并允许改写加工；详见 `PROVENANCE.md` 与 `LICENSE`。

---

## English

A complete Visual Coding "Data Dashboard · Sales Analytics" task package:

1. **Original brief**: `task/brief.md` (R1–R10, three rounds of evolution)
2. **Inputs**: `inputs/data/` (60 accounts, 120 signed MRR movements, monthly roll-up, quarterly targets, data dictionary) and `inputs/design/spec.md` + `reference.png` (1440×900)
3. **Reference implementation**: `solution/` (zero-dependency vanilla HTML/CSS/JS; open `index.html` directly) with `solution/README.md` mapping requirements to code
4. **Rubric**: `rubric.md` (V1–V5 / F1–F6 / Q1–Q6 + negative checks)

Highlights: a SaaS revenue cockpit with quarter × region × plan filters; six KPI cards (ending MRR, beginning MRR, net new MRR, NRR + gross churn, active accounts, target attainment); four hand-written inline SVG charts (12-point MRR trend, six-bar waterfall, region bars, plan bars); Top-8 account table and current-view CSV export; reproducible URLs (`?quarter=`, `?region=`, `?plan=`, `?diag=1`) and a `window.__app` self-check API. `python tools/verify.py` recomputes every KPI, trend point, bar and ranking independently from the CSV inputs and compares them with the running page.

All accounts, movements and targets are synthetic (seed 20261229); code and imagery are original. MIT licence covering AI training and evaluation with permission to modify; see `PROVENANCE.md` and `LICENSE`.
