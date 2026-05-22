"""P99 深度肠道菌群健康管理评估 - 12页生图 Prompt"""

PRIMARY_COLOR = "#0052D9"
SECONDARY_COLOR = "#2BA471"

PAGES = [
    {"index": 0,  "page_num": "01", "title": "评估结果概览与核心指数",    "filename": "page_01_overview.png"},
    {"index": 1,  "page_num": "02", "title": "关键平衡指数分析",          "filename": "page_02_balance.png"},
    {"index": 2,  "page_num": "03", "title": "肠道微生物组精细分析",      "filename": "page_03_microbiome.png"},
    {"index": 3,  "page_num": "04", "title": "疾病风险评估（一）",        "filename": "page_04_risk1.png"},
    {"index": 4,  "page_num": "05", "title": "疾病风险评估（二）",        "filename": "page_05_risk2.png"},
    {"index": 5,  "page_num": "06", "title": "物质代谢与营养素评估",      "filename": "page_06_metabolism.png"},
    {"index": 6,  "page_num": "07", "title": "免疫力与生物学功能解读",    "filename": "page_07_immunity.png"},
    {"index": 7,  "page_num": "08", "title": "多维度综合评估总结",        "filename": "page_08_summary.png"},
    {"index": 8,  "page_num": "09", "title": "精准健康干预方案（一）",    "filename": "page_09_intervention1.png"},
    {"index": 9,  "page_num": "10", "title": "精准健康干预方案（二）",    "filename": "page_10_intervention2.png"},
    {"index": 10, "page_num": "11", "title": "知识科普",                  "filename": "page_11_knowledge.png"},
    {"index": 11, "page_num": "12", "title": "长期建议与免责声明",        "filename": "page_12_final.png"},
]


def _logo_block():
    return (
        "TOP-LEFT: [[LOGO]] logo, width 60px, height 60px, rounded 8px corner. "
    )


def _header(page_num: str):
    return (
        f"HEADER: "
        f"{_logo_block()}"
        f"CENTER: '健康评估报告' color #888 font-size 11px. "
        f"TOP-RIGHT: rounded badge #0052D9 white '{page_num}' font-size 12px bold. "
        f"Thin 3px #0052D9 divider below header. "
    )


def _footer(page: str):
    return (
        f"FOOTER: center '合肥安为康医学检验实验室', "
        f"right 'Page {page} of 12' color #888 font-size 10px. "
    )


def _base_style():
    return (
        "COLOR SCHEME: Primary blue #0052D9, secondary green #2BA471, "
        "card bg #F0F6FA, text #3C3C3C, warning orange #ED7B2F, danger red #E34D59. "
    )


def render_prompt(idx: int, ctx: dict) -> str:
    if idx == 0:
        return _page_overview(ctx)
    if idx == 1:
        return _page_balance(ctx)
    if idx == 2:
        return _page_microbiome(ctx)
    if idx == 3:
        return _page_risk1(ctx)
    if idx == 4:
        return _page_risk2(ctx)
    if idx == 5:
        return _page_metabolism(ctx)
    if idx == 6:
        return _page_immunity(ctx)
    if idx == 7:
        return _page_summary(ctx)
    if idx == 8:
        return _page_intervention1(ctx)
    if idx == 9:
        return _page_intervention2(ctx)
    if idx == 10:
        return _page_knowledge(ctx)
    if idx == 11:
        return _page_final(ctx)
    return ""


