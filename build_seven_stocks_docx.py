#!/usr/bin/env python3
"""
生成 7 只 A 股深度分析 + 9 只全景对比 Word 文档。
延续 build_docx.py / build_yili_docx.py 的标准库 OOXML 构建方式。
"""
import zipfile
import os
from xml.sax.saxutils import escape

# ============================================================
# 文档内容
# ============================================================

CONTENT = [
    {"style": "h1", "text": "7 只 A 股深度分析 + 9 只全景对比"},
    {"style": "p", "text": "数据时间：2026 年 5 月 15 日收盘。涵盖海康威视、东阿阿胶、招商银行、广汇能源、康美药业、京沪高铁、紫金矿业 7 只 A 股，并叠加之前已分析的伊利股份和中国石化，做 9 只组合视角的全景对比。"},
    {"style": "quote", "text": "免责声明：本文仅为公开信息梳理与分析框架，不构成任何投资建议。股市有风险，决策需谨慎。"},

    # ----------------------------------------------------------
    {"style": "h2", "text": "一、最关键的洞察：4 种完全不同的故事"},
    {"style": "p", "text": "把 7 只股票按商业模式所处的生命周期重新分类，比按行业分更有用："},
    {"style": "bullet", "text": "成长加速型：紫金矿业、海康威视 —— 营收 + 利润双升，第二曲线发力"},
    {"style": "bullet", "text": "稳健防守型：招商银行、京沪高铁、东阿阿胶 —— 增速温和，现金流稳定，高股息"},
    {"style": "bullet", "text": "周期博弈型:广汇能源 —— 利润大起大落，赌商品价格反转"},
    {"style": "bullet", "text": "困境求生型：康美药业 —— 微利或亏损，靠重整故事维系"},

    # ----------------------------------------------------------
    {"style": "h2", "text": "二、单只股票的核心定性"},

    {"style": "h3", "text": "1. 海康威视（002415）—— 业绩漂亮，但应收账款危险"},
    {"style": "bullet", "text": "[利好] 净利润 +18.5%、毛利率 45.33%、经营现金流 +91%"},
    {"style": "bullet", "text": "[利好] 创新业务 +13.2%、海外业务 +7.5%、机器人/汽车电子有想象空间"},
    {"style": "bullet", "text": "[警讯] 应收账款/利润 = 192.99%（地方政府回款风险）"},
    {"style": "bullet", "text": "[警讯] 国内 PBG 业务 -10%（财政紧缩没结束）"},
    {"style": "p", "text": "真实画像：现金流强 + 创新业务驱动的成长股，但 G 端业务回款是关键变量。PE 20 不算便宜，要等业绩兑现。"},

    {"style": "h3", "text": "2. 东阿阿胶（000423）—— 分红率 100% 是个隐形警讯"},
    {"style": "bullet", "text": "[利好] 营收 +8.8%、净利 +11.7%、毛利 73.5%（极高）"},
    {"style": "bullet", "text": "[警讯] 分红率 100%（现金流全部分掉，意味着没有再投资机会）"},
    {"style": "bullet", "text": "[警讯] 2026 Q1 增速放缓到 +5.5% / +7.1%，势头在弱化"},
    {"style": "bullet", "text": "[亮点] 男士滋补、健康消费品 +63.7%，但绝对量太小（占比 6%）"},
    {"style": "p", "text": "真实画像：典型的成熟消费品 + 高股息故事。100% 分红率公开承认了天花板已现，第二曲线还远没起来。"},

    {"style": "h3", "text": "3. 招商银行（600036）—— 银行股里的茅台"},
    {"style": "bullet", "text": "[利好] PE 6.94 + PB 0.91 + 股息率 5.1% 性价比明牌"},
    {"style": "bullet", "text": "[利好] 财富管理 +18.9%、零售 AUM +14.7%（非利息收入是真本事）"},
    {"style": "bullet", "text": "[利好] 不良率 0.94% + 拨备 388%（资产质量行业最好）"},
    {"style": "bullet", "text": "[警讯] 净息差 1.83% 持续收窄"},
    {"style": "bullet", "text": "[警讯] 2025 营收 -0.5%、净利 +1.2%（典型的拨备调节）"},
    {"style": "bullet", "text": "[警讯] 信用卡不良生成率回升到 5%+（消费疲软的领先指标）"},
    {"style": "p", "text": "真实画像：银行业最优质的那家，但整个行业增速都在降低。适合拿股息，不适合期待估值修复。"},

    {"style": "h3", "text": "4. 广汇能源（600256）—— 周期股底部，但底部可能很长"},
    {"style": "bullet", "text": "[警讯] 2026 Q1 营收 -22.9%、净利 -65.9%（本次分析最惨）"},
    {"style": "bullet", "text": "[警讯] LNG 国际价差倒挂、煤炭价格底部"},
    {"style": "bullet", "text": "[警讯] 大股东 10 亿股质押"},
    {"style": "bullet", "text": "[赌点] 中东冲突 → 长协受不可抗力影响 → 二季度后能源价格反弹"},
    {"style": "p", "text": "和中石化对比：广汇是小弹性周期股，赌成翻倍、赌输腰斩；中石化是巨型旧经济，温和上涨与高股息熬。"},

    {"style": "h3", "text": "5. 康美药业（600518）—— 1.69 元不是便宜，是 PB 3.2 倍"},
    {"style": "bullet", "text": "[警讯] PB 3.2 是这 7 只里的怪胎（每股净资产仅 0.44 元）"},
    {"style": "bullet", "text": "[警讯] 2026 Q1 由盈转亏，2025 全年净利率仅 0.24%"},
    {"style": "bullet", "text": "[警讯] 每股未分配利润 -1.56 元（多年亏损坑没填完）"},
    {"style": "p", "text": "结论非常直接：除非你是重组博弈高手，否则别碰。低价股的特点是 99% 时间不动、1% 时间靠消息暴动，散户进去 90% 接最后一棒。"},

    {"style": "h3", "text": "6. 京沪高铁（601816）—— 中国最稳的现金流之一"},
    {"style": "bullet", "text": "[利好] 营收 +2.1%、净利 +3.2%、Q1 +6.0%（慢但稳）"},
    {"style": "bullet", "text": "[利好] 经营现金流 212 亿、分红 75 亿"},
    {"style": "bullet", "text": "[利好] 京福安徽公司首次盈利（增量价值）"},
    {"style": "bullet", "text": "[警讯] 商务出行结构性减少（视频会议替代）"},
    {"style": "bullet", "text": "[警讯] 民航低价 + 新能源车分流中短途"},
    {"style": "p", "text": "巴菲特会买的那种公司——护城河无可挑战，现金流像收水电费。但缺点是再无想象空间，年化 8-10% 是合理预期。"},

    {"style": "h3", "text": "7. 紫金矿业（601899）—— 7 只里唯一真正的成长股"},
    {"style": "bullet", "text": "[利好] 2025 净利 +61.5%、ROE 27.9%（消费股都望尘莫及）"},
    {"style": "bullet", "text": "[利好] 铜 +10.6%、金 +17.3%、锂 +371%（最大预期差）"},
    {"style": "bullet", "text": "[利好] 高管增持 + 大股东增持（强信号）"},
    {"style": "bullet", "text": "[警讯] 业绩高度依赖商品价格"},
    {"style": "bullet", "text": "[警讯] 海外矿山地缘风险（刚果金、塞尔维亚）"},
    {"style": "p", "text": "和中石化的差异：紫金资产是真正能升值的（金、铜储量随通胀涨），中石化资产是被时代抛弃的。锂业务是最大看点。"},

    # ----------------------------------------------------------
    {"style": "h2", "text": "三、横向 PK：估值含金量"},
    {"style": "p", "text": "光看 PE 不够，要看 PE / 增速 的性价比（PEG 风格表）："},
    {"style": "bullet", "text": "招商银行 PE 6.9 / 增速 +3% / PEG 2.3 —— 不算便宜（增速太慢）"},
    {"style": "bullet", "text": "紫金矿业 PE 15.3 / 增速 +63% / PEG 0.24 —— 最便宜"},
    {"style": "bullet", "text": "京沪高铁 PE 18.0 / 增速 +5% / PEG 3.6 —— 偏贵"},
    {"style": "bullet", "text": "海康威视 PE 20.4 / 增速 +13~19% / PEG 1.3 —— 合理"},
    {"style": "bullet", "text": "东阿阿胶 PE 20.0 / 增速 +13~18% / PEG 1.3 —— 合理"},
    {"style": "bullet", "text": "广汇能源 PE ~25 / 低基数博弈 —— 当前不便宜"},
    {"style": "bullet", "text": "康美药业 N/A —— 无法估值"},
    {"style": "quote", "text": "纯估值角度：紫金矿业性价比最突出。但 PEG 0.24 也意味着市场不信增速能维持——便宜是有原因的。"},

    # ----------------------------------------------------------
    {"style": "h2", "text": "四、最重要的横向比较：现金流质量"},
    {"style": "bullet", "text": "海康威视：2025 全年经营现金流 +91% —— 极好"},
    {"style": "bullet", "text": "东阿阿胶：22.9 亿，+5.5% —— 稳定"},
    {"style": "bullet", "text": "京沪高铁：212 亿，+5.7% —— 稳定"},
    {"style": "bullet", "text": "紫金矿业：高 ROE 体现 —— 稳定"},
    {"style": "bullet", "text": "广汇能源：仍正向但绝对值在缩 —— 警惕"},
    {"style": "bullet", "text": "康美药业：弱 —— 不健康"},
    {"style": "p", "text": "强对比：之前分析的中石化 Q1 经营现金流 -55.6 亿（由正转负），这 7 只里没一个出现这种崩塌——说明这 7 只整体健康度明显高于中石化。"},

    # ----------------------------------------------------------
    {"style": "h2", "text": "五、组合配置建议"},

    {"style": "h3", "text": "组合 A：稳健红利型（年化目标 6-10%）"},
    {"style": "bullet", "text": "招商银行 40%（高股息打底）"},
    {"style": "bullet", "text": "京沪高铁 30%（现金流稳定）"},
    {"style": "bullet", "text": "东阿阿胶 20%（消费防御）"},
    {"style": "bullet", "text": "现金/货基 10%"},
    {"style": "p", "text": "特点：股息率综合 4%+，波动小，适合想跑赢理财但不想心跳过速的人。"},

    {"style": "h3", "text": "组合 B：成长进取型（年化目标 15-25%，波动大）"},
    {"style": "bullet", "text": "紫金矿业 40%（核心成长，但要扛波动）"},
    {"style": "bullet", "text": "海康威视 30%（科技消费双属性）"},
    {"style": "bullet", "text": "招商银行 20%（防御打底）"},
    {"style": "bullet", "text": "现金/货基 10%"},
    {"style": "p", "text": "特点：进攻性强，但要做好紫金可能回撤 20%+ 的心理准备。"},

    {"style": "h3", "text": "组合 C：均衡型（最适合大多数人）"},
    {"style": "bullet", "text": "紫金矿业 20%（成长）"},
    {"style": "bullet", "text": "海康威视 20%（成长 + 防御）"},
    {"style": "bullet", "text": "招商银行 20%（高股息）"},
    {"style": "bullet", "text": "京沪高铁 15%（防御）"},
    {"style": "bullet", "text": "东阿阿胶 10%（消费）"},
    {"style": "bullet", "text": "广汇能源 5%（周期博弈，小仓位）"},
    {"style": "bullet", "text": "现金/货基 10%"},
    {"style": "p", "text": "特点：分散、不押单一行业、年化目标 8-15%。"},

    {"style": "h3", "text": "组合 D：博弈反转型（高风险）"},
    {"style": "bullet", "text": "广汇能源 60%（赌能源价格回升）"},
    {"style": "bullet", "text": "紫金矿业 30%（贵金属对冲）"},
    {"style": "bullet", "text": "现金/货基 10%"},
    {"style": "p", "text": "特点：纯赌周期反转，可能翻倍也可能腰斩，不建议除非有交易经验。"},

    {"style": "h3", "text": "不推荐入任何组合：康美药业"},
    {"style": "p", "text": "3.2 倍 PB + 微利 + 历史窟窿没填完 = 不属于价值投资范畴。"},

    # ----------------------------------------------------------
    {"style": "h2", "text": "六、3 个共性宏观风险"},

    {"style": "h3", "text": "1. 经济修复斜率"},
    {"style": "bullet", "text": "招商银行（信用卡不良 5%+）"},
    {"style": "bullet", "text": "海康威视（PBG 业务 -10%）"},
    {"style": "bullet", "text": "东阿阿胶（消费降级）"},
    {"style": "p", "text": "如果 2026 年经济持续疲软，这三个都会进一步承压。"},

    {"style": "h3", "text": "2. 大宗商品价格"},
    {"style": "bullet", "text": "紫金矿业（金、铜、锂）"},
    {"style": "bullet", "text": "广汇能源（煤、LNG）"},
    {"style": "p", "text": "金价/铜价回调任何 10%，紫金净利可能跌 20%+。"},

    {"style": "h3", "text": "3. 国内政策（地方财政）"},
    {"style": "bullet", "text": "海康威视（PBG 业务）"},
    {"style": "bullet", "text": "京沪高铁（基建关联）"},
    {"style": "p", "text": "地方财政紧张持续，应收账款回款变慢。"},

    # ----------------------------------------------------------
    {"style": "h2", "text": "七、如果必须挑 3 只"},
    {"style": "p", "text": "纯属个人观察，不是建议。"},

    {"style": "h3", "text": "第 1 名：紫金矿业"},
    {"style": "bullet", "text": "真正的成长股（PEG 0.24 全场最低）"},
    {"style": "bullet", "text": "锂业务 +371% 是预期差"},
    {"style": "bullet", "text": "全球矿业格局里少数能进前 10 的中国公司"},
    {"style": "bullet", "text": "资产是真资产（黄金随通胀升值）"},
    {"style": "bullet", "text": "风险点：商品价格波动 + 海外地缘"},

    {"style": "h3", "text": "第 2 名：海康威视"},
    {"style": "bullet", "text": "经营现金流 +91% 是真功夫"},
    {"style": "bullet", "text": "创新业务（机器人、汽车电子）+13.2% 跑得动"},
    {"style": "bullet", "text": "海外业务 +7.5% 抗周期"},
    {"style": "bullet", "text": "市占率护城河仍稳"},
    {"style": "bullet", "text": "风险点：应收账款 + 地缘政策"},

    {"style": "h3", "text": "第 3 名：招商银行"},
    {"style": "bullet", "text": "性价比明牌（PB 0.91 + 股息率 5.1%）"},
    {"style": "bullet", "text": "财富管理 +18.9% 是真增长"},
    {"style": "bullet", "text": "资产质量行业最好"},
    {"style": "bullet", "text": "即使整个银行业平庸，它也是相对最优的"},
    {"style": "bullet", "text": "风险点：净息差持续收窄"},

    {"style": "h3", "text": "淘汰的 4 只"},
    {"style": "bullet", "text": "东阿阿胶：增速放缓 + 100% 派息率（顶部信号）"},
    {"style": "bullet", "text": "京沪高铁：稳但缺乏弹性，更适合配债的人"},
    {"style": "bullet", "text": "广汇能源：周期博弈，普通人玩不动"},
    {"style": "bullet", "text": "康美药业：风险显著大于收益"},

    # ----------------------------------------------------------
    {"style": "h2", "text": "八、9 只全景对比矩阵（含伊利、中石化）"},
    {"style": "bullet", "text": "[真成长 - 强推荐] 紫金矿业、海康威视"},
    {"style": "bullet", "text": "[优质防御 - 中-强] 招商银行、京沪高铁、伊利股份"},
    {"style": "bullet", "text": "[可观察 - 中] 东阿阿胶"},
    {"style": "bullet", "text": "[谨慎博弈 - 弱] 广汇能源"},
    {"style": "bullet", "text": "[价值陷阱嫌疑 - 弱] 中国石化"},
    {"style": "bullet", "text": "[不建议 - 弃] 康美药业"},

    {"style": "quote", "text": "最后提醒：所有这些定性都是基于 2026 年 5 月的截面数据。每季度财报后请重新校准——尤其关注现金流、应收账款、商品价格三条主线。"},
]


# ============================================================
# OOXML 模板（与前两个脚本一致）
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
  <dc:title>7 \u53ea A \u80a1\u6df1\u5ea6\u5206\u6790 + 9 \u53ea\u5168\u666f\u5bf9\u6bd4</dc:title>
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
    output = "/projects/sandbox/untitled/docs/seven_stocks_analysis.docx"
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
