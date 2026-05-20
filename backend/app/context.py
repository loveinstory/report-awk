"""构建 prompt 渲染上下文 - 把 indicators/derived/risks/brand 转为模板变量"""
from typing import Optional


STATUS_BG = {
    "normal": "#E8F5E9",
    "high": "#FFF3E0",
    "low": "#FFF3E0",
    "danger": "#FCE8E8",
    "unknown": "#F0F0F0",
}

LEVEL_COLOR = {
    "极低风险": "#52A867",
    "低风险": "#52A867",
    "中等风险": "#E8732A",
    "较高风险": "#E8732A",
    "高风险": "#D94040",
}


def _ind(indicators: dict, key: str) -> dict:
    item = indicators.get(key) or {}
    judge = item.get("judge") or {}
    return {
        "value": item.get("value", "-"),
        "ref": item.get("ref", "-"),
        "unit": item.get("unit", ""),
        "status": judge.get("label", "-"),
        "color": judge.get("color", "#888"),
        "status_bg": STATUS_BG.get(judge.get("status", "unknown"), "#F0F0F0"),
        "raw_status": judge.get("status", "unknown"),
    }


def _stars(score: Optional[int]) -> tuple[int, int]:
    if not isinstance(score, int):
        return 0, 5
    score = max(1, min(5, score))
    return score, 5 - score


def _overall_assessment(risks: dict) -> tuple[str, str, int]:
    cardio = (risks.get("cardiovascular") or {}).get("score", 3)
    metabolic = (risks.get("metabolic") or {}).get("score", 3)
    diabetes = (risks.get("diabetes") or {}).get("score", 3)
    avg = round((cardio + metabolic + diabetes) / 3)
    avg = max(1, min(5, avg))
    label_map = {5: "优秀", 4: "良好", 3: "一般", 2: "需关注", 1: "需重点干预"}
    text_map = {
        5: "各项指标整体表现优秀，请继续保持。",
        4: "整体代谢功能良好，部分指标有优化空间。",
        3: "代谢功能一般，建议关注异常指标并优化生活方式。",
        2: "存在较明显的代谢异常，建议尽快干预。",
        1: "存在多项严重代谢异常，建议立即就医并系统干预。",
    }
    return label_map[avg], text_map[avg], avg


def _interp(ind: dict, normal_text: str, high_text: str, low_text: str) -> str:
    s = ind.get("raw_status", "unknown")
    if s == "high" or s == "danger":
        return high_text
    if s == "low":
        return low_text
    return normal_text