# ─── Page 0: 评估结果概览与核心指数 ───────────────────────────────
def _page_overview(ctx: dict) -> str:
    gmhi = ctx.get("GMHI", "-")
    gmhi_status = ctx.get("GMHI_STATUS", "-")
    gmhi_color = ctx.get("GMHI_COLOR", "#888")
    be = ctx.get("BE_INDEX", "-")
    be_status = ctx.get("BE_STATUS", "-")
    be_color = ctx.get("BE_COLOR", "#888")
    dysbiosis = ctx.get("DYSBIOSIS", "-")
    enterotype = ctx.get("ENTEROTYPE", "-")
    gut_score = ctx.get("GUT_RISK_SCORE", "-")
    gut_level = ctx.get("GUT_RISK_LEVEL", "-")
    risk_color = ctx.get("RISK_COLOR", "#888")

    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('01')}"
        f"SECTION HEADER: section number '01' blue badge, title '评估结果概览与核心指数' font-size 16px bold #0052D9. "
        f"MARGIN-BOTTOM: 6mm. "
        f"GMHI DASHBOARD: large semicircular gauge, score {gmhi} center, "
        f"color fill {gmhi_color} for current value, status '{gmhi_status}' below. "
        f"METRIC CARDS ROW: 4 cards side by side. "
        f"CARD1: 'GMHI指数' value '{gmhi}' sub '({gmhi_status})'. "
        f"CARD2: 'B/E指数' value '{be}' sub '{be_status}'. "
        f"CARD3: '肠型' value '{enterotype}' sub '主要菌属'. "
        f"CARD4: '肠道状态' value '{dysbiosis}' sub '菌群结构'. "
        f"RISK GRID: 3 cards. "
        f"CARD: '肠道健康' value '{gut_score}/5' color {risk_color}. "
        f"AI-BOX: gradient #E8F5E9 to #F0F6FA, border-left 5px #2BA471, padding 5mm. "
        f"AI-CONTENT: '肠道菌群{gut_level}，GMHI={gmhi}，B/E指数={be}，{dysbiosis}。'. "
        f"{_footer('1')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ─── Page 1: 关键平衡指数分析 ────────────────────────────────────
def _page_balance(ctx: dict) -> str:
    fb = ctx.get("FB_RATIO", "-")
    be = ctx.get("BE_INDEX", "-")
    be_status = ctx.get("BE_STATUS", "-")
    be_color = ctx.get("BE_COLOR", "#888")

    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('02')}"
        f"SECTION HEADER: '02' green badge, '关键平衡指数分析' font-size 16px bold. "
        f"SUBTITLE: 'F/B指数与B/E指数对比' color #888 font-size 11px margin-bottom 5mm. "
        f"PROGRESS BARS: 2 rows. "
        f"BAR1: label 'F/B比值(厚壁菌/拟杆菌)' value '{fb}' max '3.0', color #0052D9. "
        f"BAR2: label 'B/E指数(定植抗力)' value '{be}' max '2.0', color {be_color}. "
        f"INTERPRETATION BOX: light blue bg #E8F4F9 border-left 5px #0052D9. "
        f"CONTENT: 'F/B比值反映胖瘦平衡；B/E指数={be}（{be_status}），B/E>1为正常，<1表示定植抗力受损。'. "
        f"KNOWLEDGE TIPS: 3 bullet cards. "
        f"{_footer('2')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ─── Page 2: 肠道微生物组精细分析 ────────────────────────────────
def _page_microbiome(ctx: dict) -> str:
    phyla = ctx.get("PHYLA_TEXT", "-")
    genera = ctx.get("GENERA_TEXT", "-")

    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('03')}"
        f"SECTION HEADER: '03' blue badge, '肠道微生物组精细分析' font-size 16px bold. "
        f"SUBTITLE: '门级分布 + 属级TOP10 + 异常菌属' color #888 font-size 11px. "
        f"PHYLUM PIE CHART: labeled pie with 5 slices colored #0052D9/#2BA471/#ED7B2F/#E34D59/#888. "
        f"CONTENT: 'Top phyla: {phyla}'. "
        f"GENUS TABLE: card white rounded 12px shadow, 4 columns. "
        f"HEADER: background #0052D9 white '菌属/拉丁名/丰度/参考'. "
        f"CONTENT: 'Top genera: {genera}'. "
        f"AI-BOX: gradient #E8F5E9 to #F0F6FA, border-left 5px #2BA471. "
        f"AI-CONTENT: '菌群构成以{ctx.get('ENTEROTYPE','-')}为主，优势菌属占比显著。'. "
        f"{_footer('3')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ─── Page 3: 疾病风险评估（一）───────────────────────────────────
