# -*- coding: utf-8 -*-
"""阶段 5：对抗样本测试（同形字符 / 短链 / 参数填充）+ 鲁棒性优化。

流程：
  1. 在测试集钓鱼样本上构造三类对抗变体，测检测率下降幅度
  2. 用对抗样本增强训练集重训，对比鲁棒性提升
"""
import base64
import hashlib
import json
import os
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupShuffleSplit
from urllib.parse import urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from url_features import URL_ONLY_FEATURES, extract_url_features  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(BASE, "data", "processed", "dataset_url.csv")
MODEL = os.path.join(BASE, "models", "rf_url.joblib")
MODEL_DIR = os.path.join(BASE, "models")
REPORT_DIR = os.path.join(BASE, "reports")
SEED = 42
N_SAMPLE = 400

HOMO = {"a": "а", "e": "е", "o": "о", "p": "р", "c": "с", "x": "х", "i": "і", "y": "у"}


def to_homoglyph(url: str) -> str:
    sp = urlsplit(url if "://" in url else "http://" + url)
    host = sp.hostname or ""
    swapped = "".join(HOMO.get(ch, ch) for ch in host)
    if swapped == host:
        return url
    netloc = swapped + (f":{sp.port}" if sp.port else "")
    return f"{sp.scheme}://{netloc}{sp.path or ''}" + (f"?{sp.query}" if sp.query else "")


def to_shortener(url: str) -> str:
    h = hashlib.md5(url.encode()).hexdigest()[:7]
    return "https://bit.ly/" + h


def to_padding(url: str) -> str:
    sep = "&" if "?" in url else "?"
    n = 6
    params = "&".join(f"utm_{i}=x{i}abcd" for i in range(n))
    return f"{url}{sep}{params}"


ATTACKS = {
    "homoglyph": to_homoglyph,
    "shortener": to_shortener,
    "padding": to_padding,
}


def main() -> None:
    os.makedirs(MODEL_DIR, exist_ok=True)
    os.makedirs(REPORT_DIR, exist_ok=True)

    df = pd.read_csv(CSV)
    y = df["y"].astype(int)
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.3, random_state=SEED)
    train_idx, test_idx = next(splitter.split(df[URL_ONLY_FEATURES], y, df["Domain"]))

    model = joblib.load(MODEL)

    test_phish = df.iloc[test_idx]
    test_phish = test_phish[test_phish["y"] == 1].sample(n=N_SAMPLE, random_state=SEED)
    urls = test_phish["URL"].tolist()

    def detect(url_list, mdl):
        X = pd.DataFrame([extract_url_features(u) for u in url_list])[URL_ONLY_FEATURES]
        return float((mdl.predict(X) == 1).mean())

    base_rate = detect(urls, model)
    rows = [{"attack": "无（原始钓鱼样本）", "detect_rate": round(base_rate, 4)}]
    attacked_matrix = {}
    for name, fn in ATTACKS.items():
        adv_urls = [fn(u) for u in urls]
        rate = detect(adv_urls, model)
        rows.append({"attack": name, "detect_rate": round(rate, 4)})
        attacked_matrix[name] = rate

    # ---- 鲁棒性优化：把 homoglyph / padding 变体加入训练集
    train_phish = df.iloc[train_idx]
    train_phish = train_phish[train_phish["y"] == 1].sample(n=1500, random_state=SEED)
    aug_rows = []

    def feats_of(u):
        f = extract_url_features(u)
        return [f[c] for c in URL_ONLY_FEATURES]

    base_X = df[URL_ONLY_FEATURES].iloc[train_idx].values
    base_y = y.iloc[train_idx].values
    for u in train_phish["URL"]:
        for name in ("homoglyph", "padding"):
            v = ATTACKS[name](u)
            aug_rows.append(feats_of(v) + [1])

    X_aug = np.vstack([base_X, np.array([r[:-1] for r in aug_rows], dtype=float)])
    y_aug = np.concatenate([base_y, np.array([r[-1] for r in aug_rows])])

    rf_adv = RandomForestClassifier(n_estimators=300, n_jobs=-1, random_state=SEED,
                                   class_weight="balanced_subsample")
    rf_adv.fit(X_aug, y_aug)
    joblib.dump(rf_adv, os.path.join(MODEL_DIR, "rf_url_adv.joblib"))

    hard_rows = []
    for name, fn in ATTACKS.items():
        adv_urls = [fn(u) for u in urls]
        hard_rows.append({"attack": name, "detect_rate": round(detect(adv_urls, rf_adv), 4)})

    # 干净测试集上的代价
    X_clean = df[URL_ONLY_FEATURES].iloc[test_idx]
    clean_acc_adv = float((rf_adv.predict(X_clean) == y.iloc[test_idx]).mean())
    clean_acc_base = float((model.predict(X_clean) == y.iloc[test_idx]).mean())

    result = {
        "n_test_phish": N_SAMPLE,
        "baseline_detect": rows,
        "after_augmentation": hard_rows,
        "clean_test_accuracy": {
            "original_model": round(clean_acc_base, 4),
            "adversarial_trained": round(clean_acc_adv, 4),
        },
        "note": "短链攻击在 URL 层面无可见特征，属于结构性盲区；增强训练主要改善同形字符与参数填充。",
    }
    with open(os.path.join(REPORT_DIR, "adversarial.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print("baseline:", rows)
    print("after aug:", hard_rows)
    print("clean acc:", result["clean_test_accuracy"])


if __name__ == "__main__":
    main()
