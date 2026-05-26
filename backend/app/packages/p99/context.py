"""P99 深度肠道菌群健康管理评估 - 构建 prompt 渲染上下文"""
from .metrics import STATUS_COLOR, STATUS_TEXT


STATUS_BG = {
    "normal": "#E8F5E9",
    "warning": "#FFF3E0",
    "danger": "#FCE8E8",
    "unknown": "#F0F0F0",
}


def _risk_color(level: str) -> str:
    if "注意" in level or "中" in level:
        return "#E8732A"
    if "高" in level:
        return "#D94040"
    return "#52A867"


def _format_phyla(items: list) -> str:
    """Format phylum items for prompt."""
    lines = []
    for p in items[:5]:
        lines.append(f"{p['name']}({p['latin']}) {p['abundance']}%")
    return "; ".join(lines)


def _format_genera(items: list) -> str:
    """Format genus items for prompt."""
    lines = []
    for g in items[:15]:
        lines.append(f"{g['name']}({g['latin']}) {g['abundance']}%")
    return "; ".join(lines)


def _format_bacteria(items: list, label: str) -> str:
    """Format bacteria items for prompt."""
    if not items:
        return f"{label}: 无数据"
    lines = [f"{label}:"]
    for item in items[:10]:
        name = item.get('name', '')
        latin = item.get('latin', '')
        val = item.get('value')
        val_str = f"{val:.4f}" if val is not None else "ND"
        lines.append(f"  {name}({latin}): {val_str}%")
    return "\n".join(lines)


# Helper: find bacteria by name keyword
def _find_bacteria(items: list, keywords: list) -> dict | None:
    for item in items:
        name = item.get("name", "")
        if any(kw in name for kw in keywords):
            return item
    return None

def _bact_val(item: dict) -> str:
    v = item.get("value")
    if v is None:
        return "未检出"
    try:
        return f"{float(v):.4f}%"
    except (ValueError, TypeError):
        return str(v)