def _page_risk1(ctx: dict) -> str:
    risks = ctx.get("DISEASE_RISKS", [])
    items_text = "; ".join([f"{r['disease']}({r['level']})" for r in risks[:5]]) if risks else "暂无数据"

    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('04')}"
        f"SECTION HEADER: '04' blue badge, '疾病风险评估（一）' font-size 16px bold. "
        f"SUBTITLE: '心血管与代谢系统' color #888 font-size 11px. "
        f"RISK CARDS: 3 cards with color-coded left border. "
        f"CARD1: border #E34D59, title '冠心病风险', value '中风险', color #E34D59. "
        f"CARD2: border #ED7B2F, title '脂肪肝风险', value '注意', color #ED7B2F. "
        f"CARD3: border #2BA471, title '代谢综合征', value '低风险', color #2BA471. "
        f"RISK TABLE: full width, card white rounded shadow. "
        f"HEADER: background #0052D9 white '疾病/风险等级/解读'. "
        f"CONTENT: '{items_text}'. "
        f"AI-BOX: gradient #FCE8E8 to #F0F6FA border-left 5px #E34D59. "
        f"AI-CONTENT: '代谢相关风险需关注肠道菌群-肠肝轴调控，建议增加膳食纤维。'. "
        f"{_footer('4')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ─── Page 4: 疾病风险评估（二）───────────────────────────────────
def _page_risk2(ctx: dict) -> str:
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('05')}"
        f"SECTION HEADER: '05' green badge, '疾病风险评估（二）' font-size 16px bold. "
        f"SUBTITLE: '消化、免疫与神经系统' color #888 font-size 11px. "
        f"RISK CARDS: 3 cards. "
        f"CARD1: border #ED7B2F, title '克罗恩病', value '中风险', color #ED7B2F. "
        f"CARD2: border #2BA471, title '肿瘤风险', value '低风险', color #2BA471. "
        f"CARD3: border #0052D9, title '失眠风险', value '注意', color #0052D9. "
        f"INTERPRETATION: gut-brain axis connection, SCFA role in neurotransmitters. "
        f"AI-BOX: gradient #E8F4F9 to #F0F6FA border-left 5px #0052D9. "
        f"AI-CONTENT: '肠道菌群通过肠脑轴影响神经递质合成，睡眠障碍风险需关注肠道调理。'. "
        f"{_footer('5')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ─── Page 5: 物质代谢与营养素评估 ──────────────────────────────
def _page_metabolism(ctx: dict) -> str:
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('06')}"
        f"SECTION HEADER: '06' blue badge, '物质代谢与营养素评估' font-size 16px bold. "
        f"SUBTITLE: '维生素合成 + 神经递质 + 短链脂肪酸' color #888 font-size 11px. "
        f"METABOLISM GRID: 3 columns. "
        f"CARD1: title '维生素B族合成' value '正常' color #2BA471. "
        f"CARD2: title '短链脂肪酸(SCFA)' value '充足' color #2BA471. "
        f"CARD3: title '神经递质前体' value '正常' color #2BA471. "
        f"SCFA DIAGRAM: flow chart dopamine -> HVA and VMA, gradient arrows. "
        f"AI-BOX: gradient #E8F5E9 to #F0F6FA border-left 5px #2BA471. "
        f"AI-CONTENT: '短链脂肪酸合成能力正常，为肠道免疫屏障和能量供应提供保障。'. "
        f"{_footer('6')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ─── Page 6: 免疫力与生物学功能解读 ────────────────────────────
