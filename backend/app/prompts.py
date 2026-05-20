"""逐页 Prompt 模板 - 严格对标 p03-lipid-metabolism-report 技能"""

BASE_HEADER = """COLOR SCHEME: Primary blue {PRIMARY_COLOR}, secondary green {SECONDARY_COLOR}, card bg #F0F6FA, text #3C3C3C, warning orange #E8732A, danger red #D94040.

HEADER:
- TOP-LEFT: leave empty (real logo will be composited programmatically)
  IMPORTANT: Do NOT draw any logo, icon, or text in the top-left corner — leave it completely blank
- CENTER: '健康评估报告' gray
- TOP-RIGHT: Rounded badge {PRIMARY_COLOR}, white text '{PAGE_NUM}'
- Thin {PRIMARY_COLOR} divider"""


PAGES = [
    {
        "key": "p01_cover",
        "filename": "page_01_cover.png",
        "title": "封面",
        "template": """Professional medical health report cover page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

MAIN TITLE SECTION (centered, upper-middle area):
- Very large bold Chinese text: '糖脂代谢功能评估' in {PRIMARY_COLOR}, font size huge
- Second line large bold: '健康管理报告' in {PRIMARY_COLOR}
- Short thick decorative underline bar in {SECONDARY_COLOR} green below title
- Medium centered gray text: '基于多维度生物标志物的精准代谢评估'

CENTER HERO VISUAL:
- A stunning abstract scientific illustration: a network of glowing nodes and flowing curved lines in blue and green, suggesting data flow and metabolic activity. Clean geometric style, soft gradient, high-quality 3D render. Placed inside a large soft rounded rectangle card with subtle shadow.

PATIENT INFO CARD (bottom section):
- Rounded rectangle card, background #F0F6FA, subtle shadow
- Title row: small blue icon + '受检者信息' in {PRIMARY_COLOR} bold
- Two-column grid layout with small line icons in {PRIMARY_COLOR}:
  LEFT COLUMN:
    person icon + '姓名：{PATIENT_NAME}'
    gender icon + '性别：{GENDER}'
    age icon + '年龄：{AGE} 岁'
    phone icon + '联系电话：{PHONE}'
  RIGHT COLUMN:
    building icon + '送检单位：{COMPANY_NAME_PATIENT}'
    barcode icon + '样本编号：{SAMPLE_ID}'
    test icon + '评估方法：多项联合检测'
    calendar icon + '报告日期：{REPORT_DATE}'

FOOTER:
- Thin {PRIMARY_COLOR} line
- Centered: '{COMPANY_FULL_NAME}' in {PRIMARY_COLOR} bold
- Small gray: '{COMPANY_WEBSITE} | {COMPANY_PHONE} | {COMPANY_ADDRESS}'
- RIGHT: '{PAGE_NUM}' in {PRIMARY_COLOR}
""",
    },
    {
        "key": "p02_overview",
        "filename": "page_02_overview.png",
        "title": "评估结果概述",
        "template": """Professional medical health report content page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

SECTION TITLE:
- Left thick vertical bar {PRIMARY_COLOR} + Large bold '一、评估结果概述与核心指标' in {PRIMARY_COLOR}
- RIGHT: Small 3D AI brain + chart icon in blue-green
- Subtitle gray: '基于多项指标综合分析，对患者糖脂代谢功能进行全面评估。'

OVERALL ASSESSMENT BANNER (rounded rect, gradient bg from {PRIMARY_COLOR} to {SECONDARY_COLOR}, white text):
- LEFT: Large white shield checkmark icon
- CENTER: Large bold white '糖脂代谢总体评估：{OVERALL_ASSESSMENT}'
- RIGHT: 5 white star icons ({FILLED_STARS} filled, {EMPTY_STARS} empty)
- Below stars small white text: '{OVERALL_ASSESSMENT_TEXT}'

CORE INDICATORS GRID (2x2 grid of cards, white bg, rounded, subtle shadow):
  Card 1 (top-left, left border {SECONDARY_COLOR} 3px):
    Small green heart icon
    Title '甘油三酯 (TG)' gray small
    Large bold {TG_COLOR} '{TG_VALUE}' + small 'mmol/L'
    Status badge (bg {TG_STATUS_BG}, {TG_COLOR} text): '{TG_STATUS}'
    Small gray: '参考值 {TG_REF}'
  Card 2 (top-right, left border {SECONDARY_COLOR} 3px):
    Small green shield icon
    Title '高密度脂蛋白 (HDL-C)' gray small
    Large bold {HDL_C_COLOR} '{HDL_C_VALUE}' + small 'mmol/L'
    Status badge (bg {HDL_C_STATUS_BG}, {HDL_C_COLOR} text): '{HDL_C_STATUS}'
    Small gray: '参考值 {HDL_C_REF}'
  Card 3 (bottom-left, left border {SECONDARY_COLOR} 3px):
    Small green molecule icon
    Title '低密度脂蛋白 (LDL-C)' gray small
    Large bold {LDL_C_COLOR} '{LDL_C_VALUE}' + small 'mmol/L'
    Status badge (bg {LDL_C_STATUS_BG}, {LDL_C_COLOR} text): '{LDL_C_STATUS}'
    Small gray: '参考值 {LDL_C_REF}'
  Card 4 (bottom-right, left border {SECONDARY_COLOR} 3px):
    Small green glucose icon
    Title '空腹血糖 (GLU)' gray small
    Large bold {GLU_COLOR} '{GLU_VALUE}' + small 'mmol/L'
    Status badge (bg {GLU_STATUS_BG}, {GLU_COLOR} text): '{GLU_STATUS}'
    Small gray: '参考值 {GLU_REF}'

AI INTERPRETATION CARD (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue robot/AI icon + '智能解读' in {PRIMARY_COLOR} bold
- Text paragraph: '{AI_INTERPRETATION_TEXT}'

SECONDARY INDICATORS ROW (3 small cards side by side, white bg, rounded):
  Card A (blue theme):
    '糖化血红蛋白 A1C'
    Large bold {HBA1C_COLOR} '{HBA1C_VALUE}%'
    Badge {HBA1C_COLOR}: '{HBA1C_STATUS}'
    Gray small: '{HBA1C_REF}'
  Card B (blue theme):
    '胰岛素 (Ins)'
    Large bold {INS_COLOR} '{INS_VALUE}'
    Badge {INS_COLOR}: '{INS_STATUS}'
    Gray small: '{INS_REF}'
  Card C (blue theme):
    'C肽 (C-P)'
    Large bold {C_P_COLOR} '{C_P_VALUE}'
    Badge {C_P_COLOR}: '{C_P_STATUS}'
    Gray small: '{C_P_REF}'

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.
""",
    },
    {
        "key": "p03_glucose",
        "filename": "page_03_glucose.png",
        "title": "血糖代谢与胰岛功能",
        "template": """Professional medical health report content page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

SECTION TITLE:
- Left thick vertical bar {PRIMARY_COLOR} + Large bold '二、血糖代谢与胰岛功能深度评估' in {PRIMARY_COLOR}
- RIGHT: scientific pancreas diagram icon

CARD 1 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '1' + '血糖相关指标详解' in {PRIMARY_COLOR}
- Clean data table (alternating white / very light blue rows, rounded corners):
  Header row (bg {PRIMARY_COLOR}, white text): '检测项目 | 实测值 | 参考范围 | 单位 | 状态'
  Row 1: '空腹血糖 (GLU) | {GLU_VALUE} | {GLU_REF} | mmol/L | {GLU_STATUS}'
  Row 2: '糖化血红蛋白 A1C | {HBA1C_VALUE} | {HBA1C_REF} | % | {HBA1C_STATUS}'
  Row 3: '平均血糖 | {AVG_GLU_VALUE} | {AVG_GLU_REF} | mmol/L | {AVG_GLU_STATUS}'
  Row 4: '糖化血清蛋白 (GSP) | {GSP_VALUE} | {GSP_REF} | mmol/L | {GSP_STATUS}'
  Row 5: '糖化血红蛋白 A1 | {HBA1_VALUE} | {HBA1_REF} | % | {HBA1_STATUS}'

CARD 2 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '2' (bg {SECONDARY_COLOR}) + '胰岛功能评估' in {SECONDARY_COLOR}
- Two sub-cards side by side (white bg, rounded, subtle shadow):
  Sub-card A (blue theme):
    Blue medical dropper icon (large)
    Title bold {PRIMARY_COLOR}: '胰岛素 (Ins)'
    Large bold {INS_COLOR} '{INS_VALUE}' + small 'uU/mL'
    {INS_COLOR} badge: '{INS_STATUS}'
    Gray: '参考值: {INS_REF}'
    Interpretation small: '{INS_INTERPRETATION}'
  Sub-card B (green theme):
    Green C-peptide scientific icon (large)
    Title bold {SECONDARY_COLOR}: 'C肽 (C-P)'
    Large bold {C_P_COLOR} '{C_P_VALUE}' + small 'ng/mL'
    {C_P_COLOR} badge: '{C_P_STATUS}'
    Gray: '参考值: {C_P_REF}'
    Interpretation small: '{C_P_INTERPRETATION}'

CARD 3 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue lightbulb icon + '血糖代谢小结' in {PRIMARY_COLOR} bold
- Green checkmark list:
  '{GLU_SUMMARY_ITEM1}'
  '{GLU_SUMMARY_ITEM2}'
  '{GLU_SUMMARY_ITEM3}'
  '{GLU_SUMMARY_ITEM4}'
- Green tip box (bg #E8F5E9): '{GLU_TIP_TEXT}'

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.
""",
    },
    {
        "key": "p04_lipids",
        "filename": "page_04_lipids.png",
        "title": "血脂全谱评估",
        "template": """Professional medical health report content page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

SECTION TITLE:
- Left thick vertical bar {PRIMARY_COLOR} + Large bold '三、血脂全谱深度评估分析' in {PRIMARY_COLOR}
- RIGHT: scientific lipid panel diagram icon

CARD 1 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '1' + '常规血脂四项' in {PRIMARY_COLOR}
- 4 indicator cards in 2x2 grid (white bg, rounded, subtle shadow):
  Card A (left border {TG_COLOR} 3px): '甘油三酯 (TG)' | large {TG_COLOR} '{TG_VALUE} mmol/L' | {TG_COLOR} badge '{TG_STATUS}' | ref '{TG_REF}'
  Card B (left border {TCH_COLOR} 3px): '总胆固醇 (TCH)' | large {TCH_COLOR} '{TCH_VALUE} mmol/L' | {TCH_COLOR} badge '{TCH_STATUS}' | ref '{TCH_REF}'
  Card C (left border {HDL_C_COLOR} 3px): 'HDL-C 高密度脂蛋白' | large {HDL_C_COLOR} '{HDL_C_VALUE} mmol/L' | {HDL_C_COLOR} badge '{HDL_C_STATUS}' | ref '{HDL_C_REF}'
  Card D (left border {LDL_C_COLOR} 3px): 'LDL-C 低密度脂蛋白' | large {LDL_C_COLOR} '{LDL_C_VALUE} mmol/L' | {LDL_C_COLOR} badge '{LDL_C_STATUS}' | ref '{LDL_C_REF}'

CARD 2 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '2' (bg {SECONDARY_COLOR}) + '载脂蛋白全套分析' in {SECONDARY_COLOR}
- Clean table (alternating rows):
  Header (bg {SECONDARY_COLOR}, white): '检测项目 | 实测值 | 参考范围 | 单位 | 状态'
  Row 1: '载脂蛋白A1 (APO-A1) | {APO_A1_VALUE} | {APO_A1_REF} | g/L | {APO_A1_STATUS}'
  Row 2: '载脂蛋白B (APO-B) | {APO_B_VALUE} | {APO_B_REF} | g/L | {APO_B_STATUS}'
  Row 3: 'APO-A1/APO-B比值 | {APO_RATIO_VALUE} | >1.0 | - | {APO_RATIO_STATUS}'
  Row 4: '白蛋白 (ALB) | {ALB_VALUE} | {ALB_REF} | g/L | {ALB_STATUS}'

CARD 3 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '3' + 'HDL-C 解读' in {PRIMARY_COLOR}
- LEFT: Large circular chart showing HDL-C value vs reference range. Blue arc showing {HDL_C_VALUE}, green zone {HDL_C_REF}, value marker.
- RIGHT: Explanation text:
  Title bold {PRIMARY_COLOR}: 'HDL-C 临床意义'
  Text: '{HDL_C_INTERPRETATION_TEXT}'

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.
""",
    },
    {
        "key": "p05_balance",
        "filename": "page_05_balance.png",
        "title": "代谢平衡指数",
        "template": """Professional medical health report content page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

SECTION TITLE:
- Left thick vertical bar {PRIMARY_COLOR} + Large bold '四、关键代谢平衡指数分析' in {PRIMARY_COLOR}
- RIGHT: 3D balance scale icon in blue-green

CARD 1 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '1' + 'TG/HDL-C 比值（致动脉粥样硬化指数）' in {PRIMARY_COLOR}
- Formula: 'TG/HDL-C = {TG_VALUE} / {HDL_C_VALUE} = {TG_HDL_RATIO_VALUE} (参考值 <2.0)'
- Horizontal gradient progress bar (full width, rounded ends, height 28px):
  LEFT portion (0-2.0): solid green {SECONDARY_COLOR} label '正常 <2.0'
  MIDDLE portion (2.0-3.0): solid yellow #F5C518 label '临界'
  RIGHT portion (3.0-6.0): solid red #D94040 label '高风险 >3.0'
  A downward-pointing {TG_HDL_RATIO_COLOR} triangle marker at position {TG_HDL_RATIO_VALUE}
  Large bold {TG_HDL_RATIO_COLOR} '{TG_HDL_RATIO_VALUE}' text above the marker
  Scale numbers below bar: 0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0
- Result box (bg #E8F5E9, left border {SECONDARY_COLOR}): '{TG_HDL_RATIO_INTERPRETATION}'

CARD 2 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '2' (bg {SECONDARY_COLOR}) + 'HOMA-IR 胰岛素抗性指数' in {SECONDARY_COLOR}
- Formula: 'HOMA-IR = 空腹胰岛素 x 空腹血糖 / 22.5 = {INS_VALUE} x {GLU_VALUE} / 22.5 = {HOMA_IR_VALUE}'
- Semicircular gauge/speedometer illustration:
  Left zone (green, 0-2.0): '正常'
  Center-left zone (yellow, 2.0-2.5): '临界'
  Center-right zone (orange, 2.5-5.0): '轻度抗性'
  Right zone (red, 5+): '重度抗性'
  {HOMA_IR_COLOR} needle pointing to {HOMA_IR_VALUE} position
  Large bold {HOMA_IR_COLOR} '{HOMA_IR_VALUE}' below needle
- Result box (bg #E8F5E9, left border {SECONDARY_COLOR}): '{HOMA_IR_INTERPRETATION}'

CARD 3 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '3' + '非HDL-C 综合评估' in {PRIMARY_COLOR}
- Formula: '非HDL-C = 总胆固醇 - HDL-C = {TCH_VALUE} - {HDL_C_VALUE} = {NON_HDL_C_VALUE} mmol/L (参考值 <4.1 mmol/L)'
- Small bar chart side by side:
  Bar 1 ({SECONDARY_COLOR}, tall): label '参考上限 4.1'
  Bar 2 ({NON_HDL_C_COLOR}, shorter): label '实测值 {NON_HDL_C_VALUE}'
  Y-axis: 'mmol/L'
- Result text ({NON_HDL_C_COLOR}): '{NON_HDL_C_INTERPRETATION}'

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.
""",
    },
    {
        "key": "p06_risk",
        "filename": "page_06_risk.png",
        "title": "疾病风险评估",
        "template": """Professional medical health report content page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

SECTION TITLE:
- Left thick vertical bar {PRIMARY_COLOR} + Large bold '五、疾病风险综合评估' in {PRIMARY_COLOR}
- RIGHT: Shield with checkmark icon in blue-green gradient

CARD 1 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '1' (bg {SECONDARY_COLOR}) + '心血管疾病风险评估' in {SECONDARY_COLOR}
- TOP ROW: Left side green health shield icon. Right side: LARGE BOLD {CARDIO_COLOR} text '{CARDIO_LEVEL}', below it 5 star icons ({CARDIO_FILLED} filled, {CARDIO_EMPTY} empty)
- Three checkmark items:
  '{CARDIO_ITEM1}'
  '{CARDIO_ITEM2}'
  '{CARDIO_ITEM3}'
- Interpretation box (bg #E8F5E9, left border {SECONDARY_COLOR}): '{CARDIO_INTERPRETATION}'

CARD 2 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '2' (bg {SECONDARY_COLOR}) + '代谢综合征风险评估' in {SECONDARY_COLOR}
- TOP ROW: Left green metabolism icon. Right LARGE BOLD {METABOLIC_COLOR} '{METABOLIC_LEVEL}', 5 stars ({METABOLIC_FILLED} filled, {METABOLIC_EMPTY} empty)
- Checklist:
  'TG {TG_VALUE} mmol/L ({TG_STATUS})'
  'HDL-C {HDL_C_VALUE} mmol/L ({HDL_C_STATUS})'
  'HOMA-IR {HOMA_IR_VALUE} ({HOMA_IR_STATUS})'
  '腹型肥胖（未提供数据）'
  '血压（未提供数据）'
- Interpretation: '{METABOLIC_INTERPRETATION}'

CARD 3 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '3' (bg {SECONDARY_COLOR}) + '糖尿病风险评估' in {SECONDARY_COLOR}
- Checkmark items:
  '空腹血糖 {GLU_VALUE} mmol/L ({GLU_STATUS})'
  '糖化血红蛋白 {HBA1C_VALUE}% ({HBA1C_STATUS})'
  'HOMA-IR {HOMA_IR_VALUE} ({HOMA_IR_STATUS})'
- Result badge (bg #E8F5E9, {DIABETES_COLOR} text): '{DIABETES_LEVEL}'
- Tip box: '{DIABETES_TIP}'

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.
""",
    },
    {
        "key": "p07_diet",
        "filename": "page_07_diet.png",
        "title": "饮食管理",
        "template": """Professional medical health report content page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

SECTION TITLE:
- Left thick vertical bar {PRIMARY_COLOR} + Large bold '六、精准干预方案 · 饮食管理' in {PRIMARY_COLOR}
- RIGHT: healthy food pyramid graphic icon

CARD 1 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '1' + '核心饮食原则' in {PRIMARY_COLOR}
- Text: '{DIET_PRINCIPLE}'

CARD 2 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '2' (bg {SECONDARY_COLOR}) + '红绿灯食物指南' in {SECONDARY_COLOR}
- 3 sections:
  - Green light icon + '绿灯食物：{GREEN_FOODS}'
  - Yellow light icon + '黄灯食物：{YELLOW_FOODS}'
  - Red light icon + '红灯食物：{RED_FOODS}'

CARD 3 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '3' + '每日饮食方案建议' in {PRIMARY_COLOR}
- Text: '{DAILY_DIET_PLAN}'

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.
""",
    },
    {
        "key": "p08_exercise",
        "filename": "page_08_exercise.png",
        "title": "运动与生活方式",
        "template": """Professional medical health report content page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

SECTION TITLE:
- Left thick vertical bar {PRIMARY_COLOR} + Large bold '七、精准干预方案 · 运动与生活方式' in {PRIMARY_COLOR}
- RIGHT: running person fitness icon

CARD 1 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '1' + '运动处方' in {PRIMARY_COLOR}
- Text: '{EXERCISE_PRESCRIPTION}'

CARD 2 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '2' (bg {SECONDARY_COLOR}) + '生活方式调整' in {SECONDARY_COLOR}
- Text: '{LIFESTYLE_ADJUSTMENT}'

CARD 3 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '3' + '心理健康与压力管理' in {PRIMARY_COLOR}
- Text: '{STRESS_MANAGEMENT}'

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.
""",
    },
    {
        "key": "p09_nutrition",
        "filename": "page_09_nutrition.png",
        "title": "营养素与功能医学",
        "template": """Professional medical health report content page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

SECTION TITLE:
- Left thick vertical bar {PRIMARY_COLOR} + Large bold '八、营养素补充与功能医学干预' in {PRIMARY_COLOR}
- RIGHT: vitamin supplements icon

CARD 1 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '1' + '核心营养素补充建议' in {PRIMARY_COLOR}
- Text: '{NUTRITION_SUPPLEMENTS}'

CARD 2 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '2' (bg {SECONDARY_COLOR}) + '功能医学干预方案' in {SECONDARY_COLOR}
- Text: '{FUNCTIONAL_MEDICINE}'

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.
""",
    },
    {
        "key": "p10_closing",
        "filename": "page_10_closing.png",
        "title": "知识科普与免责声明",
        "template": """Professional medical health report FINAL closing page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

SECTION TITLE:
- Left thick vertical bar {PRIMARY_COLOR} + Large bold '九、知识科普与长期健康管理' in {PRIMARY_COLOR}

CONTENT AREA:
- A subtle, abstract background image: light blue/green gradient with abstract geometric pattern.
- Text: '保持健康的生活方式是预防代谢性疾病的基石。建议每年进行一次深度糖脂代谢筛查。'

DISCLAIMER BOX (Rounded rect, gray bg #F9F9F9):
- '免责声明：本报告仅供参考，不作为临床诊断依据。请结合临床情况及医生建议综合判断。'

CONTACT INFO:
- '{COMPANY_FULL_NAME}'
- 地址：{COMPANY_ADDRESS}
- 电话：{COMPANY_PHONE} | 网址：{COMPANY_WEBSITE}

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.
""",
    },
]


def render_prompt(page_index: int, ctx: dict) -> str:
    page = PAGES[page_index]
    base = BASE_HEADER.format(**ctx)
    body = page["template"].format(BASE_HEADER=base, **ctx)
    return body
