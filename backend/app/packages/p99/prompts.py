"""P99 深度肠道菌群健康管理评估 - 15页生图 Prompt (对齐杨静模板 iOS 风格)"""

PRIMARY_COLOR = "#1A6FD4"
SECONDARY_COLOR = "#2BAE66"
WARNING_COLOR = "#ED7B2F"
DANGER_COLOR = "#E34D59"

PAGES = [
    {"index": 0,  "page_num": "01", "title": "深度肠道健康管理评估报告封面",   "filename": "page_01_cover.png"},
    {"index": 1,  "page_num": "02", "title": "综合评估结论",                  "filename": "page_02_overview.png"},
    {"index": 2,  "page_num": "03", "title": "核心指标仪表盘",                 "filename": "page_03_balance.png"},
    {"index": 3,  "page_num": "04", "title": "GMHI深度解读",                   "filename": "page_04_gmhi.png"},
    {"index": 4,  "page_num": "05", "title": "肠型、多样性与肠龄",             "filename": "page_05_profile.png"},
    {"index": 5,  "page_num": "06", "title": "肠道微生物组分分析",             "filename": "page_06_microbiome.png"},
    {"index": 6,  "page_num": "07", "title": "重点菌属解读",                   "filename": "page_07_bacteria.png"},
    {"index": 7,  "page_num": "08", "title": "疾病与功能风险评估",             "filename": "page_07_risk1.png"},
    {"index": 8,  "page_num": "09", "title": "营养代谢与短链脂肪酸能力",       "filename": "page_09_metabolism.png"},
    {"index": 9,  "page_num": "10", "title": "免疫炎症与症状关联",             "filename": "page_10_immunity.png"},
    {"index": 10, "page_num": "11", "title": "多维综合评估总结",               "filename": "page_11_summary.png"},
    {"index": 11, "page_num": "12", "title": "精准干预方案：饮食与营养",       "filename": "page_12_intervention1.png"},
    {"index": 12, "page_num": "13", "title": "益生菌、生活方式与复评计划",    "filename": "page_13_intervention2.png"},
    {"index": 13, "page_num": "14", "title": "机制科普：肠道菌群如何影响全身健康", "filename": "page_14_axis.png"},
    {"index": 14, "page_num": "15", "title": "长期健康管理建议与免责声明",    "filename": "page_15_final.png"},
]


# ─── Logo (由后处理叠加，这里返回空) ──────────────────────────────
def _logo_block(width=60):
    return ""


# ─── 页眉 ────────────────────────────────────────────────────────
def _header(page_num_str: str, total="15"):
    return (
        f"HEADER: "
        f"TOP-LEFT: logo placeholder area (do not draw logo, leave clean). "
        f"TOP-RIGHT: '深度肠道健康管理评估报告 | 第{page_num_str}/{total}页' color #888 font-size 11px. "
        f"Thin 1px #D0D0D0 divider line below header. "
    )


# ─── 页脚 ────────────────────────────────────────────────────────
def _footer(page: str):
    return (
        f"FOOTER: center '合肥安为康医学检验实验室' color #888 font-size 10px, "
        f"right 'Page {page} of 15' color #888 font-size 10px. "
    )


# ─── 基础风格 ───────────────────────────────────────────────────
def _base_style():
    return (
        "STYLE: iOS clean medical report, pure white background (#FFFFFF), "
        "card bg #FFFFFF with rounded 12px corners and subtle shadow, "
        "text #1A1A1A, "
        f"primary {PRIMARY_COLOR}, secondary {SECONDARY_COLOR}, warning {WARNING_COLOR}, danger {DANGER_COLOR}. "
        "Very light blue-green gradient in page corners optional. "
    )


# ─── AI 洞察卡片 ─────────────────────────────────────────────────
def _ai_insight(text: str, accent_color=SECONDARY_COLOR):
    return (
        f"AI-INSIGHT-CARD: bg #F0F6FA border-left 4px {accent_color} rounded 12px padding 4mm. "
        f"AI icon badge circle {accent_color} top-left of card. "
        f"AI content: '{text}' color #3C3C3C font-size 10px line-height 1.5. "
    )


# ─── 章节标题 ───────────────────────────────────────────────────
def _section_header(num: str, title: str, color=PRIMARY_COLOR):
    return (
        f"SECTION HEADER: '{num}、{title}' font-size 16px bold {color}. "
        f"Blue-green dual-color short underline decoration below title. "
    )


