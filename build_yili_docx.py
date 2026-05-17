#!/usr/bin/env python3
"""
生成伊利股份(600887)分析 Word 文档。
复用 build_docx.py 的 OOXML 构建思路，标准库实现，无需 python-docx。
"""
import zipfile
import os
from xml.sax.saxutils import escape

# ============================================================
# 文档内容
# ============================================================

CONTENT = [
    {"style": "h1", "text": "伊利股份（600887）深度分析"},
    {"style": "p",  "text": "数据截止：2026 年 5 月 17 日。基于 2025 年报、2026 年 Q1 季报及公开财务数据整理。"},
    {"style": "quote", "text": "免责声明：本文仅为分析框架与公开信息梳理，不构成任何投资建议。股市有风险，决策需谨慎。"},

    # ----------------------------------------------------------
    {"style": "h2", "text": "一、核心结论速览"},
    {"style": "p", "text": "伊利当前是一只典型的红利防守型消费白马，经历从成长股向红利股的角色转换。"},
    {"style": "bullet", "text": "真实 PE 约 20（剔除一次性减值收益），不是表面看到的 14.4"},
    {"style": "bullet", "text": "股息率 6.18%（如属实）+ Beta 0.35 = 防御属性强"},
    {"style": "bullet", "text": "基本盘液体乳 2 年缩 18%，奶粉 +10% 勉强填坑，整体增速近停滞"},
    {"style": "bullet", "text": "潘刚减持 + 质押 52% 是未拆的雷，险资买入但北向减仓"},
    {"style": "bullet", "text": "2026 H2 奶价反转是关键时间节点，毛利可能承压"},

    # ----------------------------------------------------------
    {"style": "h2", "text": "二、关键财务数据（实盘）"},

    {"style": "h3", "text": "盘口与估值"},
    {"style": "bullet", "text": "最新价：27.52 元（2026/5/15 收盘）"},
    {"style": "bullet", "text": "总市值：1,740.74 亿"},
    {"style": "bullet", "text": "PE-TTM：14.41，PB：2.92"},
    {"style": "bullet", "text": "股息率：6.18%（每股 1.70 元）"},
    {"style": "bullet", "text": "EPS：1.91，Beta：0.35"},
    {"style": "bullet", "text": "52 周区间：25.13 ~ 31.12（当前位于区间下沿 32% 处）"},
    {"style": "bullet", "text": "1 年涨跌幅：+1.28%（横盘消化估值）"},
    {"style": "bullet", "text": "RSI(14)：69.50（接近超买）"},

    {"style": "h3", "text": "营收与利润"},
    {"style": "bullet", "text": "2024 年营收：约 1158 亿（同比 -8.24%）"},
    {"style": "bullet", "text": "2024 年净利润：84.5 亿（同比 -18.94%）"},
    {"style": "bullet", "text": "2025 年净利润同比 +36.82%（含约 27 个百分点减值水分）"},
    {"style": "bullet", "text": "2026 Q1 营收：347.41 亿（同比 +5.47%，重回正增长）"},
    {"style": "bullet", "text": "2026 Q1 归母净利润：53.95 亿（同比 +10.68%）"},
    {"style": "bullet", "text": "2026 Q1 经营现金流：37.35 亿（同比 +293.92%）"},

    {"style": "h3", "text": "分析师共识"},
    {"style": "bullet", "text": "评级：强力买入（26 人买入 / 0 人卖出）"},
    {"style": "bullet", "text": "平均目标价：35.47 元（潜在上涨 28.5%）"},

    # ----------------------------------------------------------
    {"style": "h2", "text": "三、五维度深度分析"},

    {"style": "h3", "text": "维度 1：营收与净利润增速 —— 价值股 vs 价值陷阱"},
    {"style": "p", "text": "净利润 +36.82% 的增长含有大量水分。关键是 2024 年减值 -46.76 亿，2025 年减值仅 -7.30 亿，差异 39.46 亿是基数效应贡献的伪增长。剔除减值影响，真实经营利润同比仅 +10%。"},
    {"style": "bullet", "text": "液体乳基本盘衰退：2021-2023 稳定 850 亿 → 2024 降至 750 亿 → 2025 仅 704 亿"},
    {"style": "bullet", "text": "两年累计消失 151 亿营收（-17.8%）"},
    {"style": "bullet", "text": "2026 Q1 营收 +5.47% 是重要积极信号，但需持续观察"},
    {"style": "quote", "text": "判断：营收近乎停滞，靠奶粉增长 + 减值缩小美化报表。处于价值股过渡期，尚未完全排除价值陷阱嫌疑。"},

    {"style": "h3", "text": "维度 2：奶粉业务 —— 出生率下滑下的逆势增长"},
    {"style": "p", "text": "奶粉是当前最确定性的增长引擎，结构升级是利润改善的核心驱动力。"},
    {"style": "bullet", "text": "奶粉及奶制品营收 327.69 亿，同比 +10.42%"},
    {"style": "bullet", "text": "婴幼儿奶粉市占率 18.3%（全行业第一，+1.0pct）"},
    {"style": "bullet", "text": "成人奶粉市占率 25%（连续 11 年行业第一）"},
    {"style": "bullet", "text": "婴幼儿羊奶粉市占率 34.6%（+3.0pct）"},
    {"style": "bullet", "text": "奶粉板块毛利率 41.58%（比液体乳高 10 个点）"},
    {"style": "bullet", "text": "营收占比从 25.7% 提升至 28.4%，拉动整体毛利率上行"},
    {"style": "bullet", "text": "增长逻辑：抢飞鹤份额 + 替代进口奶粉（A2）+ 银发经济"},
    {"style": "bullet", "text": "2026 年目标：奶粉板块营收增速 10% 以上"},

    {"style": "h3", "text": "维度 3：澳优商誉减值风险 —— 最痛的那刀已过"},
    {"style": "bullet", "text": "2024 年一次性大额计提，是当年利润大幅下滑的主因"},
    {"style": "bullet", "text": "2025 年减值大幅收缩至 -7.30 亿"},
    {"style": "bullet", "text": "剩余商誉规模仍有数十亿，但风险已显著降低"},
    {"style": "quote", "text": "判断：商誉雷已爆，2025 年后压力显著减小。整体风险可控，但若澳优经营持续不及预期，不排除小额减值。"},

    {"style": "h3", "text": "维度 4：奶价周期 —— 双刃剑窗口"},
    {"style": "p", "text": "当前是伊利成本红利的最优窗口期，但 2026 H2 可能反转。"},
    {"style": "bullet", "text": "2018-2021：奶价上涨周期（3.5 → 4.4 元/kg）"},
    {"style": "bullet", "text": "2022-2024：奶价下行周期（跌至 3.1-3.3 元/kg 多年新低）"},
    {"style": "bullet", "text": "2025-2026 H1：底部震荡，伊利享受成本红利"},
    {"style": "bullet", "text": "2026 H2 预期：奶价稳步回升，毛利承压"},
    {"style": "bullet", "text": "矛盾点：成本上行 vs 行业格局改善 / 费投收缩，需观察哪个效应更大"},
    {"style": "quote", "text": "潜在风险：戴维斯双杀场景 —— 利润被成本压低 + 估值因增长预期下调"},

    {"style": "h3", "text": "维度 5：大股东动态 —— 警讯多于利好"},
    {"style": "bullet", "text": "潘刚 2026/1-3 月减持，公告次日股价大跌 4.08%，蒸发 73 亿市值"},
    {"style": "bullet", "text": "潘刚质押比例高达 52%，存在强平风险（约 19-20 元强平线）"},
    {"style": "bullet", "text": "呼和浩特投资（第一大股东 8.51%）：持股不变，质押 2.05 亿股"},
    {"style": "bullet", "text": "香港中央结算（北向资金）：2025 年减持 2.34 亿股"},
    {"style": "bullet", "text": "中国人寿：增持 1.125 亿股（唯一明确积极信号）"},
    {"style": "quote", "text": "信号解读：内部人减持 + 北向资金减仓 + 险资增持。险资买的是红利逻辑，不是成长逻辑 —— 这反向印证伊利已转型为红利股。"},

    # ----------------------------------------------------------
    {"style": "h2", "text": "四、关键算术 —— 液体乳 vs 奶粉的赛跑"},
    {"style": "p", "text": "公司能否走出衰退，本质是这两块业务的赛跑。"},

    {"style": "h3", "text": "悲观情景"},
    {"style": "bullet", "text": "液体乳继续 -10%：704 × 0.9 = 634 亿（-70 亿）"},
    {"style": "bullet", "text": "奶粉 +8%：327 × 1.08 = 353 亿（+26 亿）"},
    {"style": "bullet", "text": "净效应：-44 亿，整体营收继续萎缩"},

    {"style": "h3", "text": "中性情景"},
    {"style": "bullet", "text": "液体乳 -5%：704 × 0.95 = 669 亿（-35 亿）"},
    {"style": "bullet", "text": "奶粉 +10%：327 × 1.10 = 360 亿（+33 亿）"},
    {"style": "bullet", "text": "净效应：基本打平"},

    {"style": "h3", "text": "乐观情景"},
    {"style": "bullet", "text": "液体乳企稳 -2%：704 × 0.98 = 690 亿（-14 亿）"},
    {"style": "bullet", "text": "奶粉 +12%：327 × 1.12 = 366 亿（+39 亿）"},
    {"style": "bullet", "text": "净效应：+25 亿，整体营收恢复正增长"},
    {"style": "quote", "text": "结论：奶粉故事很美，但绝对体量上勉强能填液体乳的坑。这是个走钢丝的故事，不是必赢的故事。"},

    # ----------------------------------------------------------
    {"style": "h2", "text": "五、综合画像与决策矩阵"},

    {"style": "h3", "text": "信号汇总"},
    {"style": "bullet", "text": "[利好] 股息率 6.18%、商誉风险已释放、2026 Q1 营收回正、险资增持、奶粉双位数增长"},
    {"style": "bullet", "text": "[中性] 真实 PE 约 20（不便宜也不贵）、行业龙头地位稳固"},
    {"style": "bullet", "text": "[利空] 液体乳大幅衰退、潘刚减持质押、北向减仓、净利水分大、奶价反转预期、RSI 偏热"},

    {"style": "h3", "text": "三种典型画像的策略"},
    {"style": "bullet", "text": "求稳红利仓位：可分批建仓 5-8% 仓位，目标年化 8-12%"},
    {"style": "bullet", "text": "成长投资：不建议 —— 基本盘衰退 + 净利水分 + 奶价反转 + 内部人减持"},
    {"style": "bullet", "text": "短期博弈：不推荐 —— RSI 偏热，潘刚减持影响未消化"},

    # ----------------------------------------------------------
    {"style": "h2", "text": "六、操作清单"},

    {"style": "h3", "text": "如果决定建仓"},
    {"style": "bullet", "text": "总仓位：单只不超过总资产 10%，建议 5-8%"},
    {"style": "bullet", "text": "节奏：分 6 期建仓，每月一次"},
    {"style": "bullet", "text": "起步价 27.5，每跌 5% 加一档"},
    {"style": "bullet", "text": "目标持有 3-5 年，每年股息 ≥ 6% 即胜利"},

    {"style": "h3", "text": "卖出条件（必须事先写下）"},
    {"style": "bullet", "text": "止损：跌破 25 元一周不收复 → 减半仓"},
    {"style": "bullet", "text": "止盈：涨到 35 元（卖方目标价）→ 减半仓"},
    {"style": "bullet", "text": "信号止损：分红比例下调 → 全部清仓"},
    {"style": "bullet", "text": "信号止损：潘刚再次减持 → 减半仓"},
    {"style": "bullet", "text": "信号止损：液体乳 2026 中报继续 -10%+ → 减半仓"},

    {"style": "h3", "text": "需持续追踪的 5 个数据点（每月/每季度）"},
    {"style": "bullet", "text": "1. 生鲜乳价格（农业农村部周报）"},
    {"style": "bullet", "text": "2. 伊利季报液体乳分部营收（看跌幅是否收窄）"},
    {"style": "bullet", "text": "3. 伊利季报毛利率（看奶价上行后是否承压）"},
    {"style": "bullet", "text": "4. 大股东持股变动公告（巨潮资讯网）"},
    {"style": "bullet", "text": "5. 股息率水平（雪球，看分红是否被砍）"},

    # ----------------------------------------------------------
    {"style": "h2", "text": "七、必须挑明的三个坑"},

    {"style": "h3", "text": "坑 1：6.18% 股息率的可持续性"},
    {"style": "p", "text": "2025 年 EPS 1.91，分红 1.70，派息率 89%，已是 A 股极致水平。能维持的前提是经营现金流持续超过净利润、没有大规模资本开支、业绩不能继续下滑。"},

    {"style": "h3", "text": "坑 2：潘刚高质押的强平风险"},
    {"style": "p", "text": "质押 52% × 7 折强平线 ≈ 19-20 元被强平。当前价 27.5，距离强平约 -28%。一旦触发，可能形成减持→下跌→再减持的死亡螺旋。"},

    {"style": "h3", "text": "坑 3：基本盘缩 + 第二曲线长的伪故事"},
    {"style": "p", "text": "诺基亚、柯达、索尼、微软都讲过这个故事，成败各半。关键在于第二曲线增速 × 体量是否大于基本盘萎缩速度 × 体量。伊利目前算术上勉强打平，不是必赢。"},

    # ----------------------------------------------------------
    {"style": "h2", "text": "八、最直白的结论"},
    {"style": "bullet", "text": "作为红利配置工具：可以拿，但仓位别重，3 年视角，年化 8-12% 是合理预期"},
    {"style": "bullet", "text": "作为成长标的：不要碰，4 个负面信号叠加，不如买消费 ETF 或红利低波 ETF"},
    {"style": "bullet", "text": "作为博弈交易：不推荐，缺乏明确催化剂"},

    {"style": "quote", "text": "最重要的两件事：（1）明确你买它的身份 —— 红利、成长还是博反弹，三种身份对应完全不同的策略；（2）写下卖出条件 —— 绝大多数人亏钱不是买错了，而是没想清楚什么时候卖。"},
]


