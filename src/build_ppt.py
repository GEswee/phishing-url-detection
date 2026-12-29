# -*- coding: utf-8 -*-
"""生成答辩 PPT。"""
import os

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(BASE, "reports", "figures")
OUT = os.path.join(BASE, "reports", "钓鱼URL检测系统_答辩.pptx")
OUT_QA = os.path.join(BASE, "reports", "钓鱼URL检测系统_答辩_含问答页.pptx")

INK = RGBColor(0x1B, 0x2A, 0x4A)
ACCENT = RGBColor(0x2F, 0x6F, 0xED)
GRAY = RGBColor(0x5A, 0x6B, 0x82)
LIGHT = RGBColor(0xE8, 0xEF, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "微软雅黑"

W, H = Inches(13.333), Inches(7.5)


def set_font(run, size=18, bold=False, color=INK, font=FONT):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font
    rPr = run._r.get_or_add_rPr()
    latin = rPr.find(qn("a:latin"))
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        ea = rPr.makeelement(qn("a:ea"), {})
        if latin is not None:
            latin.addnext(ea)
        else:
            rPr.append(ea)
    ea.set("typeface", font)


def textbox(slide, left, top, width, height, texts, size=18, color=INK, bold=False,
            align=PP_ALIGN.LEFT, line_spacing=1.35, space_after=8, anchor=None):
    """texts: list[str] 或 list[(str, dict)]"""
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    if anchor is not None:
        tf.vertical_anchor = anchor
    first = True
    for item in texts:
        opts = {}
        if isinstance(item, tuple):
            item, opts = item
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = opts.get("align", align)
        p.line_spacing = opts.get("line_spacing", line_spacing)
        p.space_after = Pt(opts.get("space_after", space_after))
        r = p.add_run()
        r.text = item
        set_font(r, size=opts.get("size", size), bold=opts.get("bold", bold),
                 color=opts.get("color", color))
    return box


def rect(slide, left, top, width, height, fill, line=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(0.75)
    shp.shadow.inherit = False
    return shp


def new_slide(prs, title, page):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, Inches(0), Inches(0), W, Inches(0.09), ACCENT)
    textbox(s, Inches(0.62), Inches(0.30), Inches(11.6), Inches(0.62), [title],
            size=25, bold=True, color=INK, space_after=0)
    rect(s, Inches(0.62), Inches(0.98), Inches(12.1), Inches(0.02), RGBColor(0xD6, 0xDF, 0xEC))
    textbox(s, Inches(0.62), Inches(7.0), Inches(9.0), Inches(0.3),
            ["基于多维度特征与可解释机器学习的钓鱼 URL 检测系统"], size=9, color=GRAY, space_after=0)
    textbox(s, Inches(11.9), Inches(7.0), Inches(0.9), Inches(0.3), [str(page)],
            size=9, color=GRAY, align=PP_ALIGN.RIGHT, space_after=0)
    return s


def add_image(slide, filename, left, top, max_w, max_h):
    path = filename if os.path.isabs(filename) else os.path.join(FIG, filename)
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(max_w / iw, max_h / ih)
    w, h = int(iw * scale), int(ih * scale)
    l = left + int((max_w - w) / 2)
    t = top + int((max_h - h) / 2)
    slide.shapes.add_picture(path, l, t, width=w, height=h)


def make_table(slide, rows, left, top, width, height, col_widths=None, size=12):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), left, top, width, height)
    table = shape.table
    if col_widths:
        total = sum(col_widths)
        for i, cw in enumerate(col_widths):
            table.columns[i].width = int(width * cw / total)
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = table.cell(r_i, c_i)
            cell.text = ""
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.04)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = 3  # middle
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(val)
            set_font(r, size=size, bold=(r_i == 0), color=(WHITE if r_i == 0 else INK))
            cell.fill.solid()
            cell.fill.fore_color.rgb = ACCENT if r_i == 0 else (
                LIGHT if r_i % 2 == 0 else WHITE)
    return table


RED_TAG = RGBColor(0xC0, 0x39, 0x2B)
RED_BG = RGBColor(0xFD, 0xE9, 0xE7)