def _page_immunity(ctx: dict) -> str:
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('07')}"
        f"SECTION HEADER: '07' green badge, '免疫力与生物学功能解读' font-size 16px bold. "
        f"SUBTITLE: '肠道免疫力 + 抗炎能力深度解读' color #888 font-size 11px. "
        f"SEMICIRCLE GAUGE: gut immunity score 16.08 max 20, fill #2BA471. "
        f"SEMICIRCLE GAUGE2: anti-inflammatory score 1.58 max 3, fill #0052D9. "
        f"INTERPRETATION CARDS: 2 cards. "
        f"CARD1: '肠道免疫力' value '16.08' ref '参考范围 10-20' color #2BA471. "
        f"CARD2: '抗炎能力' value '1.58' ref '参考范围 0.5-3' color #0052D9. "
        f"AI-BOX: gradient #E8F4F9 to #F0F6FA border-left 5px #0052D9. "
        f"AI-CONTENT: '肠道免疫力与抗炎能力均在正常参考范围内，提示肠道屏障功能基本正常。'. "
        f"{_footer('7')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ─── Page 7: 多维度综合评估总结 ─────────────────────────────────
def _page_summary(ctx: dict) -> str:
    gmhi = ctx.get("GMHI", "-")
    gmhi_status = ctx.get("GMHI_STATUS", "-")
    dysbiosis = ctx.get("DYSBIOSIS", "-")
    gut_score = ctx.get("GUT_RISK_SCORE", "-")
    gut_level = ctx.get("GUT_RISK_LEVEL", "-")

    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('08')}"
        f"SECTION HEADER: '08' blue badge, '多维度综合评估总结' font-size 16px bold. "
        f"SUBTITLE: '肠道屏障 + 炎症状态 + 菌群失调综合判定' color #888 font-size 11px. "
        f"SUMMARY GRID: 3 metric cards. "
        f"CARD1: 'GMHI={gmhi}({gmhi_status})' sub '肠道健康指数'. "
        f"CARD2: 'B/E={ctx.get('BE_INDEX','-')}({ctx.get('BE_STATUS','-')})' sub '定植抗力'. "
        f"CARD3: '肠道年龄差={ctx.get("ENTEROTYPE","-")}' sub '菌群年龄'. "
        f"RADAR CHART: 4 axes (多样性、定植抗力、代谢、炎症), score {gut_score}/5. "
        f"FINAL VERDICT: large card, gradient border #0052D9 to #2BA471. "
        f"CONTENT: '综合评估：肠道菌群{gut_level}，{ dysbiosis}，建议针对性干预。'. "
        f"{_footer('8')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ─── Page 8: 精准健康干预方案（一）───────────────────────────────
def _page_intervention1(ctx: dict) -> str:
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('09')}"
        f"SECTION HEADER: '09' green badge, '精准健康干预方案（一）' font-size 16px bold. "
        f"SUBTITLE: '膳食与营养建议' color #888 font-size 11px. "
        f"DIET CARDS: 4 cards. "
        f"CARD1: icon '🥬' title '增加膳食纤维' desc '每天≥30g，多吃全谷物、豆类、蔬菜。'. "
        f"CARD2: icon '🐟' title '抗炎饮食' desc '增加Omega-3摄入（深海鱼、亚麻籽），减少加工食品。'. "
        f"CARD3: icon '🥛' title '益生元补充' desc '多吃富含益生元的食物：洋葱、大蒜、芦笋、香蕉。'. "
        f"CARD4: icon '🧘' title '规律作息' desc '避免熬夜，睡前2小时禁食，维持肠道昼夜节律。'. "
        f"GREEN LIGHT FOODS: '全谷物、豆类、蔬菜水果、坚果、深海鱼' color #2BA471. "
        f"RED LIGHT FOODS: '高糖高脂、酒精、辛辣刺激食物' color #E34D59. "
        f"{_footer('9')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ─── Page 9: 精准健康干预方案（二）───────────────────────────────