# ─── 风险色 ─────────────────────────────────────────────────────
def _risk_color(level: str) -> str:
    if not level:
        return "#888888"
    if "高" in level:
        return DANGER_COLOR
    if "中" in level or "注意" in level or "预警" in level:
        return WARNING_COLOR
    if "低" in level or "正常" in level:
        return SECONDARY_COLOR
    return PRIMARY_COLOR


# ─── 渲染入口 ───────────────────────────────────────────────────
def render_prompt(idx: int, ctx: dict) -> str:
    fns = [
        _page_cover, _page_overview, _page_balance,
        _page_gmhi, _page_profile, _page_microbiome,
        _page_bacteria, _page_risk1, _page_metabolism,
        _page_immunity, _page_summary, _page_intervention1,
        _page_intervention2, _page_axis, _page_final,
    ]
    if 0 <= idx < len(fns):
        return fns[idx](ctx)
    return ""


# ═══════════════════════════════════════════════════════════════
# 第01页：封面
# ═══════════════════════════════════════════════════════════════
def _page_cover(ctx: dict) -> str:
    name    = ctx.get("NAME", "未知")
    gender  = ctx.get("GENDER", "未知")
    age     = ctx.get("AGE", "未知")
    date    = ctx.get("REPORT_DATE", "2026年")
    sample  = ctx.get("SAMPLE_ID", "-")
    company = ctx.get("COMPANY_NAME", "合肥安为康医学检验")
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"TOP-LEFT: logo placeholder area (do not draw logo). "
        f"CENTER-TOP: main title '深度肠道健康管理评估报告' font-size 24px bold {PRIMARY_COLOR} center-align. "
        f"蓝色细装饰线 below title. "
        f"SUBTITLE: '基于肠道菌群与微生态数据的精准健康管理评估' color #888 font-size 12px center. "
        f"PAGE-CENTER: 高质量3D肠道微生态科技插画, 蓝白半透明质感, 周围有绿色菌群粒子光晕和科技曲线. "
        f"CENTER-LOWER: 白色圆角信息卡, rounded 16px, shadow, padding 6mm. "
        f"Patient info card (双列布局): "
        f"  左列: 姓名 {name} | 性别 {gender} | 年龄 {age}岁. "
        f"  右列: 报告类型 深度肠道健康管理评估 | 样本编号 {sample} | 评估日期 {date}. "
        f"CARD bottom: '本报告仅供健康管理参考，不作为临床诊断依据。' color #888 font-size 9px center. "
        f"Ensure all text is rendered clearly in Chinese."
    )


# ═══════════════════════════════════════════════════════════════
# 第02页：综合评估结论
# ═══════════════════════════════════════════════════════════════
def _page_overview(ctx: dict) -> str:
    gmhi      = ctx.get("GMHI", "-")
    gmhi_s    = ctx.get("GMHI_STATUS", "-")
    gmhi_c    = ctx.get("GMHI_COLOR", WARNING_COLOR)
    gut_age   = ctx.get("GUT_AGE", "-")
    real_age  = ctx.get("AGE", "-")
    gut_level = ctx.get("GUT_RISK_LEVEL", "-")
    be        = ctx.get("BE_INDEX", "-")
    be_s      = ctx.get("BE_STATUS", "-")
    enterotype = ctx.get("ENTEROTYPE", "-")
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('02')}"
        f"{_section_header('一', '综合评估结论', PRIMARY_COLOR)}"
        f"副标题: '以GMHI、肠龄、菌群平衡指数与风险评分形成整体健康管理画像' color #888 font-size 10px margin-bottom 4mm. "
        f"TWO-COLUMN layout. "
        f"LEFT CARD (white rounded 16px shadow, padding 5mm): "
        f"  '核心判断' title font-size 13px bold {PRIMARY_COLOR} margin-bottom 3mm. "
        f"  Large GMHI number '{gmhi}' font-size 48px bold {gmhi_c} center. "
        f"  GMHI status badge: '{gmhi_s}' bg {gmhi_c} white font-size 11px padding 2px 10px rounded-full. "
        f"  '肠龄{gut_age}岁 / 时序年龄{real_age}岁' font-size 11px color #555 margin-top 2mm. "
        f"RIGHT CARD (white rounded 16px shadow, padding 5mm): "
        f"  '管理优先级' title font-size 13px bold {PRIMARY_COLOR} margin-bottom 3mm. "
        f"  Priority items as icon+text list: "
        f"  • 代谢风险: {gut_level} "
        f"  • 肠道炎症相关风险 "
        f"  • 心血管相关风险 "
        f"  • 睡眠神经调节风险. "
        f"FULL-WIDTH AI-INSIGHT-CARD: bg #F0F6FA border-left 4px {PRIMARY_COLOR} rounded 12px padding 5mm margin-top 4mm. "
        f"  'AI健康管理洞察：整体菌群生态处于{gmhi_s}水平，建议12周综合干预与阶段复盘。"
        f"肠龄{gut_age}岁提示肠道生态修复需优先关注。' "
        f"{_footer('2')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ═══════════════════════════════════════════════════════════════
