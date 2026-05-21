"""P02 肠道功能 - 构建 prompt 渲染上下文"""
from app.packages.p02.metrics import STATUS_COLOR, STATUS_TEXT

STATUS_BG = {
    "normal": "#E8F5E9",
    "moderate": "#FFF3E0",
    "high": "#FCE8E8",
    "low": "#FFF3E0",
    "unknown": "#F0F0F0",
}

LEVEL_COLOR = {
    "极低风险": "#52A867",
    "低风险": "#52A867",
    "中等风险": "#E8732A",
    "较高风险": "#E8732A",
    "高风险": "#D94040",
}


def _ind_fc(indicators: dict) -> dict:
    item = indicators.get("FC") or {}
    v = item.get("value")
    status_key = "unknown"
    if v is not None:
        try:
            v = float(v)
            if v < 50:
                status_key = "normal"
            elif v < 120:
                status_key = "moderate"
            else:
                status_key = "high"
        except (ValueError, TypeError):
            pass
    color = STATUS_COLOR.get(status_key, "#888")
    return {
        "value": v if v is not None else "-",
        "ref": item.get("ref", "≤50") or "≤50",
        "unit": item.get("unit", "μg/L"),
        "status": STATUS_TEXT.get(status_key, "-"),
        "color": color,
        "status_bg": STATUS_BG.get(status_key, "#F0F0F0"),
        "raw_status": status_key,
    }


def _ind_ige(indicators: dict) -> dict:
    item = indicators.get("TOTAL_IGE") or {}
    v = item.get("value")
    status_key = "unknown"
    if v is not None:
        try:
            v = float(v)
            if v < 60:
                status_key = "normal"
            elif v < 100:
                status_key = "moderate"
            else:
                status_key = "high"
        except (ValueError, TypeError):
            pass
    color = STATUS_COLOR.get(status_key, "#888")
    return {
        "value": v if v is not None else "-",
        "ref": item.get("ref", "<60") or "<60",
        "status": STATUS_TEXT.get(status_key, "阴性"),
        "color": color,
        "status_bg": STATUS_BG.get(status_key, "#E8F5E9"),
        "raw_status": status_key,
    }


def _stars(score):
    if not isinstance(score, int):
        return 0, 5
    score = max(1, min(5, score))
    return score, 5 - score


def _overall_assessment(risks: dict) -> tuple:
    gut_inf = (risks.get("gut_inflammation") or {}).get("score", 3)
    allergy = (risks.get("allergy") or {}).get("score", 3)
    digestion = (risks.get("digestion") or {}).get("score", 3)
    avg = round((gut_inf + allergy + digestion) / 3)
    avg = max(1, min(5, avg))
    label_map = {5: "优秀", 4: "良好", 3: "一般", 2: "需关注", 1: "需重点干预"}
    text_map = {
        5: "肠道健康状态优秀，各项指标正常，请继续保持。",
        4: "肠道健康状态良好，无明显炎症或过敏风险。",
        3: "存在轻度肠道问题，建议关注饮食与生活方式调整。",
        2: "存在明显的肠道炎症或过敏风险，建议进一步检查和干预。",
        1: "肠道健康状态异常，建议立即就医并进行全面检查。",
    }
    return label_map[avg], text_map[avg], avg


