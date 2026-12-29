# -*- coding: utf-8 -*-
"""阶段 3：随机森林主模型 + 逻辑回归基线，按 Domain 分组切分。

两套特征集：
  full      30 维（含页面内容、重定向，离线数据集字段）
  url_only  18 维（域名结构 + 品牌词仿冒，在线实时可算）
"""
import json
import os

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(BASE, "data", "processed", "dataset.csv")
META = os.path.join(BASE, "data", "processed", "feature_meta.json")
MODEL_DIR = os.path.join(BASE, "models")
REPORT_DIR = os.path.join(BASE, "reports")
SEED = 42


def eval_model(name, model, X_test, y_test):
    pred = model.predict(X_test)
    prob = model.predict_proba(X_test)[:, 1]
    metrics = {
        "name": name,
        "accuracy": round(float(accuracy_score(y_test, pred)), 4),
        "precision": round(float(precision_score(y_test, pred)), 4),
        "recall": round(float(recall_score(y_test, pred)), 4),
        "f1": round(float(f1_score(y_test, pred)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, prob)), 4),
        "confusion_matrix": confusion_matrix(y_test, pred).tolist(),
    }
    return metrics


def main() -> None:
    os.makedirs(MODEL_DIR, exist_ok=True)
    os.makedirs(REPORT_DIR, exist_ok=True)

    df = pd.read_csv(CSV)
    meta = json.load(open(META, encoding="utf-8"))
    full_feats = [f for dim in meta["features"].values() for f in dim]
    url_feats = meta["features"]["域名结构"] + meta["features"]["品牌词仿冒"]

    y = df["y"].astype(int)
    groups = df["Domain"].astype(str)
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.3, random_state=SEED)
    train_idx, test_idx = next(splitter.split(df[full_feats], y, groups))

    out = {
        "split": "GroupShuffleSplit by Domain, test_size=0.3",
        "n_train": int(len(train_idx)),
        "n_test": int(len(test_idx)),
        "domain_overlap": int(len(set(groups.iloc[train_idx]) & set(groups.iloc[test_idx]))),
        "scenarios": {},
    }

    for scenario, feats in (("full_30", full_feats), ("url_only_18", url_feats)):
        X_train = df[feats].iloc[train_idx]
        X_test = df[feats].iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

        rf = RandomForestClassifier(
            n_estimators=300, n_jobs=-1, random_state=SEED,
            class_weight="balanced_subsample",
        )
        rf.fit(X_train, y_train)
        rf_metrics = eval_model("RandomForest", rf, X_test, y_test)

        lr = make_pipeline(
            StandardScaler(),
            LogisticRegression(max_iter=2000, random_state=SEED, class_weight="balanced"),
        )
        lr.fit(X_train, y_train)
        lr_metrics = eval_model("LogisticRegression", lr, X_test, y_test)

        joblib.dump(rf, os.path.join(MODEL_DIR, f"rf_{scenario}.joblib"))
        joblib.dump(lr, os.path.join(MODEL_DIR, f"lr_{scenario}.joblib"))

        importances = sorted(
            zip(feats, rf.feature_importances_.tolist()), key=lambda t: t[1], reverse=True
        )
        out["scenarios"][scenario] = {
            "n_features": len(feats),
            "features": feats,
            "RandomForest": rf_metrics,
            "LogisticRegression": lr_metrics,
            "rf_top_features": [{"feature": f, "importance": round(v, 5)} for f, v in importances[:12]],
        }
        print(f"[{scenario}] RF acc={rf_metrics['accuracy']} f1={rf_metrics['f1']} "
              f"| LR acc={lr_metrics['accuracy']} f1={lr_metrics['f1']}")
        print(classification_report(y_test, rf.predict(X_test), target_names=["legit", "phish"], digits=4))

    with open(os.path.join(REPORT_DIR, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("saved models + metrics")


if __name__ == "__main__":
    main()