# 第03页：核心指标仪表盘
# ═══════════════════════════════════════════════════════════════
def _page_balance(ctx: dict) -> str:
    gmhi      = ctx.get("GMHI", "-")
    gmhi_s    = ctx.get("GMHI_STATUS", "-")
    gmhi_c    = ctx.get("GMHI_COLOR", WARNING_COLOR)
    enterotype = ctx.get("ENTEROTYPE", "-")
    shannon   = ctx.get("SHANNON_INDEX", "-")
    shannon_s = ctx.get("SHANNON_STATUS", "-")
    gut_age   = ctx.get("GUT_AGE", "-")
    be        = ctx.get("BE_INDEX", "-")
    be_s      = ctx.get("BE_STATUS", "-")
    fb        = ctx.get("FB_RATIO", "-")
    age_diff  = ctx.get("AGE_DEVIATION", "-")
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('03')}"
        f"{_section_header('二', '核心指标仪表盘', PRIMARY_COLOR)}"
        f"副标题: '将关键结果转化为可执行的健康管理线索' color #888 font-size 10px margin-bottom 4mm. "
        f"TWO-COLUMN layout. "
        f"LEFT: Large SEMICIRCULAR GAUGE, GMHI {gmhi} center, segmented color bands (green→orange→red), "
        f"status label '{gmhi_s}' below gauge, {gmhi_c} accent color. "
        f"RIGHT: Indicator explanation card, white rounded 12px shadow padding 4mm. "
        f"  '肠道菌群健康指数 (GMHI)：综合评估菌群结构与功能偏离程度，54分以上为理想状态。' "
        f"4 CORE INDICATOR CARDS (2x2 grid, white rounded 12px shadow): "
        f"CARD1: '肠型' value '{enterotype}' sub '主要菌属型'. "
        f"CARD2: '多样性' value '{shannon}' sub '({shannon_s})'. "
        f"CARD3: '肠龄' value '{gut_age}岁' sub '菌群年龄评估'. "
        f"CARD4: '定植抗力' value '{be}' sub '({be_s})'. "
        f"{_footer('3')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ═══════════════════════════════════════════════════════════════
# 第04页：GMHI深度解读
# ═══════════════════════════════════════════════════════════════
def _page_gmhi(ctx: dict) -> str:
    gmhi      = ctx.get("GMHI", "-")
    gmhi_s    = ctx.get("GMHI_STATUS", "-")
    gmhi_c    = ctx.get("GMHI_COLOR", WARNING_COLOR)
    gmhi_score = ctx.get("GMHI_SCORE", 3)
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('04')}"
        f"{_section_header('三', 'GMHI深度解读', PRIMARY_COLOR)}"
        f"副标题: '肠道菌群健康指数反映整体微生态偏离程度' color #888 font-size 10px margin-bottom 4mm. "
        f"TWO-COLUMN layout. "
        f"LEFT: Large SEMICIRCULAR GMHI GAUGE, value {gmhi} in center font-size 56px bold {gmhi_c}, "
        f"gauge arc filled {gmhi_c}, label '健康风险{gmhi_s}' below. "
        f"RIGHT: Result explanation card, white rounded 12px shadow padding 5mm. "
        f"  'GMHI {gmhi}，处于{gmhi_s}范围，提示菌群结构存在一定偏离。"
        f"建议增加膳食纤维和发酵食物，关注炎症与代谢风险，4—12周动态复评。' "
        f"FULL-WIDTH PROGRESS BAR: '菌群健康指数' label, segmented bar with {gmhi_c} fill, "
        f"scale 0-100 labeled. "
        f"3 HEALTH MANAGEMENT SUGGESTION CARDS (horizontal row, white rounded 12px shadow): "
        f"CARD1: icon 📈 | '增加膳食纤维和发酵食物摄入'. "
        f"CARD2: icon ⚠️ | '关注炎症与代谢风险指标'. "
        f"CARD3: icon 🔄 | '4—12周动态复评跟踪'. "
        f"{_footer('4')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ═══════════════════════════════════════════════════════════════
