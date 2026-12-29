# -*- coding: utf-8 -*-
"""下载并解压仓库需要的数据集（PhiUSIIL / Tranco / UCI 327）。"""
import os
import zipfile

import requests

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "data", "raw")

SOURCES = {
    "phiusiil.zip": "https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip",
    "tranco.zip": "https://tranco-list.eu/top-1m.csv.zip",
    "uci327.zip": "https://archive.ics.uci.edu/static/public/327/phishing+websites.zip",
}


def download(name: str, url: str) -> str:
    os.makedirs(RAW, exist_ok=True)
    out = os.path.join(RAW, name)
    if os.path.exists(out) and os.path.getsize(out) > 1024:
        print("skip", name)
        return out
    print("downloading", name)
    resp = requests.get(url, timeout=300, stream=True)
    resp.raise_for_status()
    with open(out, "wb") as f:
        for chunk in resp.iter_content(1024 * 256):
            f.write(chunk)
    print("  saved", round(os.path.getsize(out) / 1e6, 1), "MB")
    return out


def main() -> None:
    for name, url in SOURCES.items():
        path = download(name, url)
        target = os.path.join(RAW, os.path.splitext(name)[0])
        if not os.path.isdir(target):
            with zipfile.ZipFile(path) as zf:
                zf.extractall(target)
        print("  extracted ->", target)


if __name__ == "__main__":
    main()