def qa_tag(slide):
    rect(slide, Inches(10.35), Inches(0.32), Inches(2.4), Inches(0.34), RED_BG)
    textbox(slide, Inches(10.35), Inches(0.36), Inches(2.4), Inches(0.28),
            ["答辩自用 · 熟悉后删除"], size=9, color=RED_TAG, align=PP_ALIGN.CENTER, space_after=0)


def qa_slide(prs, title, page, items):
    s = new_slide(prs, title, page)
    qa_tag(s)
    top0 = Inches(1.16)
    h, gap = Inches(1.32), Inches(0.10)
    for i, (q, a) in enumerate(items):
        top = top0 + i * (h + gap)
        rect(s, Inches(0.62), top, Inches(12.1), h, LIGHT)
        textbox(s, Inches(0.84), top + Inches(0.07), Inches(11.6), Inches(0.36),
                ["Q  " + q], size=13, bold=True, color=ACCENT, space_after=0)
        textbox(s, Inches(0.84), top + Inches(0.45), Inches(11.6), Inches(0.78),
                [a], size=11.5, color=INK, line_spacing=1.18, space_after=0)
    return s


def qa_script_slide(prs, page):
    s = new_slide(prs, "口述稿与数字速记", page)
    qa_tag(s)
    rect(s, Inches(0.62), Inches(1.22), Inches(6.2), Inches(5.4), LIGHT)
    textbox(s, Inches(0.86), Inches(1.38), Inches(5.72), Inches(5.1), [
        ("开场 30 秒", {"size": 14, "bold": True, "color": ACCENT}),
        "各位老师好。我的题目是《基于多维度特征与可解释机器学习的钓鱼 URL 检测系统》。"
        "工作分五步：数据与分组切分、30 维特征、随机森林对比逻辑回归、SHAP 解释、三类对抗测试，"
        "最后用 Flask 做了可交互的检测页面。",
        ("结尾 20 秒", {"size": 14, "bold": True, "color": ACCENT}),
        "系统在按域名分组切分的条件下准确率 99.6%，并且能解释每一次判定；后续在毕设中做轻量化与浏览器端部署，把推理时间压到毫秒级。",
    ], size=11.5, color=INK, space_after=8, line_spacing=1.25)

    rect(s, Inches(7.0), Inches(1.22), Inches(5.72), Inches(5.4), LIGHT)
    textbox(s, Inches(7.24), Inches(1.38), Inches(5.28), Inches(5.1), [
        ("数字速记", {"size": 14, "bold": True, "color": ACCENT}),
        "10,000 样本（钓鱼 5,000 / 正常 5,000）",
        "6,998 / 3,002 训练 / 测试，域名重叠 0",
        "30 维 = 域名 10 + 品牌 8 + 页面 7 + 重定向 5",
        "99.60% / 99.47%（30 维 RF / LR）",
        "99.40% / 98.57%（18 维 RF / LR），差 0.83 个百分点",
        "SHAP Top5：外链数、页面描述、HTTPS、域名-标题匹配度、空链接数",
        "对抗：99.5% → 99.0%，增强后 100%，干净集 −0.07pt",
        "RF 300 棵树；在线模型约 11 MB",
        "拓展：RFE + 蒸馏 + 量化 → Manifest V3 插件本地推理",
    ], size=11, color=INK, space_after=6, line_spacing=1.2)
    return s