# 第05页：肠型、多样性与肠龄
# ═══════════════════════════════════════════════════════════════
def _page_profile(ctx: dict) -> str:
    enterotype = ctx.get("ENTEROTYPE", "-")
    shannon   = ctx.get("SHANNON_INDEX", "-")
    shannon_s = ctx.get("SHANNON_STATUS", "-")
    gut_age   = ctx.get("GUT_AGE", "-")
    real_age  = ctx.get("AGE", "-")
    age_diff  = ctx.get("AGE_DEVIATION", "-")
    fb        = ctx.get("FB_RATIO", "-")
    be        = ctx.get("BE_INDEX", "-")
    be_s      = ctx.get("BE_STATUS", "-")
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('05')}"
        f"{_section_header('四', '肠型、多样性与肠龄', PRIMARY_COLOR)}"
        f"副标题: '肠型特征、多样性水平与肠道年龄综合评估' color #888 font-size 10px margin-bottom 4mm. "
        f"3 PARALLEL CORE CARDS (white rounded 16px shadow, equal width): "
        f"CARD1: "
        f"  '肠型' title font-size 13px bold {PRIMARY_COLOR}. "
        f"  Large value '{enterotype}' font-size 14px bold. "
        f"  '提示与高碳水/植物性膳食模式相关' font-size 9px color #666. "
        f"CARD2: "
        f"  '菌群多样性' title font-size 13px bold {WARNING_COLOR}. "
        f"  Large value '{shannon}' font-size 28px bold {WARNING_COLOR}. "
        f"  Status badge '{shannon_s}' bg {WARNING_COLOR} white font-size 10px rounded-full. "
        f"  '建议提高食物种类与可发酵纤维摄入' font-size 9px color #666. "
        f"CARD3: "
        f"  '肠道年龄' title font-size 13px bold {WARNING_COLOR}. "
        f"  Large value '{gut_age}岁' font-size 28px bold. "
        f"  '高于实际年龄{real_age}岁 {age_diff}岁' font-size 10px color {WARNING_COLOR}. "
        f"  '提示生态修复优先级上升' font-size 9px color #666. "
        f"REFERENCE METRICS: bg #F0F6FA rounded 12px padding 4mm margin-top 4mm. "
        f"  'F/B比值: {fb} | B/E指数: {be}({be_s})' font-size 10px color #555. "
        f"  'F/B反映能量摄取与代谢负担；B/E反映定植抗力与微生态防御网络。' "
        f"{_footer('5')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ═══════════════════════════════════════════════════════════════
# 第06页：肠道微生物组分分析
# ═══════════════════════════════════════════════════════════════
def _page_microbiome(ctx: dict) -> str:
    enterotype = ctx.get("ENTEROTYPE", "-")
    phyla = ctx.get("PHYLA_TEXT", "待检测")
    genera = ctx.get("GENERA_TEXT", "待检测")
    top_phyla  = ctx.get("TOP_PHYLA", [])
    top_genera = ctx.get("TOP_GENERA", [])
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('06')}"
        f"{_section_header('五', '肠道微生物组分分析', PRIMARY_COLOR)}"
        f"副标题: '门级与属级结构提示以粪杆菌属和普拉沃菌属为重要特征' color #888 font-size 10px margin-bottom 4mm. "
        f"TWO-COLUMN layout. "
        f"LEFT CARD (white rounded 16px shadow): '门级组成' title font-size 13px bold {PRIMARY_COLOR} margin-bottom 3mm. "
        f"  PIE/DONUT chart 4-5 slices, colors {PRIMARY_COLOR}/{SECONDARY_COLOR}/{WARNING_COLOR}/{DANGER_COLOR}/#888. "
        f"  Legend: {phyla}. "
        f"RIGHT CARD (white rounded 16px shadow): '属级TOP特征' title font-size 13px bold {PRIMARY_COLOR} margin-bottom 3mm. "
        f"  HORIZONTAL BAR CHART, top 10 genera, rounded bar ends. "
        f"  Legend: {genera}. "
        f"ENTEROTYPE BADGE: bg #E8F4F9 rounded-full padding 3px 12px color {PRIMARY_COLOR} font-size 10px display inline-block. "
        f"  '肠型: {enterotype}'. "
        f"INTERPRETATION: font-size 9px color #666 margin-top 3mm. "
        f"  '主体由厚壁菌门与拟杆菌门构成，与肠型{enterotype}一致；粪杆菌属与普拉梭菌是保护因素。' "
        f"{_footer('6')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ═══════════════════════════════════════════════════════════════
