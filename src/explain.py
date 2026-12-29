# -*- coding: utf-8 -*-
"""阶段 4：SHAP 可解释分析（TreeExplainer）。"""
import json
import os

import joblib
import matplotlib
import numpy as np
import pandas as pd
import shap
from sklearn.model_selection import GroupShuffleSplit

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(BASE, "data", "processed", "dataset.csv")
META = os.path.join(BASE, "data", "processed", "feature_meta.json")
MODEL = os.path.join(BASE, "models", "rf_full_30.joblib")
REPORT_DIR = os.path.join(BASE, "reports")
SEED = 42
N_EXPLAIN = 1000


def main() -> None:
    os.makedirs(REPORT_DIR, exist_ok=True)
    df = pd.read_csv(CSV)
    meta = json.load(open(META, encoding="utf-8"))
    feats = [f for dim in meta["features"].values() for f in dim]
    y = df["y"].astype(int)
    groups = df["Domain"].astype(str)

    splitter = GroupShuffleSplit(n_splits=1, test_size=0.3, random_state=SEED)
    _, test_idx = next(splitter.split(df[feats], y, groups))
    test = df.iloc[test_idx].reset_index(drop=True)

    sample = test.sample(n=min(N_EXPLAIN, len(test)), random_state=SEED)
    X = sample[feats]

    model = joblib.load(MODEL)
    explainer = shap.TreeExplainer(model)
    sv = explainer.shap_values(X)
    if isinstance(sv, list):          # 二分类旧接口
        sv = sv[1]
    sv = np.asarray(sv)
    if sv.ndim == 3:                  # shap >=0.46: (n_samples, n_features, n_classes)
        sv = sv[:, :, 1]

    mean_abs = np.abs(sv).mean(axis=0)
    order = np.argsort(mean_abs)[::-1]
    ranking = [{"feature": feats[i], "mean_abs_shap": round(float(mean_abs[i]), 5)}
               for i in order]

    # 全局：蜂群图
    plt.figure(figsize=(9, 7))
    shap.summary_plot(sv, X, feature_names=feats, show=False, plot_size=None)
    plt.tight_layout()
    plt.savefig(os.path.join(REPORT_DIR, "shap_beeswarm.png"), dpi=150, bbox_inches="tight")
    plt.close()

    # 全局：重要性条形图
    plt.figure(figsize=(9, 7))
    shap.summary_plot(sv, X, feature_names=feats, plot_type="bar", show=False)
    plt.tight_layout()
    plt.savefig(os.path.join(REPORT_DIR, "shap_bar.png"), dpi=150, bbox_inches="tight")
    plt.close()

    # 单样本解释：挑一个被判为钓鱼的样本，输出 top 特征
    phish_pos = int(np.where(sample["y"].values == 1)[0][0])
    row_sv = sv[phish_pos]
    local = sorted(
        [{"feature": f, "value": float(sample[feats].iloc[phish_pos][f]),
          "shap": round(float(row_sv[i]), 5)} for i, f in enumerate(feats)],
        key=lambda d: abs(d["shap"]), reverse=True,
    )[:8]

    result = {
        "n_explained": int(len(sample)),
        "global_ranking": ranking,
        "example_url": sample["URL"].iloc[phish_pos],
        "example_local": local,
    }
    with open(os.path.join(REPORT_DIR, "shap_result.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("top5:", [d["feature"] for d in ranking[:5]])
    print("example:", result["example_url"][:80])
    for d in local[:5]:
        print("  ", d["feature"], d["shap"], d["value"])


if __name__ == "__main__":
    main()
