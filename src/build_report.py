# -*- coding: utf-8 -*-
"""生成实验报告 DOCX。"""
import json
import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(BASE, "reports", "figures")
OUT = os.path.join(BASE, "reports", "钓鱼URL检测系统_实验报告.docx")

SONG = "宋体"
HEI = "黑体"
INK = RGBColor(0x1A, 0x1A, 0x1A)
ACCENT = RGBColor(0x1F, 0x3F, 0x7A)


def style_run(run, font=SONG, size=10.5, bold=False, color=INK):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is not None:
        rFonts.set(qn("w:eastAsia"), font)


def body(doc, text, indent=True, after=4, size=10.5, spacing=1.5):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(after)
    pf.line_spacing = spacing
    if indent:
        pf.first_line_indent = Pt(size * 2)
    r = p.add_run(text)
    style_run(r, size=size)
    return p


def h1(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(14)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.4
    pf.keep_with_next = True
    r = p.add_run(text)
    style_run(r, font=HEI, size=15, bold=True, color=ACCENT)
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(8)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.4
    pf.keep_with_next = True
    r = p.add_run(text)
    style_run(r, font=HEI, size=12, bold=True, color=INK)
    return p


def set_cell(cell, text, bold=False, size=9, align=WD_ALIGN_PARAGRAPH.CENTER):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.1
    r = p.add_run(str(text))
    style_run(r, font=(HEI if bold else SONG), size=size, bold=bold)


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def table(doc, caption, rows, widths=None, header_rows=1):
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(8)
    cap.paragraph_format.space_after = Pt(2)
    cap.paragraph_format.keep_with_next = True
    r = cap.add_run(caption)
    style_run(r, font=HEI, size=9.5, bold=True)

    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    t.allow_autofit = False
    if widths:
        for col, w in zip(t.columns, widths):
            col.width = Cm(w)
    for i, row in enumerate(rows):
        tr = t.rows[i]._tr
        trPr = tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if i < header_rows:
            trPr.append(OxmlElement("w:tblHeader"))
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            if widths:
                cell.width = Cm(widths[j])
            set_cell(cell, val, bold=(i < header_rows))
            if i < header_rows:
                shade(cell, "DCE6F4")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def figure(doc, caption, filename, width=15.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(os.path.join(FIG, filename), width=Cm(width))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)
    r = cap.add_run(caption)
    style_run(r, font=HEI, size=9.5, bold=True)


def add_footer_page_number(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run._r.addnext(fld)
    style_run(run, size=9, color=RGBColor(0x66, 0x66, 0x66))


def build():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin = sec.bottom_margin = Cm(2.5)
    sec.left_margin = sec.right_margin = Cm(3.0)

    normal = doc.styles["Normal"]
    normal.font.name = SONG
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)

    # ---------------- 封面
    for _ in range(3):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("济 南 大 学")
    style_run(r, font=HEI, size=20, bold=True, color=RGBColor(0x1F, 0x3F, 0x7A))

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    r = p.add_run("本科实验报告")
    style_run(r, font=HEI, size=14, color=RGBColor(0x44, 0x44, 0x44))

    for _ in range(2):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("基于多维度特征与可解释机器学习的\n钓鱼 URL 检测系统")
    style_run(r, font=HEI, size=24, bold=True)

    for _ in range(3):
        doc.add_paragraph()

    info = [
        ("姓    名", "【姓名】"),
        ("学    号", "【学号】"),
        ("专    业", "网络空间安全"),
        ("指导教师", "【指导教师】"),
        ("完成日期", "2026 年 12 月"),
    ]
    t = doc.add_table(rows=len(info), cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, (k, v) in enumerate(info):
        c0, c1 = t.cell(i, 0), t.cell(i, 1)
        c0.width, c1.width = Cm(4.0), Cm(7.0)
        set_cell(c0, k, size=12, align=WD_ALIGN_PARAGRAPH.RIGHT)
        set_cell(c1, v, size=12, align=WD_ALIGN_PARAGRAPH.LEFT)

    doc.add_page_break()

    # ---------------- 摘要
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    r = p.add_run("摘  要")
    style_run(r, font=HEI, size=16, bold=True)

    body(doc,
         "钓鱼网站是目前最普遍的 Web 攻击载体之一。本文设计并实现了一个基于多维度特征与可解释机器学习的钓鱼 URL 检测系统。"
         "系统以 UCI 公开的 PhiUSIIL 数据集为数据源，采样 1 万条标注样本，按域名分组切分训练集与测试集，避免同一域名同时出现在两侧。"
         "在特征层，构建了覆盖域名结构、品牌词仿冒、页面内容与行为重定向四个维度的 30 维特征，其中品牌词仿冒维度由本文自定义实现，"
         "包含品牌词位置、连字符组合、与品牌词的最小编辑距离、Punycode 与非 ASCII 字符检测等 8 项。"
         "在模型层，以随机森林为主模型、逻辑回归为基线进行对比。实验表明，30 维特征下随机森林准确率达到 99.60%、召回率 99.55%，"
         "优于逻辑回归基线的 99.47%；在仅使用 18 维 URL 侧特征的在线场景下，随机森林准确率 99.40%，与基线（98.57%）的差距更明显。"
         "可解释性方面，引入 SHAP 对 1000 条样本进行解释，识别出外链数量、页面描述、HTTPS、域名与标题匹配度等关键判别特征，"
         "并支持对单条 URL 输出「为什么判定为钓鱼」的逐特征贡献。对抗测试构造了同形字符、URL 缩短与参数填充三类样本，"
         "同形字符攻击使检测率由 99.5% 降至 99.0%，其余两类未造成下降；将对抗样本加入训练集后，三类攻击的检测率均恢复至 100%，"
         "干净测试集准确率仅下降 0.07 个百分点。最后，使用 Flask 与原生 HTML/CSS 实现了在线检测页面，输入 URL 即可返回风险评分与命中特征。"
         )
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    r = p.add_run("关键词：")
    style_run(r, font=HEI, size=10.5, bold=True)
    r = p.add_run("钓鱼 URL 检测；特征工程；随机森林；SHAP；对抗样本")
    style_run(r, size=10.5)

    doc.add_page_break()

    # ---------------- 目录
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("目  录")
    style_run(r, font=HEI, size=16, bold=True)

    toc = [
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
    toc_pages = {}
    toc_json = os.path.join(BASE, "reports", "toc_pages.json")
    if os.path.exists(toc_json):
        toc_pages = json.load(open(toc_json, encoding="utf-8"))
    for item in toc:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.tab_stops.add_tab_stop(
            Cm(15.0), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        r = p.add_run(item + "\t" + str(toc_pages.get(item, "")))
        style_run(r, size=11)

    doc.add_page_break()

    # ---------------- 1 引言
    h1(doc, "1  引言")
    body(doc,
         "钓鱼网站通过仿冒品牌域名、伪造登录页面诱导用户输入账号密码与支付信息，是黑产链条中成本最低、覆盖最广的攻击形式之一。"
         "传统黑名单依赖人工审核与事后收录，存在明显滞后；而基于机器学习的检测可以在 URL 出现时即时给出判断，"
         "弥补黑名单在时效性上的不足。")
    body(doc,
         "现有工作大多只报告准确率，模型给出结论却说不清依据。对安全运营人员而言，「为什么判为钓鱼」与「判得准不准」同样重要："
         "可解释性既能辅助复核，也有助于发现模型对某些特征的过度依赖。本文因此把可解释性与对抗鲁棒性作为系统的一等能力。")

    h2(doc, "1.1  研究目标")
    body(doc, "（1）构建覆盖域名结构、品牌词仿冒、页面内容、行为重定向四个维度的特征体系；")
    body(doc, "（2）以随机森林为主模型、逻辑回归为基线，在按域名分组切分的严格条件下评估性能；")
    body(doc, "（3）使用 SHAP 提供全局与单样本两级解释；")
    body(doc, "（4）构造对抗样本检验鲁棒性，并通过样本增强尝试改进；")
    body(doc, "（5）实现可交互的检测页面，使上述能力可被直接使用。")

    h2(doc, "1.2  主要工作")
    body(doc,
         "本文完成了从数据、特征、模型、解释、对抗到系统落地的完整链路：统一了训练与在线推理的特征口径，"
         "使离线训练的模型可以直接用于 18 维实时检测；对三类对抗扰动做了量化测试并比较了增强训练前后的差异；"
         "最终以 Flask + 原生前端的轻量方案实现检测页面，输入 URL 即返回风险分与主要贡献特征。")

    # ---------------- 2 数据
    h1(doc, "2  数据采集与预处理")
    h2(doc, "2.1  数据源")
    body(doc,
         "原计划使用 PhishTank 作为恶意 URL 来源、Tranco 作为正常域名来源。实际执行时 PhishTank 的数据下载接口返回 403，"
         "无法直接获取，因此改用 UCI 机器学习仓库公开的 PhiUSIIL 数据集（数据集编号 967）。该数据集包含 235,795 条已标注 URL，"
         "并附带页面内容与重定向相关的统计字段，适合作为本实验的数据源；Tranco 的 top-1M 列表已一并下载，留作正常域名的补充来源。")
    body(doc,
         "需要说明的是，PhiUSIIL 的 label 字段中 1 表示正常站点、0 表示钓鱼站点，本文统一翻转为 y=1 表示钓鱼、y=0 表示正常，"
         "以避免后续混淆矩阵方向误读。")

    h2(doc, "2.2  采样与标签")
    body(doc,
         "为控制实验开销并保持类别平衡，从 100,945 条钓鱼样本与 134,850 条正常样本中各随机采样 5,000 条，"
         "随机种子固定为 42，最终得到 10,000 条样本。")

    h2(doc, "2.3  分组切分")
    body(doc,
         "同一条目中可能出现多个 URL 落在同一域名下，若按样本随机切分会造成训练集与测试集共享域名，模型可以「记住域名」而非学到泛化规律，"
         "指标会被高估。本文使用 GroupShuffleSplit 按 Domain 分组切分，测试集占 30%，切分后训练集 6,998 条、测试集 3,002 条，"
         "两侧域名交集为 0。")

    table(doc, "表 1  数据集概况",
          [["项目", "数值"],
           ["原始样本数", "235,795"],
           ["其中：钓鱼 / 正常", "100,945 / 134,850"],
           ["采样后样本数", "10,000（5,000 / 5,000）"],
           ["训练集 / 测试集", "6,998 / 3,002"],
           ["训练集与测试集域名重叠", "0"],
           ["特征维度", "30（4 个维度）"]],
          widths=[7.5, 6.5])

    # ---------------- 3 特征工程
    h1(doc, "3  特征工程")
    body(doc,
         "特征分四个维度构建，共 30 维。其中域名结构的 10 维与页面内容、行为重定向的 12 维取自数据集提供的统计字段；"
         "品牌词仿冒的 8 维由本文自定义实现，是本文特征工程的主要增量。")

    table(doc, "表 2  30 维特征体系",
          [["维度", "维数", "特征"],
           ["域名结构", "10", "URLLength、DomainLength、TLDLength、NoOfSubDomain、IsDomainIP、IsHTTPS、NoOfLettersInURL、NoOfDegitsInURL、SpacialCharRatioInURL、CharContinuationRate"],
           ["品牌词仿冒", "8", "brand_in_host、brand_in_subdomain、brand_in_path、brand_in_registered_domain、hyphen_with_brand、min_levenshtein_to_brand、has_punycode_or_nonascii、suspicious_tld"],
           ["页面内容", "7", "HasTitle、DomainTitleMatchScore、HasFavicon、HasDescription、NoOfPopup、HasExternalFormSubmit、HasPasswordField"],
           ["行为重定向", "5", "NoOfURLRedirect、NoOfSelfRedirect、IsResponsive、NoOfExternalRef、NoOfEmptyRef"]],
          widths=[3.0, 1.5, 10.5])

    h2(doc, "3.1  品牌词仿冒特征")
    body(doc,
         "品牌词表包含 PayPal、Amazon、Apple、Google、Microsoft 等 30 个高频被仿冒的品牌词。对每条 URL 先做主机名解析，"
         "再分三个位置判断品牌词出现情况：主机名整体、子域名部分、路径与查询串部分。若品牌词出现在注册域名的主标签中，"
         "但该标签并不等于品牌词本身（例如 paypal-secure 而非 paypal），则记为 brand_in_registered_domain，作为仿冒的强信号。")
    body(doc,
         "此外还有三类辅助特征：连字符与品牌词同时出现（pay-pal 式组合）、注册域主标签与品牌词的最小编辑距离"
         "（刻画拼写近似，如 g00gle、paypall），以及 Punycode 与非 ASCII 字符检测（刻画同形字符替换，如把 a 换成西里尔字母 а）。")

    h2(doc, "3.2  特征口径统一")
    body(doc,
         "在线检测时无法获得页面内容与重定向字段，若直接使用离线模型，推理输入会缺失 12 维。为此本文把 18 维 URL 侧特征"
         "（域名结构 + 品牌词仿冒）抽成独立模块 src/url_features.py，离线训练与 Flask 推理共用同一实现，"
         "并在该口径下重新训练了一组模型，保证线上线下输入分布一致。")

    # ---------------- 4 模型
    h1(doc, "4  模型构建与实验")
    h2(doc, "4.1  模型与参数")
    body(doc,
         "主模型为随机森林，树数量 300，类别权重 balanced_subsample，随机种子 42。基线模型为逻辑回归，"
         "配合标准化管道，最大迭代 2000 次。两者使用完全相同的切分与特征集。")
    body(doc,
         "评价指标采用准确率、精确率、召回率、F1 与 AUC。由于本文关注的是「把钓鱼站点找出来」，召回率比准确率更值得关注，"
         "但两者需一并报告以避免「全判正常」这类退化解。")

    table(doc, "表 3  模型性能对比（测试集 3,002 条）",
          [["特征集", "模型", "准确率", "精确率", "召回率", "F1", "AUC"],
           ["30 维全量", "随机森林", "0.9960", "0.9968", "0.9955", "0.9961", "0.9998"],
           ["30 维全量", "逻辑回归", "0.9947", "0.9955", "0.9942", "0.9948", "0.9998"],
           ["18 维 URL", "随机森林", "0.9940", "0.9948", "0.9935", "0.9942", "0.9983"],
           ["18 维 URL", "逻辑回归", "0.9857", "0.9915", "0.9805", "0.9860", "0.9956"]],
          widths=[2.6, 2.2, 1.9, 1.9, 1.9, 1.7, 1.7])

    h2(doc, "4.2  结果分析")
    body(doc,
         "在 30 维特征下，随机森林准确率 99.60%，略高于逻辑回归的 99.47%；两者差距在 1 个百分点以内。"
         "但切换到 18 维在线场景后，差距扩大到 0.83 个百分点（99.40% 对 98.57%），说明在信息较少时，"
         "随机森林对非线性交互（如 URL 长度、数字数与特殊字符比例的组合）的刻画能力更能发挥作用。"
         "这是本文选择随机森林作为在线场景主模型的直接依据。")

    figure(doc, "图 1  不同特征集与模型的性能对比", "fig_model_compare.png")

    table(doc, "表 4  30 维随机森林的混淆矩阵",
          [["", "预测正常", "预测钓鱼"],
           ["真实正常", "1456", "5"],
           ["真实钓鱼", "7", "1534"]],
          widths=[3.5, 3.5, 3.5])

    h2(doc, "4.3  特征重要性")
    body(doc,
         "随机森林的特征重要性排序显示，外链数量、页面描述、HTTPS、域名与标题匹配度、空链接数位居前列。"
         "外链数量与空链接数反映页面结构的完整程度，正常站点通常有较多外部链接与有效链接；"
         "页面描述缺失则常见于批量生成的钓鱼页面；HTTPS 虽在两类站点中都普及，但仍保留较强区分度，"
         "这与数据集中正常站点占比与证书配置情况有关。")

    figure(doc, "图 2  30 维特征重要性 Top 12", "fig_importance.png", width=14.0)

    # ---------------- 5 SHAP
    h1(doc, "5  可解释性分析")
    h2(doc, "5.1  方法")
    body(doc,
         "SHAP 基于合作博弈中的 Shapley 值，把一次预测的输出拆解为各特征的贡献之和：特征 i 的 SHAP 值表示该特征"
         "相对基线期望把预测概率推高或拉低了多少。对随机森林这类树模型，TreeExplainer 可在多项式时间内精确计算。"
         "本文对测试集中的 1,000 条样本计算 SHAP 值，既做全局汇总，也做单样本解释。")

    h2(doc, "5.2  全局解释")
    figure(doc, "图 3  SHAP 全局摘要图（蜂群图）", "shap_beeswarm.png", width=14.0)
    body(doc,
         "蜂群图中，横轴为 SHAP 值，颜色代表特征取值高低。可以看到：外链数量越少、页面描述为空、HTTPS 取值异常时，"
         "样本被推向钓鱼一侧；而域名与标题匹配度、有效链接数量较高时则被拉回正常一侧。"
         "这与特征重要性排序基本一致，但 SHAP 进一步给出了方向与幅度，而不仅是重要性分数。")

    h2(doc, "5.3  单样本解释")
    body(doc,
         "对单条 URL，系统输出贡献最大的若干特征及其正负方向。图 4 给出一个被判定为钓鱼的样本：外链数量为 2、缺少页面描述、"
         "域名与标题匹配度为 0，这些特征共同把概率推高；而 HTTPS 为 1 则反向拉低了一部分概率，但不足以改变结论。")

    figure(doc, "图 4  单样本 SHAP 解释", "fig_shap_local.png", width=14.0)

    # ---------------- 6 对抗
    h1(doc, "6  对抗样本测试")
    h2(doc, "6.1  攻击构造")
    body(doc,
         "在测试集 400 条钓鱼样本上构造三类扰动：同形字符把域名中的拉丁字母替换为外形相近的西里尔字母；"
         "URL 缩短把整条 URL 替换为 bit.ly 短链形式；参数填充在 URL 末尾追加 6 组 utm 类查询参数。"
         "前两类模拟逃避检测的常见手法，第三类则检验模型是否会被无意义的长度与数字变化干扰。")

    table(doc, "表 5  三类对抗扰动的检测率（400 条钓鱼样本）",
          [["攻击类型", "原始模型检测率", "增强训练后"],
           ["无（基准）", "0.995", "—"],
           ["同形字符", "0.990", "1.000"],
           ["URL 缩短", "1.000", "1.000"],
           ["参数填充", "1.000", "1.000"]],
          widths=[5.0, 5.0, 5.0])

    h2(doc, "6.2  结果讨论")
    body(doc,
         "同形字符使检测率由 99.5% 下降至 99.0%，是三类中对模型影响最大的一种：替换后的域名在字符层面已改变，"
         "但 has_punycode_or_nonascii 特征能够捕捉到非 ASCII 字符，因此只造成约 0.5 个百分点的下降，并未失效。"
         "短链与参数填充反而保持了 100% 的检测率——训练集中短链域名与钓鱼样本高度相关，模型学会了「短链即可疑」；"
         "参数填充则只改变了长度与数字计数，这些特征在钓鱼样本中同样常见，因此并未造成误判。")
    body(doc,
         "把同形字符与参数填充两类变体按 1:1 加入训练集（钓鱼侧各 1,500 条）重新训练后，三类攻击的检测率均达到 100%，"
         "但干净测试集准确率由 0.9940 降至 0.9933，代价约 0.07 个百分点。这一结果说明增强训练是有效的，但存在「鲁棒性—准确率」的权衡。")

    figure(doc, "图 5  对抗测试结果对比", "fig_adversarial.png", width=14.0)

    h2(doc, "6.3  局限")
    body(doc,
         "短链攻击在 URL 层面本就没有可见特征，模型之所以能识别，是因为训练数据中短链与钓鱼标签统计相关，"
         "这种相关性在真实流量里未必成立。严谨的做法是在短链展开后再做检测，或结合重定向链路与域名黑名单，"
         "这也是本系统后续可以改进的方向。")

    # ---------------- 7 系统
    h1(doc, "7  系统实现")
    h2(doc, "7.1  总体架构")
    body(doc,
         "系统由离线训练链路与在线服务两部分构成。离线部分完成数据采样、特征工程、模型训练、SHAP 与对抗实验；"
         "在线部分加载 18 维模型，对输入 URL 提取特征、给出风险分，并计算单样本 SHAP 值作为解释。")

    figure(doc, "图 6  系统技术路线", "fig_pipeline.png", width=15.5)

    h2(doc, "7.2  后端")
    body(doc,
         "后端使用 Flask，核心逻辑集中在 analyze 函数：提取 18 维特征、调用随机森林得到概率、"
         "再用 TreeExplainer 计算该样本的 SHAP 值，按绝对值排序取前 6 个特征返回。风险分按概率乘以 100 换算，"
         "并以 0.5 与 0.8 为阈值划分安全、可疑、高危三档。")

    h2(doc, "7.3  前端")
    body(doc,
         "前端为单页模板，包含 URL 输入框、风险评分与等级徽标、SHAP 贡献条形图以及 18 维特征明细表。"
         "条形图用红色表示推高风险、绿色表示降低风险，长度与 SHAP 绝对值成正比。页面底部注明在线版仅使用 URL 侧特征，"
         "避免使用者误以为系统读取了页面内容。")

    h2(doc, "7.4  运行示例")
    table(doc, "表 6  在线检测示例",
          [["输入 URL", "风险分", "判定"],
           ["http://paypal-secure-login.tk/verify?id=1", "100.0", "高危"],
           ["https://www.google.com", "4.7", "安全"]],
          widths=[10.0, 3.0, 3.0])

    # ---------------- 8 总结
    h1(doc, "8  总结与不足")
    h2(doc, "8.1  结论")
    body(doc,
         "本文完成了钓鱼 URL 检测系统的设计与实现。在 30 维特征下，随机森林准确率 99.60%、召回率 99.55%；"
         "在 18 维在线场景下准确率 99.40%，相对逻辑回归基线优势更明显。SHAP 解释给出了可信的特征贡献排序，"
         "单样本解释能够回答「为什么判恶意」。对抗测试表明模型对同形字符最敏感，增强训练可以消除这一退化，"
         "代价是 0.07 个百分点的准确率。系统以 Flask 实现并在本地验证通过。")

    h2(doc, "8.2  不足与改进")
    body(doc,
         "第一，数据源改用 PhiUSIIL 替代 PhishTank，样本分布与真实流量存在差异，指标偏乐观。"
         "第二，在线版未使用页面内容与重定向特征，短链场景存在结构性盲区。"
         "第三，对抗样本只覆盖三类，尚未考虑域名抢注、重定向链跳转等更复杂的规避方式。"
         "后续可以从三方面改进：接入真实流量做评测、对短链做展开后再检测、扩充对抗样本类型并引入对抗训练。")

    # ---------------- 参考文献
    h2(doc, "8.3  后续工作：轻量化实时检测与边缘部署")
    body(doc,
         "本系统目前是离线训练 + 本地 Flask 服务的形态，在线模型为 300 棵树的随机森林，体积约 11 MB，推理依赖服务端支持。"
         "后续工作围绕「轻量化实时检测与边缘部署」展开：现有检测模型参数量大、推理慢，如何做到浏览器插件级别的实时检测，是这一阶段要回答的问题。")
    body(doc,
         "技术路线分四块：模型压缩方面，用递归特征消除（RFE）做特征选择，以知识蒸馏把大模型的知识迁移到小模型，并配合量化压缩参数规模；"
         "轻量模型方面，尝试决策树集合与极浅神经网络；边缘部署方面，以浏览器插件（Manifest V3）承载，本地推理采用 TensorFlow.js 或 ONNX Runtime；"
         "性能评估方面，围绕推理延迟、内存占用与检测准确率三者做权衡。")
    body(doc,
         "预期提出的创新点是一种面向浏览器端部署的轻量化检测架构，在准确率可接受的前提下把推理时间压缩到毫秒级，"
         "使检测从事后批量扫描前移到用户访问前的即时判断。")

    # ---------------- 参考文献
    h1(doc, "参考文献")
    refs = [
        "[1]  PhiUSIIL Phishing URL Dataset. UCI Machine Learning Repository, 2023. https://archive.ics.uci.edu/dataset/967",
        "[2]  Breiman L. Random Forests. Machine Learning, 2001, 45(1): 5-32.",
        "[3]  Lundberg S M, Lee S I. A Unified Approach to Interpreting Model Predictions. NeurIPS, 2017.",
        "[4]  Lundberg S M, et al. From Local Explanations to Global Understanding with Explainable AI for Trees. Nature Machine Intelligence, 2020, 2: 56-67.",
        "[5]  Tranco: A Research-Oriented Top Sites Ranking Hardened Against Manipulation. https://tranco-list.eu/",
        "[6]  Phishing Websites Data Set. UCI Machine Learning Repository, 2015. https://archive.ics.uci.edu/dataset/327",
    ]
    for r in refs:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.4
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run(r)
        style_run(run, size=9.5)

    # ---------------- 附录
    h1(doc, "附录 A  项目文件结构")
    body(doc, "项目位于 phishing-url-detection/，主要文件如下：", indent=False)
    for line in [
        "src/prepare.py        采样与 30 维特征构建",
        "src/url_features.py   18 维 URL 特征提取器（训练与推理共用）",
        "src/prepare_url.py    按统一口径重算 18 维并训练在线模型",
        "src/train.py          随机森林与逻辑回归对比",
        "src/explain.py        SHAP 全局与单样本解释",
        "src/adversarial.py    三类对抗样本与增强训练",
        "src/app.py            Flask 应用",
        "src/templates/index.html  前端页面",
        "reports/              指标 JSON、SHAP 与对抗实验结果、图表",
    ]:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(line)
        style_run(r, font="Consolas", size=9)

    add_footer_page_number(sec)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    build()