# 第07页：重点菌属解读
# ═══════════════════════════════════════════════════════════════
def _page_bacteria(ctx: dict) -> str:
    faecalb   = ctx.get("FAECALIBACTERIUM", "未检出")
    prausnitz = ctx.get("PRAUSNITZII", "未检出")
    bifido    = ctx.get("BIFIDOBACTERIUM", "未检出")
    beneficial = ctx.get("BENEFICIAL_BACTERIA", [])
    harmful   = ctx.get("HARMFUL_BACTERIA", [])
    neutral   = ctx.get("NEUTRAL_BACTERIA", [])
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('07')}"
        f"{_section_header('六', '重点菌属解读', PRIMARY_COLOR)}"
        f"副标题: '有益菌、条件致病菌与中性菌专项分析' color #888 font-size 10px margin-bottom 4mm. "
        f"3 GROUP CARDS (white rounded 16px shadow): "
        f"GROUP1 (green left-border 4px {SECONDARY_COLOR}): "
        f"  '有益菌' icon ✓ title font-size 13px bold {SECONDARY_COLOR}. "
        f"  '粪杆菌属/普拉梭菌: {faecalb} — 良好，是抗炎和短链脂肪酸丁酸的重要来源'. "
        f"  '双歧杆菌总属: {bifido} — 正常但亚型不均衡，多种双歧杆菌亚型偏低'. "
        f"GROUP2 (orange left-border 4px {WARNING_COLOR}): "
        f"  '条件致病菌' icon ⚠ title font-size 13px bold {WARNING_COLOR}. "
        f"  '大肠埃希菌、肺炎克雷伯菌等需关注生态平衡'. "
        f"GROUP3 (blue left-border 4px {PRIMARY_COLOR}): "
        f"  '中性菌' icon ○ title font-size 13px bold {PRIMARY_COLOR}. "
        f"  '中性菌反映膳食模式与生态背景，与肠型特征一致'. "
        f"MANAGEMENT HINT CARD: bg #F0F6FA rounded 12px padding 4mm margin-top 3mm. "
        f"  '管理提示：通过膳食纤维、益生元、规律作息降低生态扰动，避免将风险写成诊断。' "
        f"{_footer('7')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ═══════════════════════════════════════════════════════════════
# 第08页：疾病与功能风险评估
# ═══════════════════════════════════════════════════════════════
def _page_risk1(ctx: dict) -> str:
    risks = ctx.get("DISEASE_RISKS", [])
    gut_level  = ctx.get("GUT_RISK_LEVEL", "-")
    gut_score  = ctx.get("GUT_RISK_SCORE", 3)
    gut_c      = _risk_color(gut_level)
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('08')}"
        f"{_section_header('七', '疾病与功能风险评估', PRIMARY_COLOR)}"
        f"副标题: '风险提示不等同于临床诊断，应结合症状和医学指标综合判断' color #888 font-size 10px margin-bottom 4mm. "
        f"COMPREHENSIVE RISK LEVEL CARD: large centered card, bg white rounded 16px shadow padding 6mm margin-bottom 4mm. "
        f"  '综合风险等级' label font-size 12px color #666. "
        f"  '{gut_level}' value font-size 32px bold {gut_c}. "
        f"RISK MATRIX: 2x2 grid of cards (white rounded 12px shadow). "
        f"CARD1: '代谢风险' | level '{gut_level}' | color {gut_c} | '与肠道菌群代谢功能相关'. "
        f"CARD2: '心血管相关风险' | '关注' | color {WARNING_COLOR} | '与菌群代谢产物相关'. "
        f"CARD3: '肠道炎症相关风险' | '注意' | color {WARNING_COLOR} | '与屏障功能相关'. "
        f"CARD4: '睡眠神经调节风险' | '关注' | color {WARNING_COLOR} | '与肠脑轴相关'. "
        f"COMPLIANCE: font-size 9px color #888 margin-top 3mm. "
        f"  '⚠️ 风险评估不等同于临床诊断，结果仅供健康管理参考。' "
        f"{_footer('8')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ═══════════════════════════════════════════════════════════════
