# 验收自查 / Acceptance checklist · 云帆订阅 · 2025 收入驾驶舱

场景：数据看板 · 销售分析 · 中等 · 题包目录：本仓库根 · 参考成品入口：`solution/index.html`

## 五条验收标准逐条对照

| 验收标准 | 对应物 | 自检方式 |
|---|---|---|
| 1. 四部分齐全，放一个目录/仓库 | `task/brief.md` · `inputs/` · `solution/` · `rubric.md` | 见 README 的结构说明 |
| 2. 参考成品干净环境可运行、与需求逐条对应 | `solution/index.html`（零依赖、无外链、无外部字体/图片） | 双击 `solution/index.html`；`?quarter=Q2&region=华东&plan=Pro` 初始化筛选 |
| 3. rubric 视觉/功能/定量各有可判定条件 | `rubric.md` 的 V1–V5 / F1–F6 / Q1–Q6 + 反向检查 | 每条都有断言名 |
| 4. 素材来源与授权（覆盖训练、允许改写） | `PROVENANCE.md` · `LICENSE`（MIT） | 无外部素材 |
| 5. 属指定场景与题型、不与其他单重复 | `task/brief.md` 首段写明场景与编号 | 与前次/同批题材不重 |

## 一键复验

```bash
python tools/verify.py    # 末行必须是 ALL CHECKS PASSED (90/90)
```

当前实测：**90/90** 条断言全部通过（详见 `verification-evidence.json`）。

## 内容深度（可核对的事实）

- 60 账户 × 18 个月 120 条带符号 MRR 流水；季度 × 区域 × 套餐三筛选，100 个组合全量数值有限
- 6 张 KPI 卡 + 4 张手写内联 SVG 图 + Top 8 表 + CSV 导出
- Python 读取原始 CSV 独立复算 6 个筛选状态，与页面差 ≤ 1e-6；100 组合稳定性扫描
- 恒等式 期末 = 期初 + 新客 + 扩张 + 收缩 + 流失 逐状态成立

## 已知边界

见 README 的「已知边界」小节；不影响上述验收条款。