def add_qa_slides(prs) -> None:
    qa_slide(prs, "问答：数据与切分", 14, [
        ("为什么把 PhishTank 换成 PhiUSIIL？",
         "PhishTank 下载接口返回 403，需要账号 / APP_KEY；改用 UCI 967（23.5 万条，带页面内容字段，可复现）。Tranco 已下载备用。"),
        ("为什么要按域名分组切分？",
         "同一域名多条 URL 会同时进训练和测试，模型「记域名」而不是学规律，指标虚高；分组后域名交集为 0。"),
        ("标签是怎么统一的？",
         "原数据 1 = 正常、0 = 钓鱼，统一翻转为 y = 1 表示钓鱼，避免混淆矩阵方向反了。"),
        ("1 万条怎么采的？类别不平衡怎么办？",
         "钓鱼 / 正常各 5,000，seed = 42；训练时 class_weight = balanced_subsample。"),
    ])
    qa_slide(prs, "问答：特征与口径", 15, [
        ("30 维怎么来的？哪些是自研？",
         "域名结构 10 + 页面内容 7 + 行为重定向 5 来自数据集字段；品牌词仿冒 8 维为自研实现。"),
        ("品牌词仿冒怎么算？",
         "30 个品牌词，判断出现在主机 / 子域 / 路径 / 注册域主标签；另有连字符组合、最小编辑距离、Punycode、可疑 TLD。"),
        ("特征会不会泄漏标签？",
         "不含标签列；但页面特征是采集统计量，与站点质量强相关，存在采集偏差，已用分组切分缓解，仍需真实流量验证。"),
        ("为什么在线只用 18 维？",
         "页面内容与重定向要访问目标站点，实时性和安全都不允许（不抓恶意站）；URL 特征可即时计算，训练与推理同口径。"),
    ])
    qa_slide(prs, "问答：模型与指标", 16, [
        ("为什么选随机森林？",
         "特征多为计数 / 比例，非线性交互多；RF 不需标准化、能给特征重要性；18 维场景比逻辑回归高 0.83 个百分点。"),
        ("为什么不用深度学习？",
         "1 万条结构化特征，树模型够用且可解释；深度模型要更多数据、调参与解释成本都更高。"),
        ("99.6% 是不是虚高？",
         "PhiUSIIL 特征本身强，且是离线特征，不代表真实流量；已分组切分，但同分布假设仍强。"),
        ("训练测试怎么分？参数？",
         "7:3，测试 3,002 条；RF 300 棵树、class_weight = balanced_subsample；LR 标准化 + max_iter 2000。"),
    ])
    qa_slide(prs, "问答：可解释性", 17, [
        ("为什么用 SHAP 而不是 LIME？",
         "树模型 TreeExplainer 可精确、快速计算；SHAP 有可加性与一致性保证；LIME 采样结果不稳定。"),
        ("SHAP 为什么能给单样本解释？",
         "把一次预测拆成各特征贡献之和，取 Top6 就是「为什么判恶意」。"),
        ("特征重要性和 SHAP 的区别？",
         "重要性只给分数不给方向；SHAP 给方向与幅度，还能做单样本解释。"),
        ("哪些特征最关键？",
         "外链数量、页面描述、HTTPS、域名-标题匹配度、空链接数、URL 数字数。"),
    ])
    qa_slide(prs, "问答：对抗与鲁棒", 18, [
        ("三类对抗样本怎么构造？",
         "同形字符（西里尔字母替换域名拉丁字母）、bit.ly 短链、末尾追加 6 组 utm 参数。"),
        ("为什么短链检测率还是 100%？",
         "训练集里短链与钓鱼高度相关，模型学到的是数据偏差，不是真鲁棒；已写进报告局限。"),
        ("增强训练的代价？",
         "三类检测率回到 100%，干净测试集准确率下降 0.07 个百分点。"),
        ("还能怎么攻 / 怎么防？",
         "攻：域名抢注、重定向链、参数混淆；防：对抗训练、短链展开、集成模型与黑名单联动。"),
    ])
    qa_slide(prs, "问答：系统与工程", 19, [
        ("系统怎么跑？",
         "Flask 加载 rf_url.joblib；输入 URL → 18 维特征 → 概率 → SHAP Top6 → 风险分。"),
        ("推理性能？",
         "单条毫秒级；在线模型约 11 MB；未做并发压测，演示为单用户场景。"),
        ("阈值 0.5 / 0.8 怎么定？",
         "当前为经验值：0.5 可疑、0.8 高危；可按误报 / 漏报成本在 ROC 上做成本敏感选择。"),
        ("误报和漏报哪个更严重？",
         "漏报（放过钓鱼站）代价更高，所以更看召回率；30 维召回 99.55%，必要时可下调阈值换召回。"),
    ])
    qa_slide(prs, "问答：毕设拓展怎么讲", 20, [
        ("毕设和这个项目什么关系？",
         "这个项目是前期基础；毕设在此基础上拓展为「轻量化实时检测与边缘部署」，偏工程、好落地。"),
        ("要解决的研究问题？",
         "现有检测模型参数量大、推理慢，如何做到浏览器插件级别的实时检测？"),
        ("技术路线分四块？",
         "模型压缩（RFE + 蒸馏 + 量化）、轻量模型（决策树集合 / 极浅网络）、边缘部署（Manifest V3 + TensorFlow.js 或 ONNX Runtime）、性能评估（延迟 / 内存 / 准确率）。"),
        ("创新点怎么说？",
         "面向浏览器端部署的轻量化检测架构，在准确率可接受的前提下把推理时间压缩到毫秒级。"),
    ])
    qa_slide(prs, "问答：轻量化与边缘部署", 21, [
        ("为什么用特征选择 + 蒸馏，而不是直接剪枝？",
         "特征只有 30 维，RFE 砍特征成本最低；蒸馏让小模型模仿大模型的概率输出，更适合从随机森林迁到浅层网络。"),
        ("浏览器端能算 18 维特征吗？",
         "URL 长度、数字/特殊字符占比、品牌词匹配都是纯字符串统计，前端可直接算；页面内容与重定向仍依赖服务端。"),
        ("TensorFlow.js 还是 ONNX Runtime？",
         "TF.js 在插件里 JS 生态好、集成快；ONNX Runtime Web 对导出模型更通用，需实测包体积与启动耗时再定。"),
        ("「毫秒级」怎么衡量？",
         "以浏览器内单条 URL 推理耗时（含特征提取）为准，目标压到 100 ms 以内，并记录模型体积与内存峰值，与 11 MB 的在线 RF 对比。"),
    ])
    qa_script_slide(prs, 22)


