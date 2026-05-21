"""P02 肠道功能综合评估 - 10页报告 prompt 模板"""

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
- Very large bold Chinese text: '肠道功能综合评估' in {PRIMARY_COLOR}, font size huge
- Second line large bold: '健康管理报告' in {PRIMARY_COLOR}
- Short thick decorative underline bar in {SECONDARY_COLOR} green below title
- Medium centered gray text: '基于多维度生物标志物的精准肠道健康评估'

CENTER HERO VISUAL:
- A stunning abstract scientific illustration: a beautiful cross-section of a healthy intestinal wall with colorful gut microbiota, soft gradient blue-green tones. Clean geometric style, 3D render quality. Placed inside a large soft rounded rectangle card with subtle shadow.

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
- RIGHT: '{PAGE_NUM}' in {PRIMARY_COLOR}""",
    },
    {
        "key": "p02_overview",
        "filename": "page_02_overview.png",
        "title": "评估结果概览与核心指标",
        "template": """Professional medical health report content page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

SECTION TITLE:
- Left thick vertical bar {PRIMARY_COLOR} + Large bold '一、评估结果概览与核心指标' in {PRIMARY_COLOR}
- RIGHT: Small 3D AI brain + chart icon in blue-green
- Subtitle gray: '基于粪便钙卫蛋白、过敏原及特异性IgE检测，对患者肠道健康进行综合评估。'

OVERALL ASSESSMENT BANNER (rounded rect, gradient bg from {PRIMARY_COLOR} to {SECONDARY_COLOR}, white text):
- LEFT: Large white shield checkmark icon
- CENTER: Large bold white '肠道健康总体评估：{OVERALL_ASSESSMENT}'
- RIGHT: 5 white star icons ({FILLED_STARS} filled, {EMPTY_STARS} empty)
- Below stars small white text: '{OVERALL_ASSESSMENT_TEXT}'

CORE INDICATORS GRID (2x2 grid of cards, white bg, rounded, subtle shadow):
  Card 1 (top-left, left border {SECONDARY_COLOR} 3px):
    Small green heart icon
    Title '粪便钙卫蛋白 (FC)' gray small
    Large bold {FC_COLOR} '{FC_VALUE}' + small '{FC_UNIT}'
    Status badge (bg {FC_STATUS_BG}, {FC_COLOR} text): '{FC_STATUS}'
    Small gray: '参考值 {FC_REF}'
  Card 2 (top-right, left border {PRIMARY_COLOR} 3px):
    Small blue shield icon
    Title '特异性总IgE' gray small
    Large bold {TOTAL_IGE_COLOR} '{TOTAL_IGE_DISPLAY}' + small 'kU/L'
    Status badge (bg {TOTAL_IGE_STATUS_BG}, {TOTAL_IGE_COLOR} text): '{TOTAL_IGE_STATUS}'
    Small gray: '参考值 {TOTAL_IGE_REF}'
  Card 3 (bottom-left, left border {SECONDARY_COLOR} 3px, full width):
    Small green lab icon
    Title '过敏原检测 (14项)' gray small
    Summary: '{IGE_SUMMARY}'
    Small gray: '阳性项目: {IGE_POSITIVE_COUNT} / {IGE_TOTAL_ITEMS}'
  Card 4 (bottom-right, left border {PRIMARY_COLOR} 3px):
    Small blue brain icon
    Title 'AI 综合解读' gray small
    Text: '{AI_INTERPRETATION_TEXT}'

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.""",
    },
    {
        "key": "p03_microbiome",
        "filename": "page_03_microbiome.png",
        "title": "肠道微生态深度评估",
        "template": """Professional medical health report content page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

SECTION TITLE:
- Left thick vertical bar {PRIMARY_COLOR} + Large bold '二、肠道微生态深度评估' in {PRIMARY_COLOR}
- RIGHT: microscope icon in blue-green

CARD 1 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '1' + '肠道菌群的重要性' in {PRIMARY_COLOR}
- Text paragraph: '肠道菌群是人体最大的微生态系统，包含超过1000种细菌，参与消化吸收、免疫调节、代谢调控等关键生理功能。肠道菌群失衡与多种疾病密切相关。'

CARD 2 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '2' (bg {SECONDARY_COLOR}) + '常见失衡表现' in {SECONDARY_COLOR}
- Checklist with green checkmarks:
  '腹胀、腹痛、腹泻或便秘'
  '消化不良、食欲改变'
  '免疫力下降、反复感染'
  '食物不耐受增多'
  '{ILE_CONDITION_TEXT}'

CARD 3 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '3' + '评估指标说明' in {PRIMARY_COLOR}
- Text: '粪便钙卫蛋白(Fcal)是评估肠道炎症的特异性生物标志物，其升高提示肠道屏障受损、炎症活跃或菌群紊乱。'
- Small gray note: '检测值偏高时，建议进一步进行肠道功能评估。'

