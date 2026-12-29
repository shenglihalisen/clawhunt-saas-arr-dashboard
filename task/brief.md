# 原始需求 · 2025 云帆订阅收入驾驶舱（SaaS 销售分析看板）

> Visual Coding 题包 · 场景「数据看板」· 子题「销售分析」· 难度：中等 · 编号 #01824
>
> 本题是一道**评测题**：给出合成 SaaS 订阅数据集（`inputs/data/`：60 账户、120 条 MRR 变动、季度目标）与字段口径（`data_dictionary.md`）、界面规格（`inputs/design/spec.md`）与参考图（`inputs/design/reference.png`），要求用原生代码交付离线可运行、可交互的「云帆订阅 2025 收入驾驶舱」。`solution/` 为通过全部 rubric 的标准答案，`rubric.md` 为评分器。需求分三轮演进（R1–R10）。

## 背景（委托方口吻）

「云帆订阅」是一家做企业协作 SaaS 的公司，财务和增长团队每月要看三件事：期末 MRR 到哪儿了、净新增怎么来的、哪个区域 / 套餐在拖后腿。现在只有导出的流水表，我们要一个能按季度、区域、套餐切的驾驶舱。要求纯前端、零依赖、离线能跑，数字随便抽一个都能跟数据对上。

## 第一轮需求（v1 · 指标与筛选）

- **R1 数据装载**：从 `inputs/data/` 的 `accounts.csv`、`mrr_movements.csv`、`targets_2025.json` 计算全部指标（页面内以 `solution/data.js` 内嵌同一份数据，保证 `file://` 可跑）。
- **R2 筛选**：提供季度（Q1–Q4 / 全年）、区域（全部 / 华北 / 华东 / 华南 / 西部）、套餐（全部 / Starter / Pro / Scale）三个筛选；默认 `ALL / 全部 / 全部`；支持 `?quarter=&region=&plan=` 初始化；筛选变化时所有 KPI、图表、表格同步重算。
- **R3 KPI 指标卡**：6 张卡——期末 MRR（附年化 ARR）、期初 MRR、净新增 MRR（附新客/扩张/收缩/流失四项）、净收入留存 NRR（附毛流失率）、期末活跃账户、期末 MRR 目标完成率（附目标值）。口径严格按 `data_dictionary.md`，必须满足 `期末 = 期初 + 新客 + 扩张 + 收缩 + 流失`。

## 第二轮需求（v2 · 图表与账户榜单）

- **R4 逐月趋势图**：内联 SVG 折线 + 面积，12 个点（2025-01 … 2025-12），仅受区域 / 套餐筛选影响；x 轴为月份，y 轴 4 条网格线。
- **R5 MRR 变动瀑布图**：内联 SVG，6 根柱（期初 / 新客 / 扩张 / 收缩 / 流失 / 期末），颜色区分 total / pos / neg，柱顶标值；随季度、区域、套餐筛选变化。
- **R6 区域与套餐结构图**：区域图 4 根横条（仅受套餐筛选，所选区域高亮）；套餐图 3 根竖柱（仅受区域筛选）；两者都取所选季度期末。
- **R7 Top 8 账户表**：列 `# / 账户 / 套餐 / 区域 / 席位 / 期末 MRR / 占比`，按期末 MRR 降序、并列按 `account_id` 升序；不足 8 行按实际渲染。

## 第三轮需求（v3 · 交互、导出、可复现与交付）

- **R8 交互与导出**：重置筛选回到默认；「导出当前视图 CSV」生成含 11 行 `metric,value` 与作用域内全部活跃账户明细的 CSV，写入 `window.__app.lastCsv` 与 `lastCsvRows`，`#exportStatus` 显示「已导出 N 条账户记录（CSV · quarter / region / plan）」。
- **R9 可复现与自检**：`?diag=1` 在页脚输出诊断 JSON（`quarter, region, plan, ending, begin, nrr, active, scrollWidth, innerWidth, errors`）；暴露 `window.__app`（`state / setState / metrics / trend / regionBars / planBars / topAccounts / exportCsv / diag`）。同一状态两次加载截图必须逐像素一致。
- **R10 交付结构与合规**：公开仓库含中英双语 `README.md`、`LICENSE`、`PROVENANCE.md`、`task/brief.md`、`inputs/`（数据 + 口径 + 规格 + 参考图）、`solution/`（原生实现 + 对照表）、`rubric.md`、`tools/gen_data.py`、`tools/build_data_js.py`、`tools/capture_reference.py`、`tools/verify.py`、`evidence/`、`verification-evidence.json`。零依赖、无外链、无外部字体与图片；数据为合成数据，MIT 授权覆盖 AI 训练与评测并允许改写。

## 验收标准映射

| 平台验收标准 | 对应交付 |
|---|---|
| 1. 四部分齐全，放一个目录/仓库 | `task/brief.md`、`inputs/`、`solution/`、`rubric.md` |
| 2. 参考成品干净环境可运行，与原始需求逐条对应 | `solution/index.html`（直接双击或静态服务），`solution/README.md` 需求→实现对照表 |
| 3. rubric 对视觉、功能、定量结果各有可判定（是/否）条件 | `rubric.md` V1–V5 / F1–F6 / Q1–Q6 |
| 4. 附素材来源与授权说明 | `PROVENANCE.md`、`LICENSE` |
| 5. 属指定场景与题型，不与其他单重复 | 「销售分析」SaaS MRR/NRR 驾驶舱（60 账户、120 条流水、瀑布图 + NRR），编号 #01824，与零售复盘题数据与指标口径互不重复 |
