# -*- coding: utf-8 -*-
"""阶段 6：Flask 后端 —— 输入 URL，输出风险分 + 命中特征列表（SHAP 解释）。"""
import os
import sys

import joblib
import numpy as np
import pandas as pd
import shap
from flask import Flask, render_template, request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from url_features import URL_ONLY_FEATURES, extract_url_features  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.path.join(BASE, "models", "rf_url.joblib")

app = Flask(__name__)
RF = joblib.load(MODEL)
EXPLAINER = shap.TreeExplainer(RF)

FEATURE_LABELS = {
    "URLLength": "URL 长度",
    "DomainLength": "域名长度",
    "TLDLength": "顶级域名长度",
    "NoOfSubDomain": "子域名层级",
    "IsDomainIP": "域名是否为 IP",
    "IsHTTPS": "是否使用 HTTPS",
    "NoOfLettersInURL": "URL 字母数",
    "NoOfDegitsInURL": "URL 数字数",
    "SpacialCharRatioInURL": "特殊字符占比",
    "CharContinuationRate": "字符连续率",
    "brand_in_host": "主机名含品牌词",
    "brand_in_subdomain": "子域名含品牌词",
    "brand_in_path": "路径含品牌词",
    "brand_in_registered_domain": "注册域名疑似仿冒品牌",
    "hyphen_with_brand": "连字符 + 品牌词",
    "min_levenshtein_to_brand": "与品牌词的最小编辑距离",
    "has_punycode_or_nonascii": "Punycode / 非 ASCII 字符",
    "suspicious_tld": "可疑顶级域名",
}


def analyze(url: str):
    feats = extract_url_features(url)
    x = pd.DataFrame([[feats[c] for c in URL_ONLY_FEATURES]], columns=URL_ONLY_FEATURES)
    prob = float(RF.predict_proba(x)[0, 1])
    sv = EXPLAINER.shap_values(x)
    if isinstance(sv, list):
        sv = sv[1]
    sv = np.asarray(sv)
    if sv.ndim == 3:
        sv = sv[:, :, 1]
    sv = sv[0]

    order = np.argsort(np.abs(sv))[::-1][:6]
    top = []
    for i in order:
        name = URL_ONLY_FEATURES[i]
        top.append({
            "feature": name,
            "label": FEATURE_LABELS.get(name, name),
            "value": feats[name],
            "shap": round(float(sv[i]), 4),
            "direction": "增加风险" if sv[i] > 0 else "降低风险",
            "bar": min(abs(float(sv[i])) * 100, 100),
        })

    if prob >= 0.8:
        level, color = "高危", "#d32f2f"
    elif prob >= 0.5:
        level, color = "可疑", "#f9a825"
    else:
        level, color = "安全", "#2e7d32"

    return {
        "url": url,
        "prob": round(prob, 4),
        "score": round(prob * 100, 1),
        "level": level,
        "color": color,
        "top": top,
        "features": feats,
    }


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    if request.method == "POST":
        url = (request.form.get("url") or "").strip()
        if url:
            result = analyze(url)
    return render_template("index.html", result=result)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