# ============================================================
# OOXML 模板（与 build_docx.py 保持一致）
# ============================================================

CONTENT_TYPES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
  <Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>'''

ROOT_RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>'''

DOC_RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>'''

CORE_PROPS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
                   xmlns:dc="http://purl.org/dc/elements/1.1/"
                   xmlns:dcterms="http://purl.org/dc/terms/"
                   xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>\u4f0a\u5229\u80a1\u4efd\uff08600887\uff09\u6df1\u5ea6\u5206\u6790</dc:title>
  <dc:creator>Kiro</dc:creator>
  <cp:lastModifiedBy>Kiro</cp:lastModifiedBy>
  <dcterms:created xsi:type="dcterms:W3CDTF">2026-05-17T00:00:00Z</dcterms:created>
  <dcterms:modified xsi:type="dcterms:W3CDTF">2026-05-17T00:00:00Z</dcterms:modified>
</cp:coreProperties>'''

APP_PROPS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"
            xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
  <Application>Kiro</Application>
</Properties>'''

STYLES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="\u5fae\u8f6f\u96c5\u9ed1" w:cs="Calibri"/>
        <w:sz w:val="22"/>
        <w:szCs w:val="22"/>
        <w:lang w:val="en-US" w:eastAsia="zh-CN" w:bidi="ar-SA"/>
      </w:rPr>
    </w:rPrDefault>
    <w:pPrDefault>
      <w:pPr>
        <w:spacing w:after="160" w:line="276" w:lineRule="auto"/>
      </w:pPr>
    </w:pPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:qFormat/>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading1">
    <w:name w:val="heading 1"/>
    <w:basedOn w:val="Normal"/>
    <w:next w:val="Normal"/>
    <w:qFormat/>
    <w:pPr>
      <w:keepNext/>
      <w:keepLines/>
      <w:spacing w:before="480" w:after="240"/>
      <w:outlineLvl w:val="0"/>
    </w:pPr>
    <w:rPr>
      <w:b/>
      <w:bCs/>
      <w:color w:val="1F3864"/>
      <w:sz w:val="40"/>
      <w:szCs w:val="40"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading2">
    <w:name w:val="heading 2"/>
    <w:basedOn w:val="Normal"/>
    <w:next w:val="Normal"/>
    <w:qFormat/>
    <w:pPr>
      <w:keepNext/>
      <w:keepLines/>
      <w:spacing w:before="360" w:after="160"/>
      <w:outlineLvl w:val="1"/>
    </w:pPr>
    <w:rPr>
      <w:b/>
      <w:bCs/>
      <w:color w:val="2E74B5"/>
      <w:sz w:val="32"/>
      <w:szCs w:val="32"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading3">
    <w:name w:val="heading 3"/>
    <w:basedOn w:val="Normal"/>
    <w:next w:val="Normal"/>
    <w:qFormat/>
    <w:pPr>
      <w:keepNext/>
      <w:keepLines/>
      <w:spacing w:before="280" w:after="120"/>
      <w:outlineLvl w:val="2"/>
    </w:pPr>
    <w:rPr>
      <w:b/>
      <w:bCs/>
      <w:color w:val="1F4E79"/>
      <w:sz w:val="26"/>
      <w:szCs w:val="26"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="ListBullet">
    <w:name w:val="List Bullet"/>
    <w:basedOn w:val="Normal"/>
    <w:qFormat/>
    <w:pPr>
      <w:ind w:left="720" w:hanging="360"/>
      <w:spacing w:after="80"/>
    </w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Quote">
    <w:name w:val="Quote"/>
    <w:basedOn w:val="Normal"/>
    <w:qFormat/>
    <w:pPr>
      <w:ind w:left="720" w:right="720"/>
      <w:spacing w:before="120" w:after="120"/>
    </w:pPr>
    <w:rPr>
      <w:i/>
      <w:iCs/>
      <w:color w:val="404040"/>
    </w:rPr>
  </w:style>
</w:styles>'''


