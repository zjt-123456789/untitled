#!/usr/bin/env python3
"""
使用 Python 标准库手动生成符合 OOXML 规范的 .docx 文件。
.docx 本质是一个 zip 容器，包含 XML 描述文档结构。
"""
import zipfile
import os
from xml.sax.saxutils import escape

# ============================================================
# 文档内容定义
# ============================================================
# 每段是一个 dict：{"style": ..., "text": ...}
# style 取值：
#   h1 / h2 / h3  : 一/二/三级标题
#   p             : 正文
#   bullet        : 项目符号
#   quote         : 引用样式
# ============================================================

CONTENT = [
    {"style": "h1", "text": "油价上涨：分析与普通人的应对策略"},
    {"style": "p",  "text": "本文档总结了关于油价波动的成因、影响传导路径，以及普通人应对油价上涨的实用策略。声明：本文档仅为分析框架与常识层面建议，不构成任何投资建议，最终决策需结合个人实际情况。"},

    {"style": "h2", "text": "一、油价为什么会涨"},
    {"style": "p",  "text": "油价是全球最复杂的价格之一，影响因素众多，可归纳为以下四类。"},

    {"style": "h3", "text": "1. 供给端"},
    {"style": "bullet", "text": "OPEC+ 减产 / 增产决策（沙特、俄罗斯、阿联酋等主要产油国）"},
    {"style": "bullet", "text": "地缘冲突：中东局势、俄乌冲突、霍尔木兹海峡等"},
    {"style": "bullet", "text": "产能投资：低油价周期导致欧美油企减少新油田投入，长期供给受限"},
    {"style": "bullet", "text": "意外事件：飓风、油轮事故、管道破裂等"},

    {"style": "h3", "text": "2. 需求端"},
    {"style": "bullet", "text": "全球经济：经济好 → 工厂开工 + 出行增多 → 用油增加"},
    {"style": "bullet", "text": "季节性：冬季取暖油、夏季驾驶旺季"},
    {"style": "bullet", "text": "中国 / 印度需求：是边际定价的重要力量"},

    {"style": "h3", "text": "3. 金融端"},
    {"style": "bullet", "text": "美元指数：原油以美元计价，美元走弱推升油价"},
    {"style": "bullet", "text": "投机资金：期货市场对冲基金可放大短期波动"},
    {"style": "bullet", "text": "通胀预期：买原油对冲通胀的预期推高价格"},

    {"style": "h3", "text": "4. 政策端（中国特别重要）"},
    {"style": "bullet", "text": "国内成品油定价机制：发改委按 10 个工作日 + 50 美元 / 桶地板价 + 130 美元 / 桶天花板价调整"},
    {"style": "bullet", "text": "税费：消费税、增值税占国内油价的 40%-50%，原油成本只占一半左右"},
    {"style": "bullet", "text": "新能源替代：电车每提升 1% 渗透率，对汽油的边际需求就减少一些"},

    {"style": "h2", "text": "二、油价上涨对普通人的链式影响"},
    {"style": "p",  "text": "很多人只想到加油变贵，实际上油价上涨的影响是全方位的，按时间滞后排列如下："},
    {"style": "bullet", "text": "直接：加油站油价上调（即时，10 个工作日内）"},
    {"style": "bullet", "text": "物流：快递、外卖、网购涨价（1-3 个月）"},
    {"style": "bullet", "text": "食品：蔬菜、肉、粮食涨价，因运输和化肥成本上升（2-6 个月）"},
    {"style": "bullet", "text": "航空 / 出行：燃油附加费、出租车起步价（1-3 个月）"},
    {"style": "bullet", "text": "化工产品：塑料、化纤、化妆品、轮胎涨价（3-12 个月）"},
    {"style": "bullet", "text": "总通胀：CPI 上行，购买力下降（6-12 个月）"},
    {"style": "bullet", "text": "货币政策：央行可能加息抑制通胀（3-12 个月）"},
    {"style": "bullet", "text": "就业：高油价持续下，部分行业利润压缩或裁员（12-24 个月）"},
    {"style": "quote", "text": "结论：油价上涨的核心问题不在于多花的几十块加油钱，而在于它是一个全方位通胀的领先指标。"},

    {"style": "h2", "text": "三、普通人的对策（按优先级）"},

    {"style": "h3", "text": "第一级：日常消耗端（人人能做，立竿见影）"},
    {"style": "bullet", "text": "优化通勤方式：算清真实通勤成本，比较地铁 / 公交 / 电瓶车"},
    {"style": "bullet", "text": "改善驾驶习惯：避免急加速急刹车（省油 20-30%），保持胎压（省油 5-10%）"},
    {"style": "bullet", "text": "推迟非必要的油价敏感型消费：如长途自驾游、购买大排量油车"},
    {"style": "bullet", "text": "家庭能源结构调整：取暖 / 做饭尽量电气化"},

    {"style": "h3", "text": "第二级：消费结构（中等门槛，长期受益）"},
    {"style": "bullet", "text": "重新评估买车决策：电车、混动、小排量更抗通胀"},
    {"style": "bullet", "text": "提前储备耐用消费品：家电、家具、衣服、轮胎、化妆品（不要囤生鲜）"},
    {"style": "bullet", "text": "警惕订阅服务的隐性涨价：每半年清理一次订阅"},

    {"style": "h3", "text": "第三级：收入和现金流（关键，需要长期投入）"},
    {"style": "bullet", "text": "提升收入是对抗通胀最有效的方式：跳槽、加薪谈判、副业、技能升级"},
    {"style": "bullet", "text": "现金不要全放活期：分散到货币基金、国债逆回购、定期、指数基金"},
    {"style": "bullet", "text": "警惕通胀工资陷阱：涨薪幅度需高于通胀率才算真正涨薪"},

    {"style": "h3", "text": "第四级：投资端（要懂，要谨慎）"},
    {"style": "p", "text": "本节不做具体投资推荐，仅提供框架。"},
    {"style": "bullet", "text": "能源股：国内能源 ETF、港股相关标的"},
    {"style": "bullet", "text": "大宗商品基金：原油 LOF、黄金 ETF"},
    {"style": "bullet", "text": "通胀挂钩债券：TIPS 等（普通人较难直接参与）"},
    {"style": "bullet", "text": "综合股票指数：长期跑赢通胀，短期波动大"},
    {"style": "bullet", "text": "黄金：通胀和地缘风险时表现良好"},
    {"style": "bullet", "text": "现金：通胀环境下贬值最快，不宜持有过多"},
    {"style": "p", "text": "投资铁律：不投不懂的东西；大众都在讨论时通常已经涨过了；资产配置 > 择时；长期定投 > 短期博弈。"},

    {"style": "h3", "text": "第五级：要避免的高风险行为"},
    {"style": "bullet", "text": "加杠杆抄底房产：通胀来临央行加息，房贷成本会飙升"},
    {"style": "bullet", "text": "All-in 任何单一资产"},
    {"style": "bullet", "text": "借钱投资原油期货：归零比赚钱容易得多"},
    {"style": "bullet", "text": "轻信精准油价预测"},
    {"style": "bullet", "text": "恐慌性囤货：现代供应链 1-2 周可恢复"},

    {"style": "h2", "text": "四、不同人群的差异化建议"},
    {"style": "bullet", "text": "有车通勤族：重点降低用油强度，考虑拼车 / 错峰 / 远程办公"},
    {"style": "bullet", "text": "无车 / 公交族：受冲击最小，但需关注食品和外卖涨价"},
    {"style": "bullet", "text": "有房贷族：警惕 油价 → 通胀 → 加息 链条对浮动利率贷款的影响"},
    {"style": "bullet", "text": "自由职业 / 个体户：避免长周期固定价合同，及时调整报价"},
    {"style": "bullet", "text": "退休 / 临退休：通胀对持有大量现金的群体伤害最大，需配置抗通胀资产"},

    {"style": "h2", "text": "五、最重要的两点"},
    {"style": "h3", "text": "1. 油价是症状，通胀才是病"},
    {"style": "p",  "text": "不要只盯着加油站的数字，要看整体生活成本和自己的实际购买力。"},
    {"style": "h3", "text": "2. 能力 > 资产"},
    {"style": "p",  "text": "短期对冲通胀靠资产配置，长期对抗通胀靠自己赚钱的能力。这一点对绝大多数普通人而言，比研究投资什么更重要。"},

    {"style": "quote", "text": "免责声明：本文档内容仅供学习参考，不构成任何投资、理财或法律建议。涉及金钱的决策请结合自身情况，必要时咨询专业人士。"},
]


# ============================================================
# OOXML 模板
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
  <dc:title>油价上涨：分析与普通人的应对策略</dc:title>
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
    """根据 style 生成对应的 <w:p> XML"""
    style = item["style"]
    text = escape(item["text"])

    if style == "h1":
        return f'<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'
    if style == "h2":
        return f'<w:p><w:pPr><w:pStyle w:val="Heading2"/></w:pPr><w:r><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'
    if style == "h3":
        return f'<w:p><w:pPr><w:pStyle w:val="Heading3"/></w:pPr><w:r><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'
    if style == "bullet":
        # 用项目符号样式 + 手动添加圆点字符（避免 numbering.xml 的复杂性）
        return (
            '<w:p><w:pPr><w:pStyle w:val="ListBullet"/></w:pPr>'
            f'<w:r><w:t xml:space="preserve">\u2022  {text}</w:t></w:r></w:p>'
        )
    if style == "quote":
        return f'<w:p><w:pPr><w:pStyle w:val="Quote"/></w:pPr><w:r><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'
    # default: normal paragraph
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
    output = "/projects/sandbox/untitled/docs/oil_price_analysis.docx"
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
