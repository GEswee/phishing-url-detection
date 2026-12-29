# -*- coding: utf-8 -*-
"""URL 文本侧特征：18 维（域名结构 10 + 品牌词仿冒 8）。

训练、对抗测试、Flask 在线推理共用这一份实现，保证特征口径一致。
"""
import re

import tldextract
from urllib.parse import urlsplit

_TLD = tldextract.TLDExtract(suffix_list_urls=())

BRANDS = [
    "paypal", "amazon", "apple", "microsoft", "google", "facebook",
    "netflix", "instagram", "whatsapp", "dropbox", "linkedin", "adobe",
    "ebay", "dhl", "fedex", "usps", "steam", "alipay", "taobao",
    "icbc", "cmbchina", "jd", "qq", "wechat", "alibaba", "bank",
    "chase", "citi", "hsbc", "wellsfargo",
]

SUSPICIOUS_TLD = {
    "tk", "ml", "ga", "cf", "gq", "xyz", "top", "icu", "buzz",
    "click", "cam", "rest", "club", "vip", "work", "support", "live",
}

IPV4 = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def brand_features(url: str, host: str) -> dict:
    """8 个品牌词仿冒特征。host 为不含 scheme 的完整主机名。"""
    url_l = url.lower()
    dom = (host or "").lower().strip(".")
    parts = [p for p in dom.split(".") if p]
    tld = parts[-1] if parts else ""
    reg_label = parts[-2] if len(parts) >= 2 else (parts[0] if parts else "")
    sub = ".".join(parts[:-2]) if len(parts) > 2 else ""
    sp = urlsplit(url) if "://" in url else urlsplit("http://" + url)
    path = (sp.path or "") + ("?" + sp.query if sp.query else "")

    host_hit = any(b in dom for b in BRANDS)
    sub_hit = any(b in sub for b in BRANDS)
    path_hit = any(b in path.lower() for b in BRANDS)
    # 品牌词出现在注册域名主标签里，且不是品牌官方主域 -> 仿冒
    reg_hit = any(b in reg_label for b in BRANDS) and reg_label not in BRANDS
    hyphen_hit = ("-" in dom) and any(b in dom for b in BRANDS)
    lev = min(levenshtein(reg_label, b) for b in BRANDS) if reg_label else 10
    lev = min(lev, 10)
    puny = ("xn--" in dom) or any(ord(c) > 127 for c in url_l)

    return {
        "brand_in_host": int(host_hit),
        "brand_in_subdomain": int(sub_hit),
        "brand_in_path": int(path_hit),
        "brand_in_registered_domain": int(reg_hit),
        "hyphen_with_brand": int(hyphen_hit),
        "min_levenshtein_to_brand": lev,
        "has_punycode_or_nonascii": int(puny),
        "suspicious_tld": int(tld in SUSPICIOUS_TLD),
    }


def host_of(url: str) -> str:
    s = url.strip()
    if "://" not in s:
        s = "http://" + s
    return (urlsplit(s).hostname or "").lower()


def extract_url_features(url: str) -> dict:
    """18 维 URL 侧特征，Flask 与训练共用。"""
    url = url.strip()
    s = url if "://" in url else "http://" + url
    sp = urlsplit(s)
    host = (sp.hostname or "").lower()
    ext = _TLD(host)
    tld = ext.suffix or ""

    letters = sum(1 for c in url if c.isalpha())
    digits = sum(1 for c in url if c.isdigit())
    special = len(url) - letters - digits if len(url) else 0
    n = len(url)
    repeat = sum(1 for i in range(1, n) if url[i] == url[i - 1]) if n > 1 else 0
    continuation = 1.0 - (repeat / (n - 1)) if n > 1 else 1.0

    feats = {
        "URLLength": n,
        "DomainLength": len(host),
        "TLDLength": len(tld),
        "NoOfSubDomain": max(len([x for x in host.split(".") if x]) - 2, 0),
        "IsDomainIP": int(bool(IPV4.match(host))),
        "IsHTTPS": int(sp.scheme == "https"),
        "NoOfLettersInURL": letters,
        "NoOfDegitsInURL": digits,
        "SpacialCharRatioInURL": round(special / n, 4) if n else 0.0,
        "CharContinuationRate": round(continuation, 4),
    }
    feats.update(brand_features(url, host))
    return feats


URL_ONLY_FEATURES = [
    "URLLength", "DomainLength", "TLDLength", "NoOfSubDomain", "IsDomainIP",
    "IsHTTPS", "NoOfLettersInURL", "NoOfDegitsInURL", "SpacialCharRatioInURL",
    "CharContinuationRate", "brand_in_host", "brand_in_subdomain", "brand_in_path",
    "brand_in_registered_domain", "hyphen_with_brand", "min_levenshtein_to_brand",
    "has_punycode_or_nonascii", "suspicious_tld",
]

if __name__ == "__main__":
    for u in ["https://www.google.com", "http://paypal-secure-login.tk/verify?id=1", "http://192.168.1.1/admin"]:
        print(u[:50], extract_url_features(u))