def make_paragraph(item):
    style = item["style"]
    text = escape(item["text"])

    if style == "h1":
        return f'<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'
    if style == "h2":
        return f'<w:p><w:pPr><w:pStyle w:val="Heading2"/></w:pPr><w:r><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'
    if style == "h3":
        return f'<w:p><w:pPr><w:pStyle w:val="Heading3"/></w:pPr><w:r><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'
    if style == "bullet":
        return (
            '<w:p><w:pPr><w:pStyle w:val="ListBullet"/></w:pPr>'
            f'<w:r><w:t xml:space="preserve">\u2022  {text}</w:t></w:r></w:p>'
        )
    if style == "quote":
        return f'<w:p><w:pPr><w:pStyle w:val="Quote"/></w:pPr><w:r><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'
    return f'<w:p><w:r><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'


def build_document_xml():
    body_parts = [make_paragraph(it) for it in CONTENT]
    body = "\n".join(body_parts)
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    {body}
    <w:sectPr>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/>
    </w:sectPr>
  </w:body>
</w:document>'''


def main():
    output = "/projects/sandbox/untitled/docs/yili_600887_analysis.docx"
    os.makedirs(os.path.dirname(output), exist_ok=True)

    document_xml = build_document_xml()

    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("_rels/.rels", ROOT_RELS)
        z.writestr("word/document.xml", document_xml)
        z.writestr("word/styles.xml", STYLES)
        z.writestr("word/_rels/document.xml.rels", DOC_RELS)
        z.writestr("docProps/core.xml", CORE_PROPS)
        z.writestr("docProps/app.xml", APP_PROPS)

    size = os.path.getsize(output)
    print(f"OK: {output} ({size} bytes)")


if __name__ == "__main__":
    main()
