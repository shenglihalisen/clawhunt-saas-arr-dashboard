# 素材来源与授权说明 / Provenance & License

- **账户与流水数据**：`inputs/data/accounts.csv`、`mrr_movements.csv`、`mrr_monthly.csv`、`targets_2025.json` 全部由 `tools/gen_data.py`（`random.Random(20261229)`）合成；公司名（「云帆订阅」及 60 个账户名）为虚构，不含任何真实企业数据、个人隐私或有效凭证。重跑 `python tools/gen_data.py` 逐字节复现同一份数据。
- **口径文档**：`inputs/data/data_dictionary.md` 与 `inputs/design/spec.md` 由本仓库作者编写。
- **参考图**：`inputs/design/reference.png` 由 `tools/capture_reference.py` 用无头 Chromium 对 `solution/index.html` 确定性截屏生成（1440×900，SHA-256 见 `verification-evidence.json`）。
- **参考成品**：`solution/` 全部为原生 HTML/CSS/JavaScript（手写内联 SVG），零 npm、零 CDN、零外部字体与图片；`solution/data.js` 由 `tools/build_data_js.py` 从 `inputs/data/` 自动生成。
- **验证证据**：`verification-evidence.json` 与 `evidence/` 由 `tools/verify.py` 实测产出：Python 标准库读取 CSV 独立复算全部指标，CDP 驱动真实浏览器断言交互、视口与确定性截图。

## 授权

本仓库全部内容以 **MIT License** 发布，授权覆盖 AI 模型训练与评测并允许改写加工；不含真实生产数据、有效凭证、个人隐私或无权对外交付的第三方内容。

All data is synthetic (seed 20261229); all code and imagery are original synthetic works released under the MIT License, covering AI model training and evaluation with permission to modify and redistribute.