# 第09页：营养代谢与短链脂肪酸能力
# ═══════════════════════════════════════════════════════════════
def _page_metabolism(ctx: dict) -> str:
    vb    = ctx.get("VB_STATUS", "正常")
    scfa  = ctx.get("SCFA_STATUS", "正常")
    vk    = ctx.get("VK_STATUS", "正常")
    neuro = ctx.get("NEURO_STATUS", "正常")
    macro = ctx.get("MACRO_STATUS", "正常")
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('09')}"
        f"{_section_header('八', '营养代谢与短链脂肪酸能力', PRIMARY_COLOR)}"
        f"副标题: '宏量营养素、短链脂肪酸、维生素、神经递质综合评估' color #888 font-size 10px margin-bottom 4mm. "
        f"2x3 METABOLISM GRID (white rounded 12px shadow): "
        f"CARD1: '宏量营养素代谢' value '{macro}' sub '碳水/蛋白/脂肪均正常'. "
        f"CARD2: '短链脂肪酸(SCFA)' value '{scfa}' sub '乙酸、丙酸、丁酸、戊酸均正常'. "
        f"CARD3: '神经递质合成' value '{neuro}' sub '多巴胺、GABA、血清素均正常'. "
        f"CARD4: '维生素K族' value '{vk}' sub 'K1与K2偏低，需重点补充'. "
        f"CARD5: 'B族维生素' value '{vb}' sub '大多正常'. "
        f"CARD6: '矿物质吸收' value '正常' sub '镁、硒、铁吸收基础良好'. "
        f"FOCUS CARD: bg #FFF3E0 border-left 4px {WARNING_COLOR} rounded 12px padding 4mm margin-top 3mm. "
        f"  '重点关注：维生素K1与K2偏低，增加深绿叶菜、纳豆/发酵豆制品；如服用抗凝药物应先咨询医生。' "
        f"{_footer('9')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ═══════════════════════════════════════════════════════════════
# 第10页：免疫炎症与症状关联
# ═══════════════════════════════════════════════════════════════
def _page_immunity(ctx: dict) -> str:
    imm_score  = ctx.get("IMMUNITY_SCORE", "-")
    anti_score = ctx.get("ANTI_SCORE", "-")
    barrier_s  = ctx.get("BARRIER_STATUS", "正常")
    imm_s      = ctx.get("IMMUNITY_STATUS", "正常")
    anti_s     = ctx.get("ANTI_STATUS", "正常")
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('10')}"
        f"{_section_header('九', '免疫炎症与症状关联', SECONDARY_COLOR)}"
        f"副标题: '将鼻塞、流涕、记忆力下降与肠道黏膜免疫联动分析' color #888 font-size 10px margin-bottom 4mm. "
        f"TWO LARGE GAUGE CARDS (white rounded 16px shadow): "
        f"CARD1: '肠道免疫力' large value '{imm_score}' sub '参考范围10-20' "
        f"color {SECONDARY_COLOR}, semicircular gauge fill. "
        f"CARD2: '抗炎能力' large value '{anti_score}' sub '参考范围0.5-3' "
        f"color {PRIMARY_COLOR}, semicircular gauge fill. "
        f"STATUS BADGES (horizontal row, margin-top 4mm): "
        f"BADGE1: '肠道屏障' value '{barrier_s}' bg #E8F5E9 color {SECONDARY_COLOR} rounded-full padding 3px 12px. "
        f"BADGE2: '免疫力' value '{imm_s}' bg #E8F5E9 color {SECONDARY_COLOR} rounded-full padding 3px 12px. "
        f"BADGE3: '抗炎能力' value '{anti_s}' bg #E8F5E9 color {SECONDARY_COLOR} rounded-full padding 3px 12px. "
        f"MECHANISM ARROW DIAGRAM: horizontal flow '菌群失衡 → 屏障压力 → 免疫反应 → 症状表现'. "
        f"ADVICE CARD: bg #F0F6FA rounded 12px padding 4mm margin-top 3mm. "
        f"  '调节建议：抗炎饮食、充足睡眠、适度运动；必要时咨询医学专业人员。' "
        f"{_footer('10')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ═══════════════════════════════════════════════════════════════
# 第11页：多维综合评估总结
# ═══════════════════════════════════════════════════════════════
def _page_summary(ctx: dict) -> str:
    gmhi      = ctx.get("GMHI", "-")
    gmhi_s    = ctx.get("GMHI_STATUS", "-")
    gut_level = ctx.get("GUT_RISK_LEVEL", "-")
    gut_age   = ctx.get("GUT_AGE", "-")
    fb        = ctx.get("FB_RATIO", "-")
    be        = ctx.get("BE_INDEX", "-")
    gut_c     = _risk_color(gut_level)
    priorities = ctx.get("PRIORITY_LIST", [
        "第一优先级：提升菌群多样性与生态韧性",
        "第二优先级：修复定植抗力与益生菌结构",
        "第三优先级：管理代谢与肠肝轴风险",
        "第四优先级：改善睡眠与肠脑轴",
        "第五优先级：补足维生素K族与黏膜营养",
    ])
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('11')}"
        f"{_section_header('十', '多维综合评估总结', PRIMARY_COLOR)}"
        f"副标题: '风险等级、关键矛盾、管理目标与闭环策略' color #888 font-size 10px margin-bottom 4mm. "
        f"FULL-WIDTH SUMMARY CARD: gradient border {PRIMARY_COLOR} to {SECONDARY_COLOR} rounded 16px padding 6mm margin-bottom 4mm. "
        f"  '综合风险等级' label font-size 12px color #666 center. "
        f"  '{gut_level}' value font-size 28px bold {gut_c} center. "
        f"  KEY METRICS row: GMHI {gmhi}({gmhi_s}) | 肠龄{gut_age}岁 | F/B {fb} | B/E {be}. "
        f"3-COLUMN RESULT SUMMARY (white rounded 12px shadow, margin-top 4mm): "
        f"COL1: '风险' | '代谢和炎症风险需关注'. "
        f"COL2: '机制' | '菌群生态偏离，定植抗力不足'. "
        f"COL3: '行动' | '12周干预计划，综合管理'. "
        f"ONE SENTENCE CONCLUSION: font-size 12px bold {PRIMARY_COLOR} margin-top 4mm. "
        f"  '当前重点：恢复菌群多样性、降低炎症压力、优化代谢稳态。' "
        f"{_footer('11')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ═══════════════════════════════════════════════════════════════
