# 基于多维度特征与可解释机器学习的钓鱼 URL 检测系统

> 本科毕业设计 · 网络空间安全 · 2027 届

用 30 维特征（域名结构 / 品牌词仿冒 / 页面内容 / 行为重定向）+ 随机森林做 URL 级钓鱼检测，提供 SHAP 可解释输出与 Flask 在线检测页面。

## 效果

| 特征集 | 模型 | 准确率 | 精确率 | 召回率 | F1 | AUC |
|---|---|---|---|---|---|---|
| 30 维全量 | 随机森林 | **0.9960** | 0.9968 | 0.9955 | 0.9961 | 0.9998 |
| 30 维全量 | 逻辑回归 | 0.9947 | 0.9955 | 0.9942 | 0.9948 | 0.9998 |
| 18 维 URL | 随机森林 | 0.9940 | 0.9948 | 0.9935 | 0.9942 | 0.9983 |
| 18 维 URL | 逻辑回归 | 0.9857 | 0.9915 | 0.9805 | 0.9860 | 0.9956 |

测试集 3,002 条，按 **Domain 分组切分**（训练/测试域名重叠为 0）。

![模型对比](reports/figures/fig_model_compare.png)

## 特性

- **30 维特征**：域名结构 10 + 品牌词仿冒 8 + 页面内容 7 + 行为重定向 5，其中品牌词仿冒 8 维为自研（品牌词位置、连字符组合、最小编辑距离、Punycode / 非 ASCII 检测、可疑 TLD）
- **防泄漏切分**：`GroupShuffleSplit` 按域名分组，避免同一域名同时进训练与测试
- **可解释**：SHAP 全局 + 单样本解释，回答「为什么判恶意」
- **对抗鲁棒**：同形字符 / 短链 / 参数填充三类对抗样本，增强训练后检测率回到 100%
- **在线系统**：Flask + 原生 HTML/CSS，输入 URL 返回风险分、命中特征与 SHAP 贡献

![SHAP](reports/figures/shap_beeswarm.png)

## 快速开始

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

python src/download_data.py     # 下载 PhiUSIIL / Tranco / UCI327 数据集
python src/prepare.py           # 采样 1 万条 + 30 维特征
python src/prepare_url.py       # 18 维 URL 特征重算 + 在线模型
python src/train.py             # 随机森林 vs 逻辑回归
python src/explain.py           # SHAP 全局与单样本解释
python src/adversarial.py       # 三类对抗样本 + 增强训练
python src/app.py               # 启动检测页面 http://127.0.0.1:5000
```

数据与模型体积较大，不随仓库提交（见 `.gitignore`），按上面命令可复现。

## 目录结构

```
phishing-url-detection/
├─ src/
│  ├─ download_data.py    下载数据集
│  ├─ prepare.py          采样 + 30 维特征
│  ├─ url_features.py     18 维 URL 特征提取器（训练/推理共用）
│  ├─ prepare_url.py      重算 18 维 + 在线模型
│  ├─ train.py            随机森林 vs 逻辑回归
│  ├─ explain.py          SHAP 解释
│  ├─ adversarial.py      对抗样本与增强训练
│  ├─ app.py              Flask 应用
│  ├─ make_figures.py     报告图表
│  ├─ build_report.py / build_ppt.py / toc_pages.py   实验报告与答辩材料生成
│  └─ templates/index.html
├─ reports/               指标 JSON、SHAP 与对抗结果、图表、实验报告 PDF
├─ data/                  原始数据与处理后数据（不提交）
├─ models/                训练产物（不提交）
└─ requirements.txt
```

## 数据

- [PhiUSIIL Phishing URL Dataset (UCI 967)](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset)
- [Tranco top-1M](https://tranco-list.eu/)
- [UCI Phishing Websites (327)](https://archive.ics.uci.edu/dataset/327)

原计划使用 PhishTank，但其下载接口返回 403，故改用 UCI 公开数据集；Tranco 仅供对照与备用。

## 已知限制

1. 在线版只用 18 维 URL 侧特征，页面内容与重定向维度依赖离线采集。
2. 短链是 URL 层面的结构性盲区，当前模型能识别是因为训练集里短链与钓鱼高度相关，真实场景需结合重定向解析或黑名单。
3. 数据集本身特征较强，指标仅代表该数据集上的表现，不代表真实流量。
4. 对抗样本只覆盖三类，尚未考虑域名抢注、重定向链等更复杂的规避方式。

## 文档

- 实验报告：[reports/钓鱼URL检测系统_实验报告.pdf](reports/钓鱼URL检测系统_实验报告.pdf)

## 许可

MIT
