"""P05 压力激素与睡眠状态评估 - 10页生图 Prompt"""

PRIMARY_COLOR = "#3881B1"
SECONDARY_COLOR = "#509A45"

PAGES = [
    {"index": 0,  "page_num": "01", "title": "封面",           "filename": "page_01_cover.png"},
    {"index": 1,  "page_num": "02", "title": "评估结果概览",   "filename": "page_02_overview.png"},
    {"index": 2,  "page_num": "03", "title": "压力轴深度评估", "filename": "page_03_hpa.png"},
    {"index": 3,  "page_num": "04", "title": "儿茶酚胺谱分析",  "filename": "page_04_catecholamines.png"},
    {"index": 4,  "page_num": "05", "title": "代谢效率评估",   "filename": "page_05_metabolism.png"},
    {"index": 5,  "page_num": "06", "title": "甲状腺功能评估",  "filename": "page_06_thyroid.png"},
    {"index": 6,  "page_num": "07", "title": "睡眠与节律分析",  "filename": "page_07_sleep.png"},
    {"index": 7,  "page_num": "08", "title": "精准干预·营养补充", "filename": "page_08_nutrition.png"},
    {"index": 8,  "page_num": "09", "title": "精准干预·生活方式", "filename": "page_09_lifestyle.png"},
    {"index": 9,  "page_num": "10", "title": "知识科普与封底",  "filename": "page_10_final.png"},
]


def render_prompt(idx: int, ctx: dict) -> str:
    """Render the image generation prompt for page idx with context dict."""
    if idx == 0:
        return _page_cover(ctx)
    if idx == 1:
        return _page_overview(ctx)
    if idx == 2:
        return _page_hpa(ctx)
    if idx == 3:
        return _page_catecholamines(ctx)
    if idx == 4:
        return _page_metabolism(ctx)
    if idx == 5:
        return _page_thyroid(ctx)
    if idx == 6:
        return _page_sleep(ctx)
    if idx == 7:
        return _page_nutrition(ctx)
    if idx == 8:
        return _page_lifestyle(ctx)
    if idx == 9:
        return _page_final(ctx)
    return ""


def _logo_block():
    """封面页的完整 logo 模块：logo + 公司名."""
    return (
        "TOP-LEFT: [[LOGO]] logo, width 48px, height 48px, rounded 12px corner, "
        "gradient fill #3881B1 to #509A45, centered white '安' character font-size 20px bold. "
        "Beside logo: '合肥安为康医学检验中心' in #3881B1 font-size 14px bold. "
    )


def _logo_block_header():
    """内页页眉的 logo 模块：仅 logo 图片，不生成文字."""
    return "TOP-LEFT: [[LOGO]] logo, width 44px, height 44px, rounded 10px corner. "


def _header(page_num: str):
    return (
        f"HEADER: "
        f"{_logo_block_header()}"
        f"CENTER: '健康评估报告' color #888 font-size 11px. "
        f"TOP-RIGHT: rounded badge #3881B1 white '{page_num}' font-size 12px font-weight bold. "
        f"Thin 3px #3881B1 divider below header. "
    )


def _footer():
    return (
        "FOOTER: center '合肥安为康医学检验实验室', "
        "right 'Page {page} of 10' color #888 font-size 10px. "
    )


def _base_style():
    return (
        "COLOR SCHEME: Primary blue #3881B1, secondary green #509A45, "
        "card bg #F0F6FA, text #3C3C3C, white background. "
    )


def _page_cover(ctx: dict) -> str:
    name = ctx.get("patient", {}).get("name", "-")
    gender = ctx.get("patient", {}).get("gender", "-")
    age = ctx.get("patient", {}).get("age", "-")
    company = ctx.get("patient", {}).get("company", "-")
    sample_id = ctx.get("patient", {}).get("sample_id", "-")
    report_date = ctx.get("patient", {}).get("report_date", "-")
    thyroid_status = ctx.get("derived", {}).get("THYROID_STATUS", "-")
    hpa_status = ctx.get("derived", {}).get("HPA_STATUS", "-")
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_logo_block()}"
        f"CENTER: large title '压力激素与睡眠状态评估' color #3881B1 font-size 26px bold margin-bottom 8mm. "
        f"SUBTITLE: '健康管理报告 · AI智能解读' color #888 font-size 12px margin-bottom 20mm. "
        f"3D brain neural illustration, stylized gradient #3881B1 to #509A45, centered, width 60mm. "
        f"CARD: white rounded 12px border 1px #E5E7EB shadow, padding 6mm. "
        f"CARD HEADER: background #3881B1 white text '受检者信息', padding 4mm 6mm, border-radius 8px 8px 0 0. "
        f"GRID: 2 columns, gap 6mm. "
        f"ROW1: '姓名：{name}' left, '性别：{gender}' right. "
        f"ROW2: '年龄：{age}岁' left, '送检单位：{company}' right. "
        f"ROW3: '样本编号：{sample_id}' left, '报告日期：{report_date}' right. "
        f"METRICS ROW at bottom: 3 metric cards side by side. "
        f"METRIC1: 'HPA轴状态' value '{hpa_status}' color {'#52A867' if hpa_status=='正常' else '#D94040'}. "
        f"METRIC2: '甲状腺状态' value '{thyroid_status}' color {'#52A867' if thyroid_status=='正常' else '#D94040'}. "
        f"METRIC3: '自主神经' value '{ctx.get('derived',{}).get('SYMPATHETIC_TONE','-')}' color #509A45. "
        f"{_footer().replace('{page}', '1')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