CARD 4 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '4' (bg {SECONDARY_COLOR}) + '个性化建议' in {SECONDARY_COLOR}
- Green checkmark list:
  '增加膳食纤维摄入（每天≥30g）'
  '补充益生菌与益生元'
  '{DIET_TIP}'
  '保持规律作息，避免长期熬夜'

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.""",
    },
    {
        "key": "p04_barrier",
        "filename": "page_04_barrier.png",
        "title": "肠道屏障功能分析",
        "template": """Professional medical health report content page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

SECTION TITLE:
- Left thick vertical bar {PRIMARY_COLOR} + Large bold '三、肠道屏障功能分析' in {PRIMARY_COLOR}
- RIGHT: shield anatomy icon

CARD 1 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '1' + '肠道屏障的重要性' in {PRIMARY_COLOR}
- Text: '肠道屏障是人体抵抗外界有害物质的第一道防线，由肠上皮细胞、黏液层、免疫球蛋白等共同构成。完整的肠道屏障能有效阻止病原菌、毒素和未消化食物蛋白进入血液。'

CARD 2 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '2' (bg {SECONDARY_COLOR}) + '肠漏症影响' in {SECONDARY_COLOR}
- Text: '当肠道屏障受损时，"肠漏症"会导致大分子物质穿透肠壁进入血液，触发免疫反应。{ILE_CONDITION_TEXT}'
- Interpretation box (bg #FFF3E0, left border #E8732A): '注意: IgE阳性状态下，食物蛋白更容易穿透受损的肠道屏障，加重免疫负担。'

CARD 3 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '3' + '评估指标' in {PRIMARY_COLOR}
- Indicator card (white bg, left border {FC_COLOR} 3px):
  Title '粪便钙卫蛋白 (FC)' in {PRIMARY_COLOR}
  Large bold {FC_COLOR} '{FC_VALUE}' + small ' {FC_UNIT}'
  Badge ({FC_STATUS_BG}, {FC_COLOR} text): '{FC_STATUS}'
  Gray: '参考值 {FC_REF}'
- Text below: '{FC_INTERPRETATION_TEXT}'

CARD 4 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '4' (bg {SECONDARY_COLOR}) + '改善建议' in {SECONDARY_COLOR}
- Checklist:
  '修复肠黏膜: 谷氨酰胺、L-谷氨酰胺补充'
  '抗炎饮食: 减少加工食品、高糖高脂食物'
  '{DIET_TIP}'
  '补充Omega-3脂肪酸（抗炎）'

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.""",
    },
    {
        "key": "p05_inflammation",
        "filename": "page_05_inflammation.png",
        "title": "肠道炎症与免疫功能评估",
        "template": """Professional medical health report content page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

SECTION TITLE:
- Left thick vertical bar {PRIMARY_COLOR} + Large bold '四、肠道炎症与免疫功能评估' in {PRIMARY_COLOR}
- RIGHT: immune system icon

CARD 1 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '1' + '粪便钙卫蛋白检测结果解读' in {PRIMARY_COLOR}
- 3 status cards side by side:
  Card A ({FC_LEVEL1_BG}):
    Bold {FC_COLOR1} '正常'
    Small: '< 50 μg/L'
  Card B ({FC_LEVEL2_BG}):
    Bold {FC_COLOR2} '弱阳性'
    Small: '50-120 μg/L'
  Card C ({FC_LEVEL3_BG}):
    Bold {FC_COLOR3} '阳性'
    Small: '> 120 μg/L'
- Large indicator: '实测值 {FC_VALUE} {FC_UNIT}  [{FC_STATUS}]'
- Text: '{FC_INTERPRETATION_TEXT}'

CARD 2 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '2' (bg {SECONDARY_COLOR}) + '特异性总IgE检测结果解读' in {SECONDARY_COLOR}
- Large indicator: '实测值 {TOTAL_IGE_DISPLAY} kU/L  [{TOTAL_IGE_STATUS}]'
- Reference range: {TOTAL_IGE_REF} kU/L
- Text: '{TOTAL_IGE_INTERPRETATION_TEXT}'

CARD 3 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '3' + '过敏原检测阳性项目' in {PRIMARY_COLOR}
- IGE list: {IGE_POSITIVE_LIST}
- Text: '{IGE_IMMUNE_TEXT}'

CARD 4 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '4' (bg {SECONDARY_COLOR}) + '炎症与免疫管理建议' in {SECONDARY_COLOR}
- Checklist:
  '{DIET_TIP}'
  '补充益生菌调节肠道免疫'
  '减少高IgE食物的暴露频率'
  '定期复查，观察指标变化趋势'

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.""",
    },
    {
        "key": "p06_digestion",
        "filename": "page_06_digestion.png",
        "title": "消化吸收功能综合评估",
        "template": """Professional medical health report content page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

SECTION TITLE:
- Left thick vertical bar {PRIMARY_COLOR} + Large bold '五、消化吸收功能综合评估' in {PRIMARY_COLOR}
- RIGHT: digestive system icon

CARD 1 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '1' + '消化吸收过程的重要性' in {PRIMARY_COLOR}
- Text: '消化系统将食物分解为可吸收的营养物质，由口腔、胃、小肠、大肠共同完成。任何环节的功能异常都会影响营养物质的利用，进而影响全身健康状态。'

CARD 2 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '2' (bg {SECONDARY_COLOR}) + '常见消化吸收问题' in {SECONDARY_COLOR}
- Checklist:
  '腹胀、胀气、嗳气'
  '大便性状改变（稀便、便秘）'
  '营养吸收不良、体重变化'
  '食物不耐受症状加重'

CARD 3 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '3' + '评估指标' in {PRIMARY_COLOR}
- Text: '粪便钙卫蛋白可间接反映肠道黏膜炎症状态，炎症会损害肠上皮细胞功能，影响消化酶活性和营养吸收效率。{FC_INTERPRETATION_TEXT}'

CARD 4 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '4' (bg {SECONDARY_COLOR}) + '改善建议' in {SECONDARY_COLOR}
- Checklist:
  '细嚼慢咽，减轻胃肠负担'
  '采用温和易消化的饮食方式（低FODMAP）'
  '餐后适度活动促进胃肠蠕动'
  '必要时补充消化酶制剂'

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.""",
    },
    {
        "key": "p07_diet",
        "filename": "page_07_diet.png",
        "title": "精准干预方案·饮食管理",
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
- Blue badge '3' + 'IgE阳性下的排除饮食法' in {PRIMARY_COLOR}
- Warning box (bg #FFF3E0, left border #E8732A): '{DIET_TIP}'
- Text: '针对过敏原阳性项目，制定个体化排除饮食方案，避免反复免疫刺激。'

CARD 4 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '4' (bg {SECONDARY_COLOR}) + '每日饮食方案建议' in {SECONDARY_COLOR}
- Text: '{DAILY_DIET_PLAN}'

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.""",
    },
    {
        "key": "p08_lifestyle",
        "filename": "page_08_lifestyle.png",
        "title": "精准干预方案·运动与生活方式",
        "template": """Professional medical health report content page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

SECTION TITLE:
- Left thick vertical bar {PRIMARY_COLOR} + Large bold '七、精准干预方案 · 运动与生活方式' in {PRIMARY_COLOR}
- RIGHT: running person fitness icon

CARD 1 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '1' + '运动处方' in {PRIMARY_COLOR}
- Text: '{EXERCISE_PRESCRIPTION}'

CARD 2 (rounded rect, bg #EEF5EA, left border {SECONDARY_COLOR} 4px):
- Green badge '2' (bg {SECONDARY_COLOR}) + '压力管理与睡眠' in {SECONDARY_COLOR}
- Text: '长期精神压力和睡眠障碍会影响肠道蠕动和菌群平衡。压力激素升高会加重肠道炎症反应。'
- Checklist: '{STRESS_MANAGEMENT}'

CARD 3 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '3' + '生活方式调整' in {PRIMARY_COLOR}
- Text: '{LIFESTYLE_ADJUSTMENT}'

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.""",
    },
    {
        "key": "p09_nutrition",
        "filename": "page_09_nutrition.png",
        "title": "营养素补充与功能医学干预",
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

CARD 3 (rounded rect, bg #F0F6FA, left border {PRIMARY_COLOR} 4px):
- Blue badge '3' + 'IgE阳性管理重点' in {PRIMARY_COLOR}
- Warning box (bg #FFF3E0, left border #E8732A): '{DIET_TIP}'
- Text: '针对总IgE阳性的个体，应优先排查食物过敏原，并在功能医学指导下进行个性化免疫调节干预。'

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.""",
    },
    {
        "key": "p10_closing",
        "filename": "page_10_closing.png",
        "title": "知识科普与长期健康管理",
        "template": """Professional medical health report FINAL closing page. A4 portrait. iOS-inspired clean flat design. Pure white background.

{BASE_HEADER}

SECTION TITLE:
- Left thick vertical bar {PRIMARY_COLOR} + Large bold '九、知识科普与长期健康管理' in {PRIMARY_COLOR}

CONTENT AREA:
- A subtle, abstract background image: light blue/green gradient with abstract geometric pattern.
- Text: '保持健康的生活方式是预防肠道疾病的关键。建议每年进行一次肠道功能筛查，尤其是有消化道症状或过敏史的人群。'

DISCLAIMER BOX (Rounded rect, gray bg #F9F9F9):
- '免责声明：本报告仅供参考，不作为临床诊断依据。请结合临床情况及医生建议综合判断。'

CONTACT INFO:
- '{COMPANY_FULL_NAME}'
- 地址：{COMPANY_ADDRESS}
- 电话：{COMPANY_PHONE} | 网址：{COMPANY_WEBSITE}

FOOTER:
- BOTTOM: '{COMPANY_FULL_NAME}' centered, gray.
- '{PAGE_NUM}' in bottom right.""",
    },
]


def render_prompt(page_index: int, ctx: dict) -> str:
    page = PAGES[page_index]
    base = BASE_HEADER.format(**ctx)
    body = page["template"].format(BASE_HEADER=base, **ctx)
    return body