# 需求书 · 2025 云帆订阅收入驾驶舱（SaaS 销售分析）

公司做企业协作 SaaS。财务和增长团队每个月要看三件事：期末 MRR 到哪儿了、净新增怎么来的、哪个区域或套餐在拖后腿。现在手上只有导出的流水表，需要一个能按季度、区域、套餐切的看板——纯前端、零依赖、离线能跑，数字随便抽一个都能跟数据对上。

## 第一轮：指标与筛选

- **R1 数据装载**：从 `inputs/data/` 的 `accounts.csv`、`mrr_movements.csv`、`targets_2025.json` 计算全部指标（页面以 `solution/data.js` 内嵌同一份数据，`file://` 可跑）。
- **R2 筛选**：季度（Q1–Q4 / 全年）、区域（全部 / 华北 / 华东 / 华南 / 西部）、套餐（全部 / Starter / Pro / Scale）；默认 `ALL / 全部 / 全部`；支持 `?quarter=&region=&plan=` 初始化；筛选一变，KPI、图表、表格都跟着重算。
- **R3 KPI 卡**：6 张——期末 MRR（附年化 ARR）、期初 MRR、净新增 MRR（附新客/扩张/收缩/流失）、NRR（附毛流失率）、期末活跃账户、期末 MRR 目标完成率（附目标值）。口径见 `data_dictionary.md`，必须满足 `期末 = 期初 + 新客 + 扩张 + 收缩 + 流失`。

## 第二轮：图表与账户榜单

- **R4 逐月趋势图**：内联 SVG 折线 + 面积，12 个点（2025-01 … 2025-12），只受区域和套餐筛选影响；x 轴月份，y 轴 4 条网格线。
- **R5 MRR 变动瀑布**：内联 SVG，6 根柱（期初 / 新客 / 扩张 / 收缩 / 流失 / 期末），颜色区分 total / pos / neg，柱顶标值；随季度、区域、套餐变化。
- **R6 区域与套餐图**：区域 4 根横条（只受套餐筛选，所选区域高亮）；套餐 3 根竖柱（只受区域筛选）；都取所选季度期末。
- **R7 Top 8 账户表**：列 `# / 账户 / 套餐 / 区域 / 席位 / 期末 MRR / 占比`，按期末 MRR 降序、并列按 `account_id` 升序；不足 8 行按实际。

## 第三轮：交互、导出、可复现、交付

- **R8 交互与导出**：「重置筛选」回到默认；「导出当前视图 CSV」生成含 11 行 `metric,value` 与作用域内全部活跃账户明细的 CSV，写入 `window.__app.lastCsv` 与 `lastCsvRows`，`#exportStatus` 显示「已导出 N 条账户记录（CSV · quarter / region / plan）」。
- **R9 可复现与自检**：`?diag=1` 页脚输出诊断 JSON（`quarter, region, plan, ending, begin, nrr, active, scrollWidth, innerWidth, errors`）；暴露 `window.__app`（`state / setState / metrics / trend / regionBars / planBars / topAccounts / exportCsv / diag`）。同一状态两次加载截图逐像素一致。
- **R10 交付**：公开仓库含中英 `README.md`、`LICENSE`、`PROVENANCE.md`、`task/brief.md`、`inputs/`（数据 + 口径 + 规格 + 参考图）、`solution/`（含对照表）、`rubric.md`、`tools/gen_data.py`、`tools/build_data_js.py`、`tools/capture_reference.py`、`tools/verify.py`、`evidence/`、`verification-evidence.json`。零依赖、无外链、无外部字体与图片；合成数据，MIT 授权（覆盖 AI 训练与评测，允许改写）。

## 验收对照

| 验收要求 | 对应文件 |
|---|---|
| 四部分齐全，放一个目录/仓库 | `task/brief.md`、`inputs/`、`solution/`、`rubric.md` |
| 参考成品干净环境可运行，与需求逐条对应 | `solution/index.html`（双击或静态服务），对应关系见 `solution/README.md` |
| rubric 对视觉、功能、定量各有可判定条件 | `rubric.md` 的 V1–V5 / F1–F6 / Q1–Q6 |
| 附素材来源与授权说明 | `PROVENANCE.md`、`LICENSE` |
| 属指定场景与题型，不与其他单重复 | 「销售分析」SaaS MRR/NRR 驾驶舱，瀑布图 + NRR + Top 8，编号 #01824 |
