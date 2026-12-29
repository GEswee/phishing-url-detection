# -*- coding: utf-8 -*-
"""根据渲染后的 PDF 反查各级标题所在页码，写入 toc_pages.json。"""
import json
import os
import re

from pypdf import PdfReader

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = os.path.join(BASE, "reports", "钓鱼URL检测系统_实验报告.pdf")
OUT = os.path.join(BASE, "reports", "toc_pages.json")

TOC = [
    "1  引言",
    "2  数据采集与预处理",
    "3  特征工程",
    "4  模型构建与实验",
    "5  可解释性分析",
    "6  对抗样本测试",
    "7  系统实现",
    "8  总结与不足",
    "参考文献",
    "附录 A  项目文件结构",
]


def norm(s: str) -> str:
    return re.sub(r"\s+", "", s)


def main() -> None:
    reader = PdfReader(PDF)
    pages = {}
    for i, page in enumerate(reader.pages, start=1):
        if i <= 3:          # 封面 / 摘要 / 目录
            continue
        text = norm(page.extract_text() or "")
        for item in TOC:
            if item not in pages and norm(item) in text:
                pages[item] = i
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(pages, f, ensure_ascii=False, indent=2)
    print("pages:", pages)
    print("missing:", [t for t in TOC if t not in pages])


if __name__ == "__main__":
    main()
