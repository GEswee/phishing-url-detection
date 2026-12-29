# -*- coding: utf-8 -*-
"""阶段 1-2：采样 1 万条数据 + 30 维特征工程。

数据来源：PhiUSIIL Phishing URL Dataset (UCI 967)
  label: 1 = 正常站点, 0 = 钓鱼站点（本脚本统一翻转为 y: 1 = 钓鱼）
特征：4 个维度共 30 维
  域名结构 10 + 品牌词仿冒 8 + 页面内容 7 + 行为重定向 5
"""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from url_features import SUSPICIOUS_TLD, brand_features, host_of  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "data", "raw", "phiusiil", "PhiUSIIL_Phishing_URL_Dataset.csv")
OUT_DIR = os.path.join(BASE, "data", "processed")
OUT_CSV = os.path.join(OUT_DIR, "dataset.csv")
OUT_META = os.path.join(OUT_DIR, "feature_meta.json")

SEED = 42
N_PER_CLASS = 5000

FEATURES = {
    "域名结构": [
        "URLLength", "DomainLength", "TLDLength", "NoOfSubDomain",
        "IsDomainIP", "IsHTTPS", "NoOfLettersInURL", "NoOfDegitsInURL",
        "SpacialCharRatioInURL", "CharContinuationRate",
    ],
    "品牌词仿冒": [
        "brand_in_host", "brand_in_subdomain", "brand_in_path",
        "brand_in_registered_domain", "hyphen_with_brand",
        "min_levenshtein_to_brand", "has_punycode_or_nonascii",
        "suspicious_tld",
    ],
    "页面内容": [
        "HasTitle", "DomainTitleMatchScore", "HasFavicon", "HasDescription",
        "NoOfPopup", "HasExternalFormSubmit", "HasPasswordField",
    ],
    "行为重定向": [
        "NoOfURLRedirect", "NoOfSelfRedirect", "IsResponsive",
        "NoOfExternalRef", "NoOfEmptyRef",
    ],
}
FEATURE_ORDER = [f for dim in FEATURES.values() for f in dim]


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    df = pd.read_csv(RAW)
    print("raw rows:", len(df), "phish(label=0):", (df["label"] == 0).sum())

    phish = df[df["label"] == 0].sample(n=N_PER_CLASS, random_state=SEED)
    legit = df[df["label"] == 1].sample(n=N_PER_CLASS, random_state=SEED)
    d = (pd.concat([phish, legit], ignore_index=True)
           .sample(frac=1, random_state=SEED).reset_index(drop=True))

    rows = [brand_features(u, host_of(u)) for u in d["URL"]]
    brand_df = pd.DataFrame(rows)

    out = d[["URL", "Domain", "label"]].copy()
    out["y"] = (out["label"] == 0).astype(int)  # 1 = 钓鱼
    for c in FEATURE_ORDER:
        out[c] = brand_df[c].values if c in brand_df.columns else d[c].values

    out = out[FEATURE_ORDER + ["y", "URL", "Domain"]]
    out.to_csv(OUT_CSV, index=False)

    meta = {
        "dataset": "PhiUSIIL Phishing URL Dataset (UCI 967)",
        "label_convention": "y=1 钓鱼 / y=0 正常（原数据 label 1=正常已翻转）",
        "n_samples": int(len(out)),
        "n_phish": int((out["y"] == 1).sum()),
        "n_legit": int((out["y"] == 0).sum()),
        "n_features": len(FEATURE_ORDER),
        "dimensions": {k: len(v) for k, v in FEATURES.items()},
        "features": FEATURES,
        "split": "按 Domain 分组切分，测试集 30%",
    }
    with open(OUT_META, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    print("saved:", OUT_CSV)
    print("shape:", out.shape, "phish:", int(out["y"].sum()), "legit:", int((out["y"] == 0).sum()))
    print("nan:", int(out[FEATURE_ORDER].isna().sum().sum()))


if __name__ == "__main__":
    main()