def build_context(parsed: dict, derived: dict, risks: dict, brand: dict) -> dict:
    indicators = parsed.get("indicators", {})
    patient = parsed.get("patient", {})

    overall_label, overall_text, overall_score = _overall_assessment(risks)
    filled, empty = _stars(overall_score)

    fc = _ind_fc(indicators)
    ige = _ind_ige(indicators)
    ige_all = indicators.get("IGE_ALL", {}).get("items", {})

    # Positive allergen count and list
    ige_positive = {k: v for k, v in ige_all.items() if v == "阳性"}
    ige_positive_count = len(ige_positive)
    ige_total = len(ige_all) or 14

    # Positive allergen display names
    allergen_display = {
        "IGE_01": "户尘螨/粉尘螨",
        "IGE_02": "矮豚草/蒿",
        "IGE_03": "猫/狗毛皮屑",
        "IGE_04": "蟑螂/霉菌",
        "IGE_05": "鸡蛋白/牛奶",
        "IGE_06": "鱼/虾/蟹",
        "IGE_07": "牛/羊肉",
        "IGE_08": "芒果/小麦",
        "IGE_09": "腰果/花生/黄豆",
        "IGE_10": "其他A",
        "IGE_11": "其他B",
        "IGE_12": "其他C",
        "IGE_13": "其他D",
        "IGE_14": "其他E",
    }
    positive_list = [allergen_display.get(k, k) for k in ige_positive.keys()]
    ige_positive_list = "、".join(positive_list) if positive_list else "无"

    # Risk objects
    gut_inf = risks.get("gut_inflammation") or {}
    allergy_risk = risks.get("allergy") or {}
    digestion_risk = risks.get("digestion") or {}

    gut_inf_filled, gut_inf_empty = _stars(gut_inf.get("score"))
    allergy_filled, allergy_empty = _stars(allergy_risk.get("score"))
    digestion_filled, digestion_empty = _stars(digestion_risk.get("score"))

    gut_inf_color = LEVEL_COLOR.get(gut_inf.get("level", ""), "#888")
    allergy_color = LEVEL_COLOR.get(allergy_risk.get("level", ""), "#888")
    digestion_color = LEVEL_COLOR.get(digestion_risk.get("level", ""), "#888")

    # FC interpretation
    fc_raw = fc.get("raw_status", "unknown")
    if fc_raw == "normal":
        fc_interp = "粪便钙卫蛋白在正常范围内，提示肠道无明显炎症反应。"
    elif fc_raw == "moderate":
        fc_interp = "粪便钙卫蛋白轻度升高，提示存在轻度肠道炎症，建议关注并调整饮食。"
    elif fc_raw == "high":
        fc_interp = "粪便钙卫蛋白显著升高，提示肠道炎症活跃，建议尽快就医进行进一步检查。"
    else:
        fc_interp = "粪便钙卫蛋白数据异常，请结合临床判断。"

    # IgE interpretation
    ige_raw = ige.get("raw_status", "unknown")
    if ige_raw == "normal":
        ige_interp = "总IgE在正常范围内，未检测到明显的过敏状态。"
    elif ige_raw == "moderate":
        ige_interp = "总IgE轻度升高，提示存在轻度过敏状态，建议关注过敏原检测结果。"
    else:
        ige_interp = "总IgE显著升高，提示存在过敏状态，建议进行个体化过敏原排查与管理。"

    # IGE immune text
    ige_immune_text = (
        f"检测到 {ige_positive_count} 项过敏原阳性。"
        if ige_positive_count > 0
        else "未检测到特异性过敏原阳性。"
    )

    # Condition text for gut
    ile_text = f"当前粪便钙卫蛋白 {fc['value']} μg/L，{'需关注肠道炎症风险' if fc_raw != 'normal' else '在正常范围'}。"
    if ige_raw != "normal":
        ile_text += " 总IgE偏高，提示过敏状态，需综合管理。"

    # Diet tip
    diet_tip = (
        "IgE阳性状态下，建议采用排除饮食法：先严格避免阳性过敏原食物2-4周，再逐项引入观察。"
        if ige_raw != "normal"
        else "保持均衡饮食，增加膳食纤维和益生元摄入。"
    )

    ctx = {
        "PRIMARY_COLOR": brand.get("primary", "#3881b1"),
        "SECONDARY_COLOR": brand.get("secondary", "#509a45"),
        "COMPANY_NAME": brand.get("companyName", "安为康医学检验"),
        "COMPANY_FULL_NAME": brand.get("companyFullName", "合肥安为康医学检验实验室"),
        "COMPANY_WEBSITE": brand.get("website", "www.anweikang.com"),
        "COMPANY_PHONE": brand.get("phone", "400-158-1959"),
        "COMPANY_ADDRESS": brand.get("address", "合肥市庐阳区临泉路7266号安创大楼"),
        "LOGO_URL": brand.get("logoUrl", ""),

        "PATIENT_NAME": patient.get("name", "-"),
        "GENDER": patient.get("gender", "-"),
        "AGE": patient.get("age", "-"),
        "PHONE": patient.get("phone", "-"),
        "COMPANY_NAME_PATIENT": patient.get("company", "-"),
        "SAMPLE_ID": patient.get("sample_id", "-"),
        "REPORT_DATE": patient.get("report_date", "-"),

        "OVERALL_ASSESSMENT": overall_label,
        "OVERALL_ASSESSMENT_TEXT": overall_text,
        "FILLED_STARS": filled,
        "EMPTY_STARS": empty,

        # FC
        "FC_VALUE": fc["value"],
        "FC_REF": fc["ref"],
        "FC_STATUS": fc["status"],
        "FC_COLOR": fc["color"],
        "FC_STATUS_BG": fc["status_bg"],
        "FC_UNIT": fc["unit"],
        "FC_INTERPRETATION_TEXT": fc_interp,

        # FC level colors
        "FC_COLOR1": "#52A867",
        "FC_COLOR2": "#E8732A",
        "FC_COLOR3": "#D94040",
        "FC_LEVEL1_BG": "#E8F5E9",
        "FC_LEVEL2_BG": "#FFF3E0",
        "FC_LEVEL3_BG": "#FCE8E8",

        # IGE
        "TOTAL_IGE_DISPLAY": ige["value"],
        "TOTAL_IGE_REF": ige["ref"],
        "TOTAL_IGE_STATUS": ige["status"],
        "TOTAL_IGE_COLOR": ige["color"],
        "TOTAL_IGE_STATUS_BG": ige["status_bg"],
        "TOTAL_IGE_INTERPRETATION_TEXT": ige_interp,

        # IGE allergen summary
        "IGE_SUMMARY": f"检测到 {ige_positive_count} 项阳性" if ige_positive_count > 0 else "全部阴性",
        "IGE_POSITIVE_COUNT": ige_positive_count,
        "IGE_TOTAL_ITEMS": ige_total,
        "IGE_POSITIVE_LIST": ige_positive_list,
        "IGE_IMMUNE_TEXT": ige_immune_text,

        # Risk levels
        "GUT_INF_LEVEL": gut_inf.get("level", "-"),
        "GUT_INF_COLOR": gut_inf_color,
        "ALLERGY_LEVEL": allergy_risk.get("level", "-"),
        "ALLERGY_COLOR": allergy_color,
        "DIGESTION_LEVEL": digestion_risk.get("level", "-"),
        "DIGESTION_COLOR": digestion_color,

        # General texts
        "ILE_CONDITION_TEXT": ile_text,
        "DIET_TIP": diet_tip,
        "AI_INTERPRETATION_TEXT": (
            f"肠道健康综合评估：粪便钙卫蛋白 {fc['value']} {fc['unit']} ({fc['status']})，"
            f"总IgE {ige['value']} kU/L ({ige['status']})，"
            f"过敏原阳性 {ige_positive_count} 项。"
            f"整体肠道健康状态{overall_label}。"
        ),

        # Diet
        "DIET_PRINCIPLE": "采用低过敏原、低炎症饮食模式，减少高度加工食品，增加新鲜蔬果和发酵食品，保护肠道黏膜完整性。",
        "GREEN_FOODS": "新鲜蔬菜（菠菜、西兰花、胡萝卜）、低糖水果（蓝莓、苹果）、发酵食品（酸奶、泡菜）、燕麦、糙米",
        "YELLOW_FOODS": "鸡肉、鱼肉、鸡蛋、低脂乳制品、土豆，控制摄入量",
        "RED_FOODS": "高IgE阳性过敏原食物（根据个人检测结果）、辛辣刺激食物、酒精、咖啡因、加工肉类",
        "DAILY_DIET_PLAN": "早餐：燕麦粥+无糖酸奶+蓝莓；午餐：清蒸鱼+绿叶蔬菜+糙米饭；晚餐：豆腐+根茎类蔬菜+小米粥；加餐：益生菌饮品",

        # Lifestyle
        "EXERCISE_PRESCRIPTION": "每周5次中等强度有氧运动（快走/骑行）每次30-45分钟；每周2-3次柔韧性训练（瑜伽/太极）；避免饭后剧烈运动；适当腹部按摩促进肠蠕动。",
        "LIFESTYLE_ADJUSTMENT": "保证每晚7-8小时高质量睡眠；戒烟限酒；保持规律排便习惯；增加户外活动时间；减少久坐。",
        "STRESS_MANAGEMENT": "通过深呼吸、正念冥想、瑜伽等方式管理压力；每日保证20-30分钟放松时间；必要时寻求心理咨询支持。",

        # Nutrition
        "NUTRITION_SUPPLEMENTS": "益生菌（双歧杆菌+乳酸杆菌，每天100亿CFU以上）；谷氨酰胺（5g/日）修复肠黏膜；Omega-3（1-2g/日）抗炎；维生素D3（1000-2000IU/日）调节免疫；锌（15mg/日）支持肠屏障。",
        "FUNCTIONAL_MEDICINE": "综合评估肠道免疫状态；通过益生菌、重建肠道菌群多样性；针对IgE阳性进行个体化过敏原规避方案；必要时使用低剂量益生菌调节免疫反应。",
    }

    ctx["PAGE_NUM"] = "01"
    return ctx