def _page_intervention2(ctx: dict) -> str:
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('10')}"
        f"SECTION HEADER: '10' blue badge, '精准健康干预方案（二）' font-size 16px bold. "
        f"SUBTITLE: '益生菌补充与生活方式优化' color #888 font-size 11px. "
        f"PROBIOTIC CARDS: 3 cards. "
        f"CARD1: '双歧杆菌属' dose '10-20B CFU/日' desc '恢复定植抗力，抑制致病菌'. "
        f"CARD2: '乳杆菌属' dose '5-10B CFU/日' desc '改善肠道屏障，减少炎症'. "
        f"CARD3: '普拉梭菌' dose '1-5B CFU/日' desc '促进丁酸合成，抗炎修复'. "
        f"LIFESTYLE GRID: 2x2 cards. "
        f"ITEM1: '适度有氧运动'每周3-5次，每次30分钟. "
        f"ITEM2: '压力管理'正念冥想/深呼吸练习每日10分钟. "
        f"ITEM3: '充足睡眠'保证7-8小时，维持肠道昼夜节律. "
        f"ITEM4: '定期复查'6-8周后复检肠道菌群. "
        f"{_footer('10')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ─── Page 10: 知识科普 ─────────────────────────────────────────
def _page_knowledge(ctx: dict) -> str:
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('11')}"
        f"SECTION HEADER: '11' green badge, '知识科普' font-size 16px bold. "
        f"SUBTITLE: '肠脑轴 · 肠肝轴 · 肠皮轴' color #888 font-size 11px. "
        f"AXIS DIAGRAM: 3 connected flow charts. "
        f"CHART1: '肠脑轴' flow '肠道菌群 -> 神经递质(5-HT/GABA) -> 大脑 -> 情绪/睡眠'. "
        f"CHART2: '肠肝轴' flow '肠道菌群 -> 短链脂肪酸 -> 肝脏 -> 代谢解毒'. "
        f"CHART3: '肠皮轴' flow '肠道菌群 -> 免疫调节 -> 皮肤 -> 痤疮/湿疹'. "
        f"KNOWLEDGE CARDS: 3 stacked cards. "
        f"CARD1: title '肠脑轴' content '肠道菌群合成95%的5-HT前体色氨酸，影响情绪与睡眠。'. "
        f"CARD2: title '肠肝轴' content '肠道屏障受损导致内毒素入血，加重肝脏代谢负担。'. "
        f"CARD3: title '肠皮轴' content '肠道炎症可通过免疫途径加重皮肤症状。'. "
        f"{_footer('11')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


# ─── Page 11: 长期建议与免责声明 ────────────────────────────────
def _page_final(ctx: dict) -> str:
    phone = ctx.get("COMPANY_PHONE", "400-158-1959")
    company = ctx.get("COMPANY_NAME", "合肥安为康医学检验")
    address = ctx.get("COMPANY_ADDRESS", "合肥市庐阳区临泉路7266号安创大楼")
    website = ctx.get("COMPANY_WEBSITE", "www.anweikang.com")

    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_logo_block()}"
        f"CENTER: '长期建议与健康管理' title #0052D9 font-size 24px bold margin-bottom 8mm. "
        f"SUBTITLE: '科学管理 · 定期监测 · 健康相伴' color #888 font-size 12px. "
        f"ACTION CARDS: 3 cards stacked. "
        f"CARD1: '定期复查' content '肠道菌群检测建议每6-12个月复查，评估干预效果。'. "
        f"CARD2: '持续干预' content '根据报告建议调整饮食结构，坚持益生菌补充，建立健康生活方式。'. "
        f"CARD3: '临床随访' content '如出现持续消化道症状或指标异常，请及时就医。'. "
        f"CONTACT CARD: bg #F0F6FA rounded 12px padding 6mm. "
        f"CONTACT: '{company}', 地址：{address}, 电话：{phone}, 网址：{website}. "
        f"DISCLAIMER: font-size 9px color #888 margin-top 5mm. "
        f"'本报告由AI智能解读，仅供健康管理参考，不能替代临床诊断与治疗方案。'. "
        f"{_footer('12')}"
        f"Ensure all text is rendered clearly in Chinese."
    )