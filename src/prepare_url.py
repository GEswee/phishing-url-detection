# -*- coding: utf-8 -*-
"""用统一的 URL 特征提取器重算 18 维特征，并训练在线场景模型。

这样训练与 Flask 推理的口径完全一致（不依赖数据集预计算列）。
"""
import json
import os
import sys

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from url_features import URL_ONLY_FEATURES, extract_url_features  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(BASE, "data", "processed", "dataset.csv")
OUT = os.path.join(BASE, "data", "processed", "dataset_url.csv")
MODEL_DIR = os.path.join(BASE, "models")
REPORT_DIR = os.path.join(BASE, "reports")
SEED = 42


def main() -> None:
    os.makedirs(MODEL_DIR, exist_ok=True)
    os.makedirs(REPORT_DIR, exist_ok=True)

    df = pd.read_csv(CSV)
    rows = [extract_url_features(u) for u in df["URL"]]
    url_df = pd.DataFrame(rows)[URL_ONLY_FEATURES]
    df = pd.concat([df[["URL", "Domain", "y"]].reset_index(drop=True), url_df], axis=1)

    diff = (url_df.values - df[URL_ONLY_FEATURES].values).astype(float)
    print("recomputed rows:", len(df), "nan:", int(df[URL_ONLY_FEATURES].isna().sum().sum()))

    splitter = GroupShuffleSplit(n_splits=1, test_size=0.3, random_state=SEED)
    train_idx, test_idx = next(splitter.split(df[URL_ONLY_FEATURES], df["y"], df["Domain"]))
    X_train, X_test = df[URL_ONLY_FEATURES].iloc[train_idx], df[URL_ONLY_FEATURES].iloc[test_idx]
    y_train, y_test = df["y"].iloc[train_idx], df["y"].iloc[test_idx]

    rf = RandomForestClassifier(n_estimators=300, n_jobs=-1, random_state=SEED,
                                class_weight="balanced_subsample")
    rf.fit(X_train, y_train)
    lr = make_pipeline(StandardScaler(),
                       LogisticRegression(max_iter=2000, random_state=SEED, class_weight="balanced"))
    lr.fit(X_train, y_train)

    def metrics(model, name):
        pred = model.predict(X_test)
        prob = model.predict_proba(X_test)[:, 1]
        return {
            "name": name,
            "accuracy": round(float(accuracy_score(y_test, pred)), 4),
            "precision": round(float(precision_score(y_test, pred)), 4),
            "recall": round(float(recall_score(y_test, pred)), 4),
            "f1": round(float(f1_score(y_test, pred)), 4),
            "roc_auc": round(float(roc_auc_score(y_test, prob)), 4),
        }

    out = {
        "note": "18 维 URL 侧特征由 src/url_features.py 统一重算，与 Flask 推理同口径",
        "n_train": int(len(train_idx)), "n_test": int(len(test_idx)),
        "RandomForest": metrics(rf, "RandomForest"),
        "LogisticRegression": metrics(lr, "LogisticRegression"),
        "rf_top_features": sorted(
            [{"feature": f, "importance": round(float(v), 5)}
             for f, v in zip(URL_ONLY_FEATURES, rf.feature_importances_)],
            key=lambda d: d["importance"], reverse=True)[:12],
    }
    joblib.dump(rf, os.path.join(MODEL_DIR, "rf_url.joblib"))
    joblib.dump(lr, os.path.join(MODEL_DIR, "lr_url.joblib"))
    df.to_csv(OUT, index=False)
    with open(os.path.join(REPORT_DIR, "metrics_url.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print("RF:", out["RandomForest"])
    print("LR:", out["LogisticRegression"])
    print("top5:", [d["feature"] for d in out["rf_top_features"][:5]])


if __name__ == "__main__":
    main()