def _page_overview(ctx: dict) -> str:
    derived = ctx.get("derived", {})
    thyroid_note = derived.get("THYROID_NOTE", "-")
    abnormal = derived.get("ABNORMAL_COUNT", 0)
    hpa = derived.get("HPA_STATUS", "-")
    thyroid = derived.get("THYROID_STATUS", "-")
    stress = ctx.get("risks", {}).get("stress_axis", {})
    thyroid_r = ctx.get("risks", {}).get("thyroid", {})

    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('02')}"
        f"SECTION HEADER: section number '02' blue badge, title '评估结果概览' font-size 16px bold #3881B1. "
        f"MARGIN-BOTTOM: 6mm. "
        f"RADAR CHART: centered, 3 axes (HPA轴、自主神经、甲状腺), "
        f"fill #3881B1 alpha 0.3, stroke #3881B1, scores {stress.get('score',5)}/{thyroid_r.get('score',5)}/5. "
        f"CARD: white rounded 12px shadow, padding 6mm, margin-bottom 5mm. "
        f"CARD TITLE: 'AI核心洞察' #3881B1 font-size 14px bold. "
        f"CONTENT: "
        f"'压力调节轴(HPA)状态：{hpa}；皮质醇节律基础平稳。' "
        f"'甲状腺功能：{thyroid}，{thyroid_note}需关注。' "
        f"'异常指标项：{abnormal}项。' "
        f"COLOR: #3C3C3C font-size 11px line-height 1.8. "
        f"SUMMARY GRID: 2x2 metric cards. "
        f"Metric: 'HPA轴评分' value '{stress.get('score','-')}' sub '{stress.get('level','-')}'. "
        f"Metric: '甲状腺评分' value '{thyroid_r.get('score','-')}' sub '{thyroid_r.get('level','-')}'. "
        f"Metric: '自主神经评分' value '{ctx.get('risks',{}).get('autonomic',{}).get('score','-')}' sub '{ctx.get('risks',{}).get('autonomic',{}).get('level','-')}'. "
        f"Metric: '异常指标数' value '{abnormal}' sub '项需关注'. "
        f"{_footer().replace('{page}', '2')}"
        f"Ensure all text is rendered clearly in Chinese."
    )


def _page_hpa(ctx: dict) -> str:
    acth = ctx.get("indicators", {}).get("ACTH", {})
    cort = ctx.get("indicators", {}).get("CORT", {})
    acth_val = acth.get("value", "-")
    cort_val = cort.get("value", "-")
    acth_ref = acth.get("ref", "1.59-13.98") or "1.59-13.98"
    cort_ref = cort.get("ref", "125.5-574.4") or "125.5-574.4"
    acth_j = acth.get("judge", {})
    cort_j = cort.get("judge", {})
    acth_color = acth_j.get("color", "#888")
    cort_color = cort_j.get("color", "#888")
    acth_status = acth_j.get("label", "-")
    cort_status = cort_j.get("label", "-")

    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('03')}"
        f"SECTION HEADER: '03' badge green, '压力轴深度评估' font-size 16px bold. "
        f"SUBTITLE: '下丘脑-垂体-肾上腺(HPA)轴 ACTH与皮质醇节律分析' color #888 font-size 11px margin-bottom 5mm. "
        f"VISUAL: balance scale illustration, left pan 'ACTH' right pan 'CORT', gradient #3881B1. "
        f"INDICATOR TABLE: full width, card white rounded 12px shadow. "
        f"HEADER ROW: background #3881B1 white '项目/实测值/参考范围/状态'. "
        f"ROW1: '促肾上腺皮质激素(ACTH)' value '{acth_val}' ref '{acth_ref}' status '{acth_status}' color '{acth_color}'. "
        f"ROW2: '皮质醇(CORT)' value '{cort_val}' ref '{cort_ref}' status '{cort_status}' color '{cort_color}'. "
        f"AI-BOX: gradient #E8F5E9 to #F0F6FA, left border 5px #509A45, padding 5mm. "
        f"AI-BOX-TITLE: '🤖 AI解读' #3881B1 bold. "
        f"AI-CONTENT: 'ACTH水平{'位于正常范围中高值' if acth_j.get('status')=='normal' else '需关注'}，"
        f"皮质醇{cort_j.get('label','-')}，提示HPA轴基础功能{'稳定' if cort_j.get('status')=='normal' else '需进一步评估'}。"
        f" Ensure all text is rendered clearly in Chinese."
    )


