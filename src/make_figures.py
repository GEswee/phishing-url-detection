# -*- coding: utf-8 -*-
"""生成报告 / PPT 用的图表。"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REP = os.path.join(BASE, "reports")
FIG = os.path.join(REP, "figures")
os.makedirs(FIG, exist_ok=True)

ACCENT = "#2F6FED"
GREEN = "#2E9E6B"
RED = "#D9534F"
GRAY = "#8A9BB0"


def fig_model_compare():
    labels = ["30维·随机森林", "30维·逻辑回归", "18维·随机森林", "18维·逻辑回归"]
    acc = [0.9960, 0.9947, 0.9940, 0.9857]
    f1 = [0.9961, 0.9948, 0.9942, 0.9860]
    x = np.arange(len(labels))
    w = 0.36
    fig, ax = plt.subplots(figsize=(8, 4.2))
    b1 = ax.bar(x - w / 2, acc, w, label="准确率", color=ACCENT)
    b2 = ax.bar(x + w / 2, f1, w, label="F1", color=GREEN)
    for b, v in list(zip(b1, acc)) + list(zip(b2, f1)):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.0006, f"{v:.4f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0.97, 1.0)
    ax.set_ylabel("指标值")
    ax.set_title("不同特征集与模型的性能对比", fontsize=12)
    ax.legend(frameon=False, fontsize=9)
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig_model_compare.png"), dpi=200)
    plt.close(fig)


def fig_adversarial():
    labels = ["基准（无攻击）", "同形字符", "短链", "参数填充"]
    before = [0.995, 0.990, 1.000, 1.000]
    after = [None, 1.000, 1.000, 1.000]
    x = np.arange(len(labels))
    w = 0.36
    fig, ax = plt.subplots(figsize=(8, 4.2))
    b1 = ax.bar(x - w / 2, before, w, label="原始模型", color=GRAY)
    after_vals = [1.0 if v is None else v for v in after]
    b2 = ax.bar(x + w / 2, after_vals, w, label="增强训练后", color=ACCENT)
    for i, (v1, v2) in enumerate(zip(before, after)):
        ax.text(i - w / 2, v1 + 0.001, f"{v1:.3f}", ha="center", va="bottom", fontsize=8)
        if v2 is not None:
            ax.text(i + w / 2, v2 + 0.001, f"{v2:.3f}", ha="center", va="bottom", fontsize=8)
        else:
            ax.text(i + w / 2, 0.985, "—", ha="center", va="bottom", fontsize=9, color=GRAY)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0.98, 1.005)
    ax.set_ylabel("检测率")
    ax.set_title("三类对抗样本下的检测率（400 条钓鱼样本）", fontsize=12)
    ax.legend(frameon=False, fontsize=9)
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig_adversarial.png"), dpi=200)
    plt.close(fig)


CN = {
    "NoOfExternalRef": "外链数量",
    "HasDescription": "页面描述",
    "IsHTTPS": "HTTPS",
    "DomainTitleMatchScore": "域名-标题匹配度",
    "NoOfEmptyRef": "空链接数",
    "NoOfDegitsInURL": "URL 数字数",
    "URLLength": "URL 长度",
    "IsResponsive": "页面可响应",
    "SpacialCharRatioInURL": "特殊字符占比",
    "NoOfLettersInURL": "URL 字母数",
    "HasFavicon": "网站图标",
    "NoOfSubDomain": "子域名层级",
    "CharContinuationRate": "字符连续率",
    "DomainLength": "域名长度",
    "min_levenshtein_to_brand": "与品牌最小编辑距离",
    "suspicious_tld": "可疑 TLD",
    "TLDLength": "TLD 长度",
    "brand_in_host": "主机名含品牌词",
}


def fig_importance():
    data = json.load(open(os.path.join(REP, "metrics.json"), encoding="utf-8"))
    top = data["scenarios"]["full_30"]["rf_top_features"][:12]
    names = [CN.get(d["feature"], d["feature"]) for d in top][::-1]
    vals = [d["importance"] for d in top][::-1]
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.barh(names, vals, color=ACCENT)
    for b, v in zip(bars, vals):
        ax.text(v + 0.004, b.get_y() + b.get_height() / 2, f"{v:.3f}", va="center", fontsize=8)
    ax.set_xlabel("随机森林特征重要性")
    ax.set_title("30 维特征重要性 Top 12", fontsize=12)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig_importance.png"), dpi=200)
    plt.close(fig)


def fig_pipeline():
    boxes = [
        ("数据采集", "PhiUSIIL（UCI 967）\nTranco 正常域名备用"),
        ("预处理", "采样 1 万条（5:5）\n按域名分组切分 7:3"),
        ("特征工程", "30 维 / 4 维度\n域名·品牌·页面·重定向"),
        ("模型构建", "随机森林（主）\n逻辑回归（基线）"),
        ("可解释与对抗", "SHAP 全局 / 单样本\n同形字符·短链·参数填充"),
        ("系统实现", "Flask 后端\nHTML/CSS 前端"),
    ]
    fig, ax = plt.subplots(figsize=(11, 5.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.7)
    ax.axis("off")
    bw, bh = 2.6, 1.35
    positions = [(0.35, 2.45), (3.7, 2.45), (7.05, 2.45), (0.35, 0.5), (3.7, 0.5), (7.05, 0.5)]
    for (title, sub), (x0, y0) in zip(boxes, positions):
        ax.add_patch(FancyBboxPatch((x0, y0), bw, bh, boxstyle="round,pad=0.06,rounding_size=0.12",
                                    linewidth=1.2, edgecolor=ACCENT, facecolor="#F4F8FF"))
        ax.text(x0 + bw / 2, y0 + bh - 0.33, title, ha="center", va="center", fontsize=11.5,
                color="#1B2A4A", fontweight="bold")
        ax.text(x0 + bw / 2, y0 + 0.38, sub, ha="center", va="center", fontsize=8.6, color="#4A5A72")

    def arrow(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.4))

    arrow(2.98, 3.12, 3.68, 3.12)
    arrow(6.33, 3.12, 7.03, 3.12)
    # 第三格 -> 第四格：向下再折回左侧，走两行之间的空隙
    ax.plot([8.35, 8.35], [2.42, 2.22], color=ACCENT, lw=1.4)
    ax.plot([8.35, 1.65], [2.22, 2.22], color=ACCENT, lw=1.4)
    arrow(1.65, 2.22, 1.65, 1.89)
    arrow(2.98, 1.17, 3.68, 1.17)
    arrow(6.33, 1.17, 7.03, 1.17)
    ax.text(5.0, 4.35, "系统技术路线", ha="center", va="center", fontsize=13, fontweight="bold", color="#1B2A4A")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig_pipeline.png"), dpi=200)
    plt.close(fig)


def fig_shap_local():
    data = json.load(open(os.path.join(REP, "shap_result.json"), encoding="utf-8"))
    local = data["example_local"]
    names = [CN.get(d["feature"], d["feature"]) for d in local][::-1]
    vals = [d["shap"] for d in local][::-1]
    colors = [RED if v > 0 else GREEN for v in vals]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    bars = ax.barh(names, vals, color=colors)
    for b, v in zip(bars, vals):
        ax.text(v + (0.004 if v > 0 else -0.004), b.get_y() + b.get_height() / 2,
                f"{v:+.3f}", va="center", ha="left" if v > 0 else "right", fontsize=8)
    ax.axvline(0, color="#333", lw=0.8)
    lo, hi = min(vals), max(vals)
    ax.set_xlim(lo - 0.035, hi + 0.035)
    ax.set_xlabel("SHAP 值（正 = 推高钓鱼概率，负 = 降低）")
    ax.set_title("单样本解释：" + data["example_url"][:52], fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", alpha=0.2)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig_shap_local.png"), dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    fig_model_compare()
    fig_adversarial()
    fig_importance()
    fig_pipeline()
    fig_shap_local()
    print("figures:", sorted(os.listdir(FIG)))