# 第12页：精准干预方案：饮食与营养
# ═══════════════════════════════════════════════════════════════
def _page_intervention1(ctx: dict) -> str:
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('12')}"
        f"{_section_header('十一', '精准干预方案：饮食与营养', SECONDARY_COLOR)}"
        f"副标题: '以12周为周期，逐步修复微生态与代谢稳态' color #888 font-size 10px margin-bottom 4mm. "
        f"TWO-COLUMN DIET PLAN: "
        f"LEFT CARD (white rounded 16px shadow, green top-border 4px {SECONDARY_COLOR}): "
        f"  '抗炎饮食方案' title font-size 13px bold {SECONDARY_COLOR}. "
        f"  '增加Omega-3（深海鱼、亚麻籽）、多色蔬果；减少加工食品、高糖高脂饮食。'. "
        f"  Meal icon + text: "
        f"  '早餐: 高纤谷物+优质蛋白' "
        f"  '午餐: 多色蔬菜+豆类' "
        f"  '晚餐: 控制精制碳水+优质脂肪'. "
        f"RIGHT CARD (white rounded 16px shadow, blue top-border 4px {PRIMARY_COLOR}): "
        f"  '膳食纤维补充方案' title font-size 13px bold {PRIMARY_COLOR}. "
        f"  '每天≥30g，多样化全谷物、豆类、菌菇、海藻、浆果和坚果'. "
        f"  '每周摄入20-30种植物性食材'. "
        f"FOOD LISTS: two rows margin-top 4mm. "
        f"GREEN ROW: '✅ 推荐: 全谷物、豆类、深绿叶菜、深海鱼、发酵食物、坚果、浆果' color {SECONDARY_COLOR}. "
        f"RED ROW: '❌ 避免: 高糖高脂、酒精、辛辣刺激、加工食品、精制碳水' color {DANGER_COLOR}. "
        f"{_footer('12')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ═══════════════════════════════════════════════════════════════
# 第13页：益生菌、生活方式与复评计划
# ═══════════════════════════════════════════════════════════════
def _page_intervention2(ctx: dict) -> str:
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('13')}"
        f"{_section_header('十二', '益生菌、生活方式与复评计划', PRIMARY_COLOR)}"
        f"副标题: '益生菌/益生元策略、运动、睡眠、压力管理与复查计划' color #888 font-size 10px margin-bottom 4mm. "
        f"TWO-COLUMN layout. "
        f"LEFT CARD (white rounded 16px shadow, green left-border 4px {SECONDARY_COLOR}): "
        f"  '益生菌与益生元策略' title font-size 13px bold {SECONDARY_COLOR} margin-bottom 3mm. "
        f"  '双歧杆菌: 10-20B CFU/日，恢复定植抗力，抑制致病菌'. "
        f"  '乳杆菌: 5-10B CFU/日，改善肠道屏障，减少炎症'. "
        f"  '益生元: 低聚果糖、菊粉，每日5-10g，喂养有益菌'. "
        f"RIGHT CARD (white rounded 16px shadow, blue left-border 4px {PRIMARY_COLOR}): "
        f"  '运动与生活方式' title font-size 13px bold {PRIMARY_COLOR} margin-bottom 3mm. "
        f"  '每周150分钟中等强度有氧运动+力量训练'. "
        f"  '固定睡眠节律，减少熬夜，肠道昼夜节律维护'. "
        f"  '正念冥想/深呼吸，每日10分钟减压'. "
        f"REVIEW PLAN CARD: bg #E8F4F9 border-left 4px {PRIMARY_COLOR} rounded 12px padding 5mm margin-top 4mm. "
        f"  '复查计划: 第4周执行复盘 | 第8周调整方案 | 第12周进行阶段复评'. "
        f"  '若出现明显症状应咨询医生。' "
        f"{_footer('13')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ═══════════════════════════════════════════════════════════════