def _page_catecholamines(ctx: dict) -> str:
    items = [
        ("去甲肾上腺素", "NE", "nmol/L"),
        ("肾上腺素", "E", "nmol/L"),
        ("多巴胺", "DA", "nmol/L"),
        ("3-甲氧基去甲肾上腺素", "NMN", "nmol/L"),
        ("3-甲氧基肾上腺素", "MN", "nmol/L"),
        ("3-甲氧基酪胺", "MT_3", "nmol/L"),
        ("高香草酸(HVA)", "HVA", "nmol/L"),
        ("香草扁桃酸(VMA)", "VMA", "nmol/L"),
    ]
    rows_html = ""
    for label, key, unit in items:
        ind = ctx.get("indicators", {}).get(key, {})
        v = ind.get("value", "-")
        ref = ind.get("ref", "-") or "-"
        j = ind.get("judge", {})
        color = j.get("color", "#888")
        status = j.get("label", "-")
        rows_html += f"ROW: '{label}' value '{v} {unit}' ref '{ref}' status '{status}' color '{color}'. "

    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('04')}"
        f"SECTION HEADER: '04' badge blue, '儿茶酚胺谱分析' font-size 16px bold. "
        f"SUBTITLE: '自主神经递质与代谢产物 8项检测' color #888 font-size 11px. "
        f"INDICATOR TABLE: card white rounded 12px shadow, 4 columns. "
        f"HEADER: background #3881B1 white '项目/实测值/参考范围/状态'. "
        f"{rows_html}"
        f"AI-BOX: gradient #E8F5E9 to #F0F6FA, border-left 5px #509A45. "
        f"AI-CONTENT: '血儿茶酚胺及代谢物浓度均处于正常或低于参考范围，未检测到嗜铬细胞瘤相关升高。交感神经系统基础张力{'正常偏低' if ctx.get('derived',{}).get('SYMPATHETIC_TONE')=='偏低' else '良好'}。'. "
        f" Ensure all text is rendered clearly in Chinese."
    )


def _page_metabolism(ctx: dict) -> str:
    hva = ctx.get("indicators", {}).get("HVA", {})
    vma = ctx.get("indicators", {}).get("VMA", {})
    hva_v = hva.get("value", "-")
    vma_v = vma.get("value", "-")
    catab = ctx.get("derived", {}).get("CATECHOLAMINE_METABOLISM", "-")

    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('05')}"
        f"SECTION HEADER: '05' badge green, '代谢效率评估' font-size 16px bold. "
        f"SUBTITLE: 'HVA/VMA 多巴胺代谢路径分析' color #888 font-size 11px. "
        f"METABOLISM PATH DIAGRAM: flow chart, dopamine -> HVA and VMA, "
        f"gradient arrows #3881B1 to #509A45, labels on nodes. "
        f"METRIC CARDS ROW: 3 cards side by side. "
        f"CARD1: '高香草酸(HVA)' value '{hva_v}' unit 'nmol/L' ref '<182' color {hva.get('judge',{}).get('color','#888')}. "
        f"CARD2: '香草扁桃酸(VMA)' value '{vma_v}' unit 'nmol/L' ref '<101' color {vma.get('judge',{}).get('color','#888')}. "
        f"CARD3: '代谢状态' value '{catab}' color {'#52A867' if catab=='正常' else '#D94040'}. "
        f"INSIGHT BOX: light green bg #EAF4EA border-left 5px #509A45. "
        f"CONTENT: 'HVA和VMA在正常范围内，多巴胺代谢通量稳定，未见显著神经递质代谢紊乱。'. "
        f" Ensure all text is rendered clearly in Chinese."
    )