def build_context(parsed: dict, derived: dict, risks: dict, brand: dict) -> dict:
    indicators = parsed.get("indicators", {})
    patient = parsed.get("patient", {})

    gmhi = derived.get("GMHI", "-")
    gmhi_level = derived.get("GMHI_LEVEL", {})
    shannon = derived.get("SHANNON_INDEX", "-")
    shannon_level = derived.get("SHANNON_LEVEL", {})
    be = derived.get("BE_INDEX", "-")
    be_level = derived.get("BE_LEVEL", {})
    ia = derived.get("INTESTINAL_AGE")
    ia_level = derived.get("INTESTINAL_AGE_LEVEL", {})
    fb = derived.get("FB_RATIO", "-")
    imm = derived.get("IMMUNITY")
    enterotype = derived.get("ENTEROTYPE", "-")
    dysbiosis = derived.get("DYSBIOSIS_LEVEL", "-")
    top_phyla = derived.get("TOP_PHYLA", [])
    top_genera = derived.get("TOP_GENERA", [])
    risks_data = derived.get("DISEASE_RISKS", [])
    beneficial = derived.get("BENEFICIAL_BACTERIA", [])
    harmful = derived.get("HARMFUL_BACTERIA", [])
    neutral = derived.get("NEUTRAL_BACTERIA", [])

    gut_risk = risks.get("gut_health", {})
    micro_risk = risks.get("microbiome", {})
    imm_risk = risks.get("immune", {})

    # Primary/secondary colors from brand or default
    primary = brand.get("primary", "#0052D9") if brand else "#0052D9"
    secondary = brand.get("secondary", "#2BA471") if brand else "#2BA471"

    # ─── Derived: immunity values ───
    imm_score_val = "正常"
    anti_score_val = "正常"
    imm_status = "正常"
    anti_status = "正常"
    if imm:
        imm_val = imm.get("intestinal_immunity")
        anti_val = imm.get("intestinal_anti_inflammatory")
        if imm_val is not None:
            imm_score_val = str(round(imm_val, 2))
            imm_status = "正常" if 10 <= imm_val <= 20 else "偏低"
        if anti_val is not None:
            anti_score_val = str(round(anti_val, 2))
            anti_status = "正常" if 0.5 <= anti_val <= 3 else "偏低"

    # ─── Derived: priority list ───
    gut_level_val = gut_risk.get("level", "待评估")
    if "预警" in gmhi_level.get("label", ""):
        priority_list = [
            "第一优先级：提升菌群多样性与生态韧性",
            "第二优先级：修复定植抗力与益生菌结构",
            "第三优先级：管理代谢与肠肝轴风险",
            "第四优先级：改善睡眠与肠脑轴",
            "第五优先级：补足维生素K族与黏膜营养",
        ]
    else:
        priority_list = [
            "第一优先级：维持菌群多样性",
            "第二优先级：优化定植抗力",
            "第三优先级：持续抗炎饮食管理",
            "第四优先级：睡眠与压力管理",
            "第五优先级：定期复查监测",
        ]

    ctx = {
        "patient": patient,
        "indicators": indicators,
        "derived": derived,
        "risks": risks,
        "brand": brand,
        "pages": [],
        # Patient info
        "NAME": patient.get("name", "未知"),
        "GENDER": patient.get("gender", "未知"),
        "AGE": patient.get("age", "未知"),
        "REPORT_DATE": patient.get("report_date", "2026年"),
        "SAMPLE_ID": patient.get("sample_id", "-"),
        # Core indices
        "GMHI": gmhi,
        "GMHI_STATUS": gmhi_level.get("label", "-"),
        "GMHI_COLOR": gmhi_level.get("color", "#888"),
        "GMHI_SCORE": gmhi_level.get("score", 3),
        "GMHI_LEVEL": gmhi_level,
        "SHANNON_INDEX": shannon,
        "SHANNON_STATUS": shannon_level.get("label", "-"),
        "BE_INDEX": be,
        "BE_STATUS": be_level.get("label", "-"),
        "BE_COLOR": be_level.get("color", "#888"),
        "FB_RATIO": fb if fb != "-" else "-",
        "ENTEROTYPE": enterotype,
        "DYSBIOSIS": dysbiosis,
        # Intestinal age
        "GUT_AGE": ia.get("age") if ia else "-",
        "INTESTINAL_AGE": ia,
        "AGE_DEVIATION": ia.get("deviation") if ia else "-",
        # Immunity
        "IMMUNITY": imm,
        "IMMUNITY_SCORE": imm_score_val,
        "IMMUNITY_STATUS": imm_status,
        "ANTI_SCORE": anti_score_val,
        "ANTI_STATUS": anti_status,
        # Metabolism status
        "VB_STATUS": "正常",
        "SCFA_STATUS": "正常",
        "NEURO_STATUS": "正常",
        "ANTI_STATUS_MET": "正常",
        "VK_STATUS": "正常",
        "MACRO_STATUS": "正常",
        # Barrier
        "BARRIER_STATUS": "正常",
        "ANTI_INFLAM": derived.get("ANTI_INFLAM", "正常"),
        # Phylum/Genus
        "PHYLA_TEXT": _format_phyla(top_phyla),
        "GENERA_TEXT": _format_genera(top_genera),
        "TOP_PHYLA": top_phyla,
        "TOP_GENERA": top_genera,
        "PHYLA_COUNT": len(top_phyla),
        "GENERA_COUNT": len(top_genera),
        # Bacteria - beneficial
        "BENEFICIAL_BACTERIA": beneficial,
        "BENEFICIAL_COUNT": len(beneficial),
        "HARMFUL_BACTERIA": harmful,
        "HARMFUL_COUNT": len(harmful),
        "NEUTRAL_BACTERIA": neutral,
        "NEUTRAL_COUNT": len(neutral),
        "BENEFICIAL_TEXT": _format_bacteria(beneficial[:10], "有益菌"),
        "HARMFUL_TEXT": _format_bacteria(harmful[:5], "有害菌"),
        "NEUTRAL_TEXT": _format_bacteria(neutral[:10], "中性菌"),
        # Specific bacteria for page 4 & 5
        "FAECALIBACTERIUM": _bact_val(_find_bacteria(beneficial, ["粪杆菌", "Faecalibacterium"]) or {}),
        "PRAUSNITZII": _bact_val(_find_bacteria(beneficial, ["普拉梭菌", "Faecalibacterium prausnitzii"]) or {}),
        "BIFIDOBACTERIUM": _bact_val(_find_bacteria(beneficial, ["双歧杆菌", "Bifidobacterium"]) or {}),
        # Specific pathogens for page 6
        "E_COLI": _bact_val(_find_bacteria(harmful, ["大肠埃希菌", "Escherichia", "E. coli"]) or {}),
        "KLEBSIELLA": _bact_val(_find_bacteria(harmful, ["肺炎克雷伯菌", "Klebsiella"]) or {}),
        "H_PYLORI": _bact_val(_find_bacteria(harmful, ["幽门螺杆菌", "Helicobacter"]) or {}),
        "CLOSTRIDIUM": _bact_val(_find_bacteria(harmful, ["艰难梭菌", "Clostridium difficile"]) or {}),
        "STAPH": _bact_val(_find_bacteria(harmful, ["金黄色葡萄球菌", "Staphylococcus"]) or {}),
        "SALMONELLA": _bact_val(_find_bacteria(harmful, ["沙门菌", "Salmonella"]) or {}),
        # Risks
        "GUT_RISK_SCORE": gut_risk.get("score", 3),
        "GUT_RISK_LEVEL": gut_risk.get("level", "-"),
        "MICRO_RISK_SCORE": micro_risk.get("score", 3),
        "MICRO_RISK_LEVEL": micro_risk.get("level", "-"),
        "IMM_RISK_SCORE": imm_risk.get("score", 3),
        "IMM_RISK_LEVEL": imm_risk.get("level", "-"),
        "RISK_COLOR": _risk_color(gut_risk.get("level", "")),
        # Priority list for summary page
        "PRIORITY_LIST": priority_list,
        # Disease risks
        "DISEASE_RISKS": risks_data,
        "DISEASE_COUNT": len(risks_data),
        # Colors
        "PRIMARY_COLOR": primary,
        "SECONDARY_COLOR": secondary,
        # Company info
        "COMPANY_NAME": brand.get("companyName", "合肥安为康医学检验") if brand else "合肥安为康医学检验",
        "COMPANY_FULL": brand.get("companyFullName", "合肥安为康医学检验实验室") if brand else "合肥安为康医学检验实验室",
        "COMPANY_PHONE": brand.get("phone", "400-158-1959") if brand else "400-158-1959",
        "COMPANY_ADDRESS": brand.get("address", "合肥市庐阳区临泉路7266号安创大楼") if brand else "合肥市庐阳区临泉路7266号安创大楼",
        "COMPANY_WEBSITE": brand.get("website", "www.anweikang.com") if brand else "www.anweikang.com",
    }
    return ctx
    indicators = parsed.get("indicators", {})
    patient = parsed.get("patient", {})

    gmhi = derived.get("GMHI", "-")
    gmhi_level = derived.get("GMHI_LEVEL", {})
    shannon = derived.get("SHANNON_INDEX", "-")
    shannon_level = derived.get("SHANNON_LEVEL", {})
    be = derived.get("BE_INDEX", "-")
    be_level = derived.get("BE_LEVEL", {})
    ia = derived.get("INTESTINAL_AGE")
    ia_level = derived.get("INTESTINAL_AGE_LEVEL", {})
    fb = derived.get("FB_RATIO", "-")
    imm = derived.get("IMMUNITY")
    enterotype = derived.get("ENTEROTYPE", "-")
    dysbiosis = derived.get("DYSBIOSIS_LEVEL", "-")
    top_phyla = derived.get("TOP_PHYLA", [])
    top_genera = derived.get("TOP_GENERA", [])
    risks_data = derived.get("DISEASE_RISKS", [])
    beneficial = derived.get("BENEFICIAL_BACTERIA", [])
    harmful = derived.get("HARMFUL_BACTERIA", [])
    neutral = derived.get("NEUTRAL_BACTERIA", [])

    gut_risk = risks.get("gut_health", {})
    micro_risk = risks.get("microbiome", {})
    imm_risk = risks.get("immune", {})

    # Primary/secondary colors from brand or default
    primary = brand.get("primary", "#0052D9") if brand else "#0052D9"
    secondary = brand.get("secondary", "#2BA471") if brand else "#2BA471"

    ctx = {
        "patient": patient,
        "indicators": indicators,
        "derived": derived,
        "risks": risks,
        "brand": brand,
        "pages": [],
        # Patient info
        "NAME": patient.get("name", "未知"),
        "GENDER": patient.get("gender", "未知"),
        "AGE": patient.get("age", "未知"),
        "REPORT_DATE": patient.get("reportDate", "2026年"),
        # Core indices
        "GMHI": gmhi,
        "GMHI_STATUS": gmhi_level.get("label", "-"),
        "GMHI_COLOR": gmhi_level.get("color", "#888"),
        "GMHI_SCORE": gmhi_level.get("score", 3),
        "GMHI_LEVEL": gmhi_level,
        "SHANNON_INDEX": shannon,
        "SHANNON_STATUS": shannon_level.get("label", "-"),
        "BE_INDEX": be,
        "BE_STATUS": be_level.get("label", "-"),
        "BE_COLOR": be_level.get("color", "#888"),
        "FB_RATIO": fb if fb != "-" else "-",
        "ENTEROTYPE": enterotype,
        "DYSBIOSIS": dysbiosis,
        # Intestinal age
        "GUT_AGE": ia.get("age") if ia else "-",
        "INTESTINAL_AGE": ia,
        "AGE_DEVIATION": ia.get("deviation") if ia else "-",
        # Immunity
        "IMMUNITY": imm,
        "IMMUNITY_SCORE": imm_risk.get("score", 3),
        "IMMUNITY_LEVEL": imm_risk.get("level", "-"),
        # Metabolism status (placeholder - derived from indicators)
        "VB_STATUS": "正常",
        "SCFA_STATUS": "正常",
        "NEURO_STATUS": "正常",
        "ANTI_STATUS": "正常",
        # Barrier
        "BARRIER_STATUS": "正常",
        "ANTI_INFLAM": derived.get("ANTI_INFLAM", "正常"),
        # Phylum/Genus
        "PHYLA_TEXT": _format_phyla(top_phyla),
        "GENERA_TEXT": _format_genera(top_genera),
        "PHYLA_COUNT": len(top_phyla),
        "GENERA_COUNT": len(top_genera),
        # Bacteria
        "BENEFICIAL_BACTERIA": beneficial,
        "BENEFICIAL_COUNT": len(beneficial),
        "HARMFUL_BACTERIA": harmful,
        "HARMFUL_COUNT": len(harmful),
        "NEUTRAL_BACTERIA": neutral,
        "NEUTRAL_COUNT": len(neutral),
        "BENEFICIAL_TEXT": _format_bacteria(beneficial[:10], "有益菌"),
        "HARMFUL_TEXT": _format_bacteria(harmful[:5], "有害菌"),
        "NEUTRAL_TEXT": _format_bacteria(neutral[:10], "中性菌"),
        # Risks
        "GUT_RISK_SCORE": gut_risk.get("score", 3),
        "GUT_RISK_LEVEL": gut_risk.get("level", "-"),
        "MICRO_RISK_SCORE": micro_risk.get("score", 3),
        "MICRO_RISK_LEVEL": micro_risk.get("level", "-"),
        "IMM_RISK_SCORE": imm_risk.get("score", 3),
        "IMM_RISK_LEVEL": imm_risk.get("level", "-"),
        "RISK_COLOR": _risk_color(gut_risk.get("level", "")),
        # Priority items for summary page
        "PRIORITY_ITEMS": "代谢风险、心血管风险、肠道炎症",
        # Disease risks
        "DISEASE_RISKS": risks_data,
        "DISEASE_COUNT": len(risks_data),
        # Colors
        "PRIMARY_COLOR": primary,
        "SECONDARY_COLOR": secondary,
        # Company info
        "COMPANY_NAME": brand.get("companyName", "合肥安为康医学检验") if brand else "合肥安为康医学检验",
        "COMPANY_FULL": brand.get("companyFullName", "合肥安为康医学检验实验室") if brand else "合肥安为康医学检验实验室",
        "COMPANY_PHONE": brand.get("phone", "400-158-1959") if brand else "400-158-1959",
        "COMPANY_ADDRESS": brand.get("address", "合肥市庐阳区临泉路7266号安创大楼") if brand else "合肥市庐阳区临泉路7266号安创大楼",
        "COMPANY_WEBSITE": brand.get("website", "www.anweikang.com") if brand else "www.anweikang.com",
    }
    return ctx