def build_context(parsed: dict, derived: dict, risks: dict, brand: dict) -> dict:
    ind = parsed.get("indicators", {})
    patient = parsed.get("patient", {})

    overall_label, overall_text, overall_score = _overall_assessment(risks)
    filled, empty = _stars(overall_score)

    cardio = risks.get("cardiovascular") or {}
    metabolic = risks.get("metabolic") or {}
    diabetes = risks.get("diabetes") or {}

    cardio_filled, cardio_empty = _stars(cardio.get("score"))
    metabolic_filled, metabolic_empty = _stars(metabolic.get("score"))

    # Handle logo - check if it's a base64 data URL and needs to be saved to disk
    logo_url = brand.get("logoUrl", "")
    if logo_url and logo_url.startswith("data:"):
        # It's a base64 data URL, save to file for persistence
        import base64, os
        from pathlib import Path
        logo_dir = Path(__file__).resolve().parent.parent / "logs" / "logos"
        logo_dir.mkdir(parents=True, exist_ok=True)
        logo_path = logo_dir / "brand_logo.png"
        # Extract base64 data
        try:
            header, data = logo_url.split(",", 1)
            img_data = base64.b64decode(data)
            logo_path.write_bytes(img_data)
            logo_url = f"/api/logos/brand_logo.png"
        except Exception:
            logo_url = ""
    elif logo_url and not logo_url.startswith("data:") and not logo_url.startswith("http"):
        # It's already a file path or API path
        pass

    tg = _ind(ind, "TG")
    hdl = _ind(ind, "HDL_C")
    ldl = _ind(ind, "LDL_C")
    tch = _ind(ind, "TCH")
    glu = _ind(ind, "GLU")
    ins = _ind(ind, "INS")
    cp = _ind(ind, "C_P")
    hba1c = _ind(ind, "HBA1C")
    avg_glu = _ind(ind, "AVG_GLU")
    gsp = _ind(ind, "GSP")
    hba1 = _ind(ind, "HBA1")
    apo_a1 = _ind(ind, "APO_A1")
    apo_b = _ind(ind, "APO_B")
    alb = _ind(ind, "ALB")

    tg_hdl = derived.get("TG_HDL_RATIO", "-")
    homa = derived.get("HOMA_IR", "-")
    non_hdl = derived.get("NON_HDL_C", "-")
    apo_ratio = derived.get("APO_RATIO", "-")

    def _ratio_color(v, bands):
        if not isinstance(v, (int, float)):
            return "#888"
        for upper, color in bands:
            if v < upper:
                return color
        return bands[-1][1]

    tg_hdl_color = _ratio_color(tg_hdl, [(2.0, "#52A867"), (3.0, "#E8732A"), (999, "#D94040")])
    homa_color = _ratio_color(homa, [(2.0, "#52A867"), (2.5, "#F5C518"), (5.0, "#E8732A"), (999, "#D94040")])
    non_hdl_color = _ratio_color(non_hdl, [(4.1, "#52A867"), (999, "#D94040")])

    cardio_color = LEVEL_COLOR.get(cardio.get("level"), "#888")
    metabolic_color = LEVEL_COLOR.get(metabolic.get("level"), "#888")
    diabetes_color = LEVEL_COLOR.get(diabetes.get("level"), "#888")

    ai_text = (
        f"基于患者糖脂代谢相关指标综合分析：TG {tg['value']} mmol/L ({tg['status']})、"
        f"HDL-C {hdl['value']} mmol/L ({hdl['status']})、LDL-C {ldl['value']} mmol/L ({ldl['status']})、"
        f"GLU {glu['value']} mmol/L ({glu['status']})。"
        f"TG/HDL-C 比值 {tg_hdl}，HOMA-IR {homa}，提示代谢状态{overall_label}。"
    )

    glu_summary = [
        f"空腹血糖 {glu['value']} mmol/L，{glu['status']}",
        f"糖化血红蛋白 A1C {hba1c['value']}%，{hba1c['status']}",
        f"胰岛素 {ins['value']} uU/mL，{ins['status']}",
        f"C肽 {cp['value']} ng/mL，{cp['status']}",
    ]

    ctx = {
        "PRIMARY_COLOR": brand.get("primary", "#1B6FB0"),
        "SECONDARY_COLOR": brand.get("secondary", "#4A9D5E"),
        "COMPANY_NAME": brand.get("companyName", "安为康医学检验"),
        "COMPANY_FULL_NAME": brand.get("companyFullName", "合肥安为康医学检验实验室"),
        "COMPANY_WEBSITE": brand.get("website", ""),
        "COMPANY_PHONE": brand.get("phone", ""),
        "COMPANY_ADDRESS": brand.get("address", ""),
        "LOGO_URL": logo_url,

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

        "TG_VALUE": tg["value"], "TG_REF": tg["ref"], "TG_STATUS": tg["status"], "TG_COLOR": tg["color"], "TG_STATUS_BG": tg["status_bg"],
        "HDL_C_VALUE": hdl["value"], "HDL_C_REF": hdl["ref"], "HDL_C_STATUS": hdl["status"], "HDL_C_COLOR": hdl["color"], "HDL_C_STATUS_BG": hdl["status_bg"],
        "LDL_C_VALUE": ldl["value"], "LDL_C_REF": ldl["ref"], "LDL_C_STATUS": ldl["status"], "LDL_C_COLOR": ldl["color"], "LDL_C_STATUS_BG": ldl["status_bg"],
        "TCH_VALUE": tch["value"], "TCH_REF": tch["ref"], "TCH_STATUS": tch["status"], "TCH_COLOR": tch["color"], "TCH_STATUS_BG": tch["status_bg"],
        "GLU_VALUE": glu["value"], "GLU_REF": glu["ref"], "GLU_STATUS": glu["status"], "GLU_COLOR": glu["color"], "GLU_STATUS_BG": glu["status_bg"],
        "INS_VALUE": ins["value"], "INS_REF": ins["ref"], "INS_STATUS": ins["status"], "INS_COLOR": ins["color"],
        "C_P_VALUE": cp["value"], "C_P_REF": cp["ref"], "C_P_STATUS": cp["status"], "C_P_COLOR": cp["color"],
        "HBA1C_VALUE": hba1c["value"], "HBA1C_REF": hba1c["ref"], "HBA1C_STATUS": hba1c["status"], "HBA1C_COLOR": hba1c["color"],
        "AVG_GLU_VALUE": avg_glu["value"], "AVG_GLU_REF": avg_glu["ref"] or "4.5-7.0", "AVG_GLU_STATUS": avg_glu["status"],
        "GSP_VALUE": gsp["value"], "GSP_REF": gsp["ref"] or "1.65-2.15", "GSP_STATUS": gsp["status"],
        "HBA1_VALUE": hba1["value"], "HBA1_REF": hba1["ref"] or "5.0-7.5", "HBA1_STATUS": hba1["status"],
        "APO_A1_VALUE": apo_a1["value"], "APO_A1_REF": apo_a1["ref"], "APO_A1_STATUS": apo_a1["status"],
        "APO_B_VALUE": apo_b["value"], "APO_B_REF": apo_b["ref"], "APO_B_STATUS": apo_b["status"],
        "ALB_VALUE": alb["value"], "ALB_REF": alb["ref"], "ALB_STATUS": alb["status"],

        "TG_HDL_RATIO_VALUE": tg_hdl,
        "TG_HDL_RATIO_COLOR": tg_hdl_color,
        "TG_HDL_RATIO_INTERPRETATION": _interp(
            {"raw_status": "normal" if isinstance(tg_hdl, (int, float)) and tg_hdl < 2 else ("high" if isinstance(tg_hdl, (int, float)) and tg_hdl < 3 else "danger")},
            "TG/HDL-C 比值正常，提示动脉粥样硬化风险较低。",
            "TG/HDL-C 比值偏高，提示存在小而密 LDL 颗粒增多倾向，需关注动脉粥样硬化风险。",
            "比值偏低。",
        ),

        "HOMA_IR_VALUE": homa,
        "HOMA_IR_COLOR": homa_color,
        "HOMA_IR_STATUS": "正常" if isinstance(homa, (int, float)) and homa < 2.0 else ("临界" if isinstance(homa, (int, float)) and homa < 2.5 else "胰岛素抗性"),
        "HOMA_IR_INTERPRETATION": (
            "HOMA-IR 在正常范围，胰岛素敏感性良好。" if isinstance(homa, (int, float)) and homa < 2.0
            else ("HOMA-IR 处于临界，建议优化饮食与运动。" if isinstance(homa, (int, float)) and homa < 2.5
                  else "HOMA-IR 偏高，提示存在胰岛素抗性，需积极干预。")
        ),

        "NON_HDL_C_VALUE": non_hdl,
        "NON_HDL_C_COLOR": non_hdl_color,
        "NON_HDL_C_INTERPRETATION": (
            "非HDL-C 在参考范围内。" if isinstance(non_hdl, (int, float)) and non_hdl < 4.1
            else "非HDL-C 偏高，提示致动脉粥样硬化脂蛋白总量增加。"
        ),

        "AI_INTERPRETATION_TEXT": ai_text,

        "INS_INTERPRETATION": _interp(ins, "胰岛素水平正常。", "胰岛素分泌过多，可能存在胰岛素抗性。", "胰岛素分泌不足。"),
        "C_P_INTERPRETATION": _interp(cp, "C肽水平正常，胰岛β细胞功能良好。", "C肽偏高。", "C肽偏低。"),

        "GLU_SUMMARY_ITEM1": glu_summary[0],
        "GLU_SUMMARY_ITEM2": glu_summary[1],
        "GLU_SUMMARY_ITEM3": glu_summary[2],
        "GLU_SUMMARY_ITEM4": glu_summary[3],
        "GLU_TIP_TEXT": "建议定期监测血糖与糖化血红蛋白，结合 OGTT 全面评估糖代谢状态。",

        "APO_RATIO_VALUE": apo_ratio,
        "APO_RATIO_STATUS": "良好" if isinstance(apo_ratio, (int, float)) and apo_ratio >= 1.0 else "偏低",
        "HDL_C_INTERPRETATION_TEXT": (
            "HDL-C 偏高通常被视为心血管保护因素，但极度偏高需结合载脂蛋白 A1 与生活方式综合判断。"
            if hdl.get("raw_status") == "high"
            else "HDL-C 在正常范围内，对心血管具有保护作用。"
        ),

        "CARDIO_LEVEL": cardio.get("level", "-"),
        "CARDIO_COLOR": cardio_color,
        "CARDIO_FILLED": cardio_filled,
        "CARDIO_EMPTY": cardio_empty,
        "CARDIO_ITEM1": f"LDL-C {ldl['value']} mmol/L（{ldl['status']}）",
        "CARDIO_ITEM2": f"HDL-C {hdl['value']} mmol/L（{hdl['status']}）",
        "CARDIO_ITEM3": f"TG/HDL-C 比值 {tg_hdl}",
        "CARDIO_INTERPRETATION": f"心血管疾病风险评估为「{cardio.get('level', '-')}」，建议根据具体指标进行针对性管理。",

        "METABOLIC_LEVEL": metabolic.get("level", "-"),
        "METABOLIC_COLOR": metabolic_color,
        "METABOLIC_FILLED": metabolic_filled,
        "METABOLIC_EMPTY": metabolic_empty,
        "METABOLIC_INTERPRETATION": f"代谢综合征风险评估为「{metabolic.get('level', '-')}」。",

        "DIABETES_LEVEL": diabetes.get("level", "-"),
        "DIABETES_COLOR": diabetes_color,
        "DIABETES_TIP": "建议保持规律运动与低碳水饮食，每年进行糖代谢复查。",

        "DIET_PRINCIPLE": "采用低升糖、低饱和脂肪、高膳食纤维的均衡饮食模式，控制总热量摄入，规律三餐，避免暴饮暴食。",
        "GREEN_FOODS": "深色绿叶蔬菜、全谷物、豆类、深海鱼、坚果（少量）、低糖水果（蓝莓、苹果）、橄榄油。",
        "YELLOW_FOODS": "瘦肉、鸡蛋、低脂乳制品、红薯、玉米、香蕉，控制摄入量。",
        "RED_FOODS": "加工肉、油炸食品、含糖饮料、精制糖、动物内脏、肥肉、奶油糕点。",
        "DAILY_DIET_PLAN": "早餐：燕麦+鸡蛋+蓝莓；午餐：糙米饭+清蒸鱼+绿叶蔬菜；晚餐：杂粮粥+豆腐+焯水蔬菜；加餐：原味坚果一小把。",
        "EXERCISE_PRESCRIPTION": "每周 5 次中等强度有氧运动（快走/慢跑/骑行）每次 30-45 分钟；每周 2-3 次抗阻训练（深蹲/俯卧撑/弹力带）；保持每日步数 ≥ 8000。",
        "LIFESTYLE_ADJUSTMENT": "保证每晚 7-8 小时高质量睡眠；戒烟限酒；保持 BMI 在 18.5-24；定期监测血压、腰围。",
        "STRESS_MANAGEMENT": "通过冥想、深呼吸、瑜伽等方式管理压力；保持社交连接；必要时寻求心理咨询支持。",
        "NUTRITION_SUPPLEMENTS": "建议补充：Omega-3（1-2g/日）改善血脂；辅酶 Q10（100mg/日）支持线粒体能量代谢；铬元素（200μg/日）辅助血糖调节；维生素 D3（1000-2000IU/日）。",
        "FUNCTIONAL_MEDICINE": "评估消化系统与代谢平衡状态；建议适当运动与膳食纤维补充支持整体健康。",
    }

    ctx["PAGE_NUM"] = "01"
    return ctx