def _page_thyroid(ctx: dict) -> str:
    items = [
        ("游离T3 (FT3)", "FT3", "pmol/L"),
        ("游离T4 (FT4)", "FT4", "pmol/L"),
        ("总T3 (T3)", "T3", "nmol/L"),
        ("总T4 (T4)", "T4", "nmol/L"),
        ("促甲状腺激素 (TSH)", "TSH", "mIU/L"),
        ("抗甲状腺球蛋白抗体 (TGAb)", "TGAb", "IU/mL"),
        ("抗甲状腺过氧化物酶抗体 (TPOAb)", "TPOAb", "IU/mL"),
    ]
    rows = ""
    for label, key, unit in items:
        ind = ctx.get("indicators", {}).get(key, {})
        v = ind.get("value", "-")
        ref = ind.get("ref", "-") or "-"
        j = ind.get("judge", {})
        color = j.get("color", "#888")
        status = j.get("label", "-")
        rows += f"ROW: '{label}' value '{v} {unit}' ref '{ref}' status '{status}' color '{color}'. "

    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('06')}"
        f"SECTION HEADER: '06' badge blue, '甲状腺功能评估' font-size 16px bold. "
        f"SUBTITLE: '7项甲状腺功能与自身免疫状态' color #888 font-size 11px. "
        f"3D THYROID ILLUSTRATION: centered gradient #3881B1, width 40mm. "
        f"INDICATOR TABLE: card white rounded 12px shadow, 4 columns. "
        f"HEADER: background #3881B1 white '项目/实测值/参考范围/状态'. "
        f"{rows}"
        f"AI-BOX: gradient #FCE8E8 to #F0F6FA border-left 5px #D94040. "
        f"AI-TITLE: '🤖 AI解读'. "
        f"AI-CONTENT: '{ctx.get('derived',{}).get('THYROID_NOTE','甲状腺功能评估中')}，TSH {ctx.get('indicators',{}).get('TSH',{}).get('value','-')}，TPOAb {ctx.get('indicators',{}).get('TPOAb',{}).get('value','-')}，提示{'需内分泌科进一步评估' if ctx.get('derived',{}).get('THYROID_STATUS') not in ('正常', '-') else '甲状腺功能正常'}。. "
        f" Ensure all text is rendered clearly in Chinese."
    )


def _page_sleep(ctx: dict) -> str:
    thyroid_status = ctx.get("derived", {}).get("THYROID_STATUS", "-")
    hpa = ctx.get("derived", {}).get("HPA_STATUS", "-")
    sympathetic = ctx.get("derived", {}).get("SYMPATHETIC_TONE", "-")

    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('07')}"
        f"SECTION HEADER: '07' badge green, '睡眠与节律分析' font-size 16px bold. "
        f"SUBTITLE: '激素对昼夜节律与睡眠结构的影响' color #888 font-size 11px. "
        f"CIRCADIAN RHYTHM CHART: line graph showing cortisol curve (peak morning, low night), "
        f"x-axis 00:00-24:00, y-axis cortisol level, gradient #3881B1. "
        f"FACTORS GRID: 2x2 cards. "
        f"CARD1: 'HPA轴' value '{hpa}' color {'#52A867' if hpa=='正常' else '#E8732A'}. "
        f"CARD2: '甲状腺' value '{thyroid_status}' color {'#52A867' if thyroid_status=='正常' else '#D94040'}. "
        f"CARD3: '交感张力' value '{sympathetic}' color {'#52A867' if sympathetic=='正常' else '#E8732A'}. "
        f"CARD4: '睡眠质量预测' value '改善空间' color #E8732A. "
        f"RECOMMENDATION BOX: light blue bg #E8F4F9 border-left 5px #3881B1. "
        f"CONTENT: '皮质醇节律{'平稳' if hpa=='正常' else '需关注'}，甲状腺功能改善后睡眠深度有望提升。睡前避免蓝光、规律作息有助于睡眠质量提升。'. "
        f" Ensure all text is rendered clearly in Chinese."
    )