# 第14页：机制科普
# ═══════════════════════════════════════════════════════════════
def _page_axis(ctx: dict) -> str:
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('14')}"
        f"{_section_header('十三', '机制科普：肠道菌群如何影响全身健康', SECONDARY_COLOR)}"
        f"副标题: '了解肠道菌群如何影响全身健康四大系统' color #888 font-size 10px margin-bottom 4mm. "
        f"FLOWCHART: horizontal mechanism diagram '膳食结构 → 菌群组成 → 短链脂肪酸 → 肠道屏障 → 免疫炎症 → 代谢/心血管/神经睡眠'. "
        f"3 AXIS CARDS (white rounded 16px shadow): "
        f"CARD1 (blue top-border 4px {PRIMARY_COLOR}): "
        f"  '肠脑轴' icon 🧠 title font-size 13px bold {PRIMARY_COLOR}. "
        f"  '肠道菌群合成95%的5-HT前体色氨酸，影响情绪与睡眠；菌群失衡可通过神经递质影响大脑功能。' "
        f"CARD2 (green top-border 4px {SECONDARY_COLOR}): "
        f"  '肠肝轴' icon 🫀 title font-size 13px bold {SECONDARY_COLOR}. "
        f"  '肠道屏障受损导致内毒素入血，加重肝脏代谢负担；NAFLD、高脂血症等与肠肝轴紊乱密切相关。' "
        f"CARD3 (orange top-border 4px {WARNING_COLOR}): "
        f"  '肠免疫轴' icon 🛡 title font-size 13px bold {WARNING_COLOR}. "
        f"  '肠道炎症通过免疫途径影响全身；自身免疫性肝炎、IgA肾病等与肠黏膜免疫异常相关。' "
        f"ASSOCIATION CARD: bg #F0F6FA rounded 12px padding 4mm margin-top 3mm. "
        f"  '本次结果与NAFLD风险、失眠风险、免疫调控的关联均可追溯至上述机制。' "
        f"{_footer('14')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ═══════════════════════════════════════════════════════════════
# 第15页：长期健康管理建议与免责声明
# ═══════════════════════════════════════════════════════════════
def _page_final(ctx: dict) -> str:
    phone   = ctx.get("COMPANY_PHONE", "400-158-1959")
    company = ctx.get("COMPANY_NAME", "合肥安为康医学检验")
    address = ctx.get("COMPANY_ADDRESS", "合肥市庐阳区临泉路7266号安创大楼")
    website = ctx.get("COMPANY_WEBSITE", "www.anweikang.com")
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_logo_block(width=50)}"
        f"TOP-RIGHT: '第15/15页' color #888 font-size 11px. "
        f"灰色细横线 below header. "
        f"CENTER TITLE: '长期健康管理建议与免责声明' font-size 20px bold {PRIMARY_COLOR} center-align margin-bottom 2mm. "
        f"SUBTITLE: '科学管理 · 定期监测 · 健康相伴' color #888 font-size 11px margin-bottom 6mm. "
        f"3 ACTION CARDS (stacked vertical, white rounded 12px shadow, margin-bottom 3mm): "
        f"CARD1: icon 📋 title '定期复查' | '肠道菌群检测建议每6-12个月复查，评估干预效果。'. "
        f"CARD2: icon 🔄 title '持续干预' | '根据报告建议调整饮食结构，坚持益生菌补充，建立健康生活方式。'. "
        f"CARD3: icon 🏥 title '临床随访' | '如出现持续消化道症状或指标异常，请及时就医。'. "
        f"CONTACT CARD: bg #F0F6FA rounded 16px padding 6mm margin-top 4mm. "
        f"  '联系我们: {company} | 地址: {address} | 电话: {phone} | 网址: {website}'. "
        f"DISCLAIMER BOX: border-top 2px {DANGER_COLOR} padding-top 4mm margin-top 4mm. "
        f"  '⚠️ 免责声明: 本报告仅供健康管理参考，不作为临床诊断依据。如有健康问题请咨询专业医生。'. "
        f"BRAND BAR: horizontal, left logo placeholder, center vertical divider line, "
        f"right '专业 | 精准 | 诚信 | 创新' color {PRIMARY_COLOR} font-size 10px. "
        f"{_footer('15')}"
        f"Ensure all text is rendered clearly in Chinese. "
        f"Do not draw logo, leave logo areas clean for post-processing overlay."
    )