def main() -> None:
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H

    # ---------------- 1 封面
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, Inches(0), Inches(0), Inches(0.16), H, ACCENT)
    rect(s, Inches(0.9), Inches(2.05), Inches(1.1), Inches(0.06), ACCENT)
    textbox(s, Inches(0.9), Inches(1.15), Inches(11.0), Inches(0.5),
            ["济南大学 · 网络空间安全专业"], size=16, color=GRAY, space_after=0)
    textbox(s, Inches(0.9), Inches(2.35), Inches(11.2), Inches(1.9),
            ["基于多维度特征与可解释机器学习的", "钓鱼 URL 检测系统"],
            size=38, bold=True, color=INK, line_spacing=1.25, space_after=2)
    textbox(s, Inches(0.9), Inches(4.55), Inches(11.0), Inches(0.5),
            ["—— 本科毕业设计答辩"], size=18, color=ACCENT, space_after=0)
    textbox(s, Inches(0.9), Inches(5.55), Inches(11.0), Inches(1.0),
            ["答辩人：【姓名】    学号：【学号】    指导教师：【指导教师】", "2026 年 12 月"],
            size=14, color=GRAY, line_spacing=1.5, space_after=0)

    # ---------------- 2 背景
    s = new_slide(prs, "研究背景与问题", 2)
    textbox(s, Inches(0.7), Inches(1.35), Inches(6.2), Inches(4.6), [
        ("钓鱼网站是覆盖面最广的 Web 攻击之一", {"size": 20, "bold": True}),
        "仿冒品牌域名与登录页，诱导用户提交账号、密码、支付信息",
        "黑名单滞后：新站点上线即生效，等收录往往已经有人中招",
        "机器学习可即时判断，但只给结论不够",
    ], size=16, color=INK, space_after=14)
    textbox(s, Inches(7.1), Inches(1.35), Inches(5.6), Inches(4.6), [
        ("本文要回答的三个问题", {"size": 18, "bold": True, "color": ACCENT}),
        "① 哪些特征真正能把钓鱼站点区分出来？",
        "② 按域名分组切分后，模型还能保持多少性能？",
        "③ 模型的判断依据能不能说清楚、能不能被扰动？",
    ], size=16, color=INK, space_after=14)

    rect(s, Inches(0.7), Inches(5.32), Inches(11.9), Inches(1.05), LIGHT)
    textbox(s, Inches(0.95), Inches(5.52), Inches(11.4), Inches(0.7), [
        "本文工作：30 维特征体系 → 随机森林 vs 逻辑回归 → SHAP 解释 → 对抗测试 → Flask 检测页面",
    ], size=16, color=INK, space_after=0)

    # ---------------- 3 技术路线
    s = new_slide(prs, "技术路线", 3)
    add_image(s, "fig_pipeline.png", Inches(0.55), Inches(1.25), Inches(12.2), Inches(5.3))

    # ---------------- 4 数据
    s = new_slide(prs, "数据采集与预处理", 4)
    textbox(s, Inches(0.7), Inches(1.3), Inches(6.6), Inches(4.6), [
        "数据源：PhiUSIIL Phishing URL Dataset（UCI 967），原始 235,795 条",
        "原计划用 PhishTank，其下载接口返回 403，改用 UCI 公开数据集",
        "采样：钓鱼 5,000 + 正常 5,000，随机种子固定为 42",
        "切分：按 Domain 分组（GroupShuffleSplit），测试集 30%",
        "标签翻转：原数据 label 1=正常、0=钓鱼，统一为 y=1 表示钓鱼",
    ], size=17, color=INK, space_after=16)
    for i, (num, lab) in enumerate([("10,000", "样本总数"), ("0", "训练/测试域名重叠"), ("30", "特征维度")]):
        left = Inches(7.35)
        top = Inches(1.35 + i * 1.55)
        rect(s, left, top, Inches(5.1), Inches(1.25), LIGHT)
        textbox(s, left + Inches(0.25), top + Inches(0.16), Inches(2.2), Inches(0.8),
                [num], size=34, bold=True, color=ACCENT, space_after=0)
        textbox(s, left + Inches(2.4), top + Inches(0.32), Inches(2.6), Inches(0.7),
                [lab], size=14, color=GRAY, space_after=0)

    # ---------------- 5 特征
    s = new_slide(prs, "30 维特征体系", 5)
    boxes = [
        ("域名结构", "10 维", "URL 长度、域名长度、子域名层级、是否 IP、HTTPS、数字与特殊字符占比"),
        ("品牌词仿冒", "8 维", "品牌词位置、连字符组合、最小编辑距离、Punycode / 非 ASCII、可疑 TLD"),
        ("页面内容", "7 维", "标题、域名-标题匹配度、Favicon、页面描述、弹窗、表单、密码框"),
        ("行为重定向", "5 维", "重定向次数、自跳转、响应式、外链引用、空链接"),
    ]
    for i, (name, cnt, desc) in enumerate(boxes):
        left = Inches(0.7 + i * 3.12)
        rect(s, left, Inches(1.45), Inches(2.9), Inches(0.95), ACCENT)
        textbox(s, left, Inches(1.55), Inches(2.9), Inches(0.4), [name], size=16, bold=True,
                color=WHITE, align=PP_ALIGN.CENTER, space_after=0)
        textbox(s, left, Inches(1.95), Inches(2.9), Inches(0.4), [cnt], size=14,
                color=RGBColor(0xD8, 0xE4, 0xFF), align=PP_ALIGN.CENTER, space_after=0)
        rect(s, left, Inches(2.4), Inches(2.9), Inches(2.5), LIGHT)
        textbox(s, left + Inches(0.18), Inches(2.55), Inches(2.55), Inches(2.2), [desc],
                size=13, color=INK, line_spacing=1.4)
    textbox(s, Inches(0.7), Inches(5.35), Inches(12.0), Inches(1.0), [
        "品牌仿冒 8 维为自研实现：品牌词出现位置（主机 / 子域 / 路径 / 注册域）、连字符组合、与品牌的最小编辑距离、Punycode 与同形字符检测、可疑顶级域",
    ], size=15, color=INK)

    # ---------------- 6 模型结果
    s = new_slide(prs, "模型构建与结果", 6)
    make_table(s, [
        ["特征集", "模型", "准确率", "召回率", "F1"],
        ["30 维全量", "随机森林", "0.9960", "0.9955", "0.9961"],
        ["30 维全量", "逻辑回归", "0.9947", "0.9942", "0.9948"],
        ["18 维 URL", "随机森林", "0.9940", "0.9935", "0.9942"],
        ["18 维 URL", "逻辑回归", "0.9857", "0.9805", "0.9860"],
    ], Inches(0.7), Inches(1.35), Inches(6.1), Inches(2.3),
        col_widths=[1.5, 1.4, 1.1, 1.1, 1.0], size=13)
    textbox(s, Inches(0.7), Inches(4.0), Inches(6.2), Inches(2.4), [
        "随机森林 300 棵树，逻辑回归为基线，切分与特征完全相同",
        "30 维下差距 < 1 个百分点；18 维在线场景差距扩大到 0.83 个百分点",
        "选择随机森林作为在线场景主模型",
    ], size=15, color=INK, space_after=12)
    add_image(s, "fig_model_compare.png", Inches(7.0), Inches(1.3), Inches(5.7), Inches(5.0))

    # ---------------- 7 SHAP 全局
    s = new_slide(prs, "可解释性：SHAP 全局解释", 7)
    add_image(s, "shap_beeswarm.png", Inches(0.6), Inches(1.25), Inches(7.4), Inches(5.4))
    textbox(s, Inches(8.3), Inches(1.5), Inches(4.5), Inches(5.0), [
        ("1000 条测试样本的 SHAP 汇总", {"size": 17, "bold": True, "color": ACCENT}),
        "外链数量少、页面描述缺失、HTTPS 异常 → 推向钓鱼",
        "域名-标题匹配度高、有效链接多 → 拉回正常",
        "SHAP 给出方向与幅度，而不仅是重要性分数",
    ], size=15, color=INK, space_after=16)

    # ---------------- 8 SHAP 单样本
    s = new_slide(prs, "可解释性：单样本「为什么判恶意」", 8)
    add_image(s, "fig_shap_local.png", Inches(0.6), Inches(1.3), Inches(7.6), Inches(5.2))
    textbox(s, Inches(8.5), Inches(1.5), Inches(4.3), Inches(5.0), [
        ("一次预测拆成特征贡献", {"size": 17, "bold": True, "color": ACCENT}),
        "红色 = 推高钓鱼概率，绿色 = 降低",
        "外链少、无页面描述、域名与标题不匹配共同推高概率",
        "HTTPS 出现负向贡献，但不足以改变结论",
    ], size=15, color=INK, space_after=16)

    # ---------------- 9 对抗
    s = new_slide(prs, "对抗测试与鲁棒性", 9)
    add_image(s, "fig_adversarial.png", Inches(0.6), Inches(1.3), Inches(7.4), Inches(4.9))
    textbox(s, Inches(8.4), Inches(1.5), Inches(4.4), Inches(5.2), [
        ("400 条钓鱼样本，三类扰动", {"size": 17, "bold": True, "color": ACCENT}),
        "同形字符：99.5% → 99.0%",
        "短链 / 参数填充：未下降",
        "增强训练后三类均回到 100%，干净集 −0.07 个百分点",
        "短链是 URL 层的结构性盲区",
    ], size=15, color=INK, space_after=12)

    # ---------------- 10 系统
    s = new_slide(prs, "系统实现", 10)
    textbox(s, Inches(0.7), Inches(1.3), Inches(6.15), Inches(4.8), [
        "Flask 后端 + 原生 HTML/CSS 前端，单页交互",
        "输入 URL → 提取 18 维 URL 特征 → 随机森林概率 → TreeExplainer 计算单样本 SHAP",
        "输出：风险分（0–100）、三档判定、Top6 命中特征、18 维特征明细",
        "训练与推理共用 src/url_features.py，特征口径一致",
    ], size=16, color=INK, space_after=16)
    for i, (url, score, level) in enumerate([
        ("http://paypal-secure-login.tk/verify?id=1", "100.0", "高危"),
        ("https://www.google.com", "4.7", "安全"),
    ]):
        top = Inches(1.5 + i * 2.3)
        rect(s, Inches(7.2), top, Inches(5.3), Inches(1.9), LIGHT)
        textbox(s, Inches(7.45), top + Inches(0.18), Inches(4.9), Inches(0.5), [url],
                size=12, color=GRAY, space_after=0)
        textbox(s, Inches(7.45), top + Inches(0.72), Inches(2.2), Inches(0.9), [score],
                size=36, bold=True, color=ACCENT, space_after=0)
        textbox(s, Inches(9.7), top + Inches(0.95), Inches(2.2), Inches(0.6), [level],
                size=18, bold=True, color=INK, space_after=0)

    # ---------------- 11 毕设拓展
    s = new_slide(prs, "毕设拓展：轻量化实时检测与边缘部署", 11)
    rect(s, Inches(0.62), Inches(1.26), Inches(12.1), Inches(0.9), LIGHT)
    textbox(s, Inches(0.9), Inches(1.38), Inches(11.5), Inches(0.7),
            ["研究问题：现有检测模型参数量大、推理慢，如何做到浏览器插件级别的实时检测？"],
            size=16, bold=True, color=INK, space_after=0)

    cards = [
        ("模型压缩", ["RFE 递归特征消除", "知识蒸馏：大模型教小模型", "量化：压缩参数与体积"]),
        ("轻量模型", ["决策树集合", "极浅神经网络", "参数量与层数受控"]),
        ("边缘部署", ["浏览器插件 Manifest V3", "本地推理：TensorFlow.js", "或 ONNX Runtime"]),
        ("性能评估", ["推理延迟", "内存占用", "准确率三者权衡"]),
    ]
    for i, (title, lines) in enumerate(cards):
        left = Inches(0.62 + i * 3.09)
        rect(s, left, Inches(2.36), Inches(2.85), Inches(2.55), LIGHT)
        textbox(s, left + Inches(0.18), Inches(2.5), Inches(2.5), Inches(0.42),
                [title], size=14, bold=True, color=ACCENT, space_after=0)
        textbox(s, left + Inches(0.18), Inches(2.98), Inches(2.52), Inches(1.8),
                lines, size=12, color=INK, space_after=4, line_spacing=1.25)

    rect(s, Inches(0.62), Inches(5.12), Inches(12.1), Inches(1.0), RGBColor(0xEA, 0xF2, 0xFF))
    textbox(s, Inches(0.9), Inches(5.22), Inches(11.5), Inches(0.82), [
        "创新点：提出面向浏览器端部署的轻量化检测架构，在准确率可接受的前提下将推理时间压缩到毫秒级",
    ], size=14, color=INK, space_after=0)

    # ---------------- 12 总结
    s = new_slide(prs, "总结与不足", 12)
    textbox(s, Inches(0.7), Inches(1.3), Inches(6.0), Inches(4.0), [
        ("结论", {"size": 19, "bold": True, "color": ACCENT}),
        "30 维特征下随机森林准确率 99.60%、召回率 99.55%",
        "18 维在线场景 99.40%，较逻辑回归基线优势更明显",
        "SHAP 给出可读的判定依据；对抗样本可探测并修复薄弱点",
    ], size=16, color=INK, space_after=14)
    textbox(s, Inches(7.0), Inches(1.3), Inches(5.7), Inches(4.0), [
        ("不足与改进", {"size": 19, "bold": True, "color": ACCENT}),
        "数据源更换为 PhiUSIIL，指标偏乐观，需真实流量评测",
        "在线版未用页面内容特征，短链存在盲区",
        "对抗只覆盖三类，后续可加入域名抢注、重定向链",
    ], size=16, color=INK, space_after=14)
    rect(s, Inches(0.7), Inches(5.6), Inches(11.9), Inches(0.95), LIGHT)
    textbox(s, Inches(0.95), Inches(5.78), Inches(11.4), Inches(0.6), [
        "下一步：真实流量评测  ·  短链展开后再检测  ·  扩充对抗类型并做对抗训练",
    ], size=15, color=INK, space_after=0)

    # ---------------- 12 谢谢
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, Inches(0), Inches(0), W, Inches(0.09), ACCENT)
    textbox(s, Inches(0), Inches(2.6), W, Inches(1.2), ["感谢各位老师"], size=40, bold=True,
            color=INK, align=PP_ALIGN.CENTER, space_after=0)
    textbox(s, Inches(0), Inches(3.9), W, Inches(0.6), ["请批评指正"], size=20, color=GRAY,
            align=PP_ALIGN.CENTER, space_after=0)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    prs.save(OUT)
    print("saved", OUT)
    add_qa_slides(prs)
    prs.save(OUT_QA)
    print("saved", OUT_QA)


if __name__ == "__main__":
    main()