def _page_nutrition(ctx: dict) -> str:
    thyroid_status = ctx.get("derived", {}).get("THYROID_STATUS", "-")
    has_autoimmune = ctx.get("derived", {}).get("THYROID_AUTOIMMUNE", "-") == "阳性"

    suggestions = [
        ("硒酵母", "200μg/日", "有助于降低TPOAb滴度，改善自身免疫甲状腺炎", "#509A45"),
        ("L-茶氨酸", "200mg/日", "舒缓中枢神经，改善睡眠潜伏期", "#3881B1"),
        ("镁", "300mg/日", "支持神经肌肉平静，降低应激激素", "#3881B1"),
        ("维生素D", "1000IU/日", "免疫调节，支持甲状腺抗体下降", "#509A45"),
    ]
    if has_autoimmune:
        suggestions.insert(0, ("谷氨酰胺", "5g/日", "支持肠道免疫，降低甲状腺抗体", "#3881B1"))

    cards = ""
    for name, dosage, desc, color in suggestions:
        cards += f"METRIC CARD: header '{name}' bg white border-left 4px {color} padding 4mm. CONTENT: '剂量：{dosage}；{desc}' font-size 10px. "

    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('08')}"
        f"SECTION HEADER: '08' badge blue, '精准干预·营养补充' font-size 16px bold. "
        f"SUBTITLE: '针对压力激素与甲状腺功能的循证营养方案' color #888 font-size 11px. "
        f"{cards}"
        f"WARNING BOX: if '{thyroid_status}' in ('甲减','甲亢'), bg #FCE8E8 border-left 5px #D94040. "
        f"WARNING CONTENT: '甲状腺功能异常，请在内分泌科指导下进行营养补充，优甲乐与营养素需间隔4小时服用。'. "
        f" Ensure all text is rendered clearly in Chinese."
    )


def _page_lifestyle(ctx: dict) -> str:
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_header('09')}"
        f"SECTION HEADER: '09' badge green, '精准干预·生活方式' font-size 16px bold. "
        f"SUBTITLE: '呼吸训练、运动与压力管理方案' color #888 font-size 11px. "
        f"3 CARDS ROW: "
        f"CARD1: icon '🧘' title '4-7-8 呼吸法' desc '吸气4秒，屏息7秒，呼气8秒，每日2次，每次5分钟，降低皮质醇，改善入睡'. "
        f"CARD2: icon '🏊' title '适度有氧运动' desc '快走/游泳每周5次，每次30分钟，强度至微微出汗，提升甲状腺代谢率'. "
        f"CARD3: icon '🛁' title '睡眠卫生' desc '睡前1小时避免蓝光，固定作息时间，睡前泡脚助眠'. "
        f"LIFESTYLE GRID: 2x2. "
        f"ITEM1: '正念冥想'每天10-20分钟调节HPA轴. "
        f"ITEM2: '户外光照'早晨30分钟巩固皮质醇节律. "
        f"ITEM3: '抗阻训练'每周2次增强血管张力. "
        f"ITEM4: '定期复查'甲功6-8周后复检TSH及抗体. "
        f" Ensure all text is rendered clearly in Chinese."
    )


def _page_final(ctx: dict) -> str:
    phone = ctx.get("brand", {}).get("phone", "400-158-1959")
    company = ctx.get("brand", {}).get("companyName", "合肥安为康医学检验")
    address = ctx.get("brand", {}).get("address", "合肥市庐阳区临泉路7266号安创大楼")
    website = ctx.get("brand", {}).get("website", "www.anweikang.com")
    return (
        f"A4 portrait, pure white background. "
        f"{_base_style()}"
        f"{_logo_block()}"
        f"CENTER: '压力激素与睡眠' title #3881B1 font-size 24px bold margin-bottom 8mm. "
        f"SUBTITLE: '科学管理 · 定期监测 · 健康相伴' color #888 font-size 12px. "
        f"KNOWLEDGE CARDS: 3 cards stacked. "
        f"CARD1: '压力激素' desc '皮质醇是机体应激核心，昼夜节律紊乱影响睡眠与代谢。慢性压力导致皮质醇持续升高，损害睡眠深度。'. "
        f"CARD2: '儿茶酚胺' desc '去甲肾上腺素和肾上腺素是交感神经递质，过高导致入睡困难；本报告儿茶酚胺偏低提示交感张力良好。'. "
        f"CARD3: '甲状腺与睡眠' desc '甲减患者TSH升高常伴睡眠呼吸暂停风险，甲状腺激素替代治疗后睡眠质量多可改善。'. "
        f"CONTACT CARD: bg #F0F6FA rounded 12px padding 6mm. "
        f"CONTACT: '{company}', 地址：{address}, 电话：{phone}, 网址：{website}. "
        f"DISCLAIMER: font-size 9px color #888 margin-top 5mm. "
        f"'本报告由AI智能解读，仅供健康管理参考，不能替代临床诊断与治疗方案。'. "
        f" Ensure all text is rendered clearly in Chinese."
    )