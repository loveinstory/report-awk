"""P99 深度肠道菌群健康管理评估 - 派生指标计算 + 风险评估"""
from .parser import _parse_num


# GMHI 等级
def _gmhi_level(gmhi: float) -> dict:
    if gmhi >= 60:
        return {"status": "normal", "label": "正常", "color": "#52A867", "score": 5}
    elif gmhi >= 40:
        return {"status": "warning", "label": "健康风险预警", "color": "#E8732A", "score": 3}
    else:
        return {"status": "danger", "label": "高风险", "color": "#D94040", "score": 1}


# Shannon 指数等级
def _shannon_level(shannon: float) -> dict:
    if shannon >= 3.5:
        return {"status": "normal", "label": "正常", "color": "#52A867"}
    elif shannon >= 2.5:
        return {"status": "warning", "label": "偏低", "color": "#E8732A"}
    else:
        return {"status": "danger", "label": "偏低显著", "color": "#D94040"}


# B/E 指数等级
def _be_level(be: float) -> dict:
    if be > 1:
        return {"status": "normal", "label": "正常", "color": "#52A867"}
    elif be >= 0.01:
        return {"status": "warning", "label": "一度损伤", "color": "#E8732A"}
    elif be >= 0.001:
        return {"status": "danger", "label": "二度损伤", "color": "#D94040"}
    else:
        return {"status": "danger", "label": "三度损伤", "color": "#D94040"}


# 肠道年龄偏差评估
def _intestinal_age_deviation_level(deviation: int) -> dict:
    if deviation <= 3:
        return {"status": "normal", "label": "正常", "color": "#52A867"}
    elif deviation <= 5:
        return {"status": "warning", "label": "轻度偏高", "color": "#E8732A"}
    else:
        return {"status": "danger", "label": "显著偏高", "color": "#D94040"}


def compute_derived(indicators: dict) -> dict:
    derived = {}
    gmhi_val = indicators.get("GMHI", {}).get("value")
    if gmhi_val is not None:
        derived["GMHI"] = gmhi_val
        derived["GMHI_LEVEL"] = _gmhi_level(gmhi_val)

    shannon_val = indicators.get("SHANNON_INDEX", {}).get("value")
    if shannon_val is not None:
        derived["SHANNON_INDEX"] = shannon_val
        derived["SHANNON_LEVEL"] = _shannon_level(shannon_val)

    be_val = indicators.get("BE_INDEX", {}).get("value")
    if be_val is not None:
        derived["BE_INDEX"] = be_val
        derived["BE_LEVEL"] = _be_level(be_val)

    ia_val = indicators.get("INTESTINAL_AGE")
    if ia_val:
        derived["INTESTINAL_AGE"] = ia_val
        dev = ia_val.get("deviation")
        if dev is not None:
            derived["INTESTINAL_AGE_LEVEL"] = _intestinal_age_deviation_level(dev)

    imm_val = indicators.get("IMMUNITY")
    if imm_val:
        derived["IMMUNITY"] = imm_val

    fb_val = indicators.get("FB_RATIO", {}).get("value")
    if fb_val is not None:
        derived["FB_RATIO"] = fb_val
    else:
        # Calculate from phyla if not parsed
        phyla = indicators.get("PHYLUM", {}).get("items", [])
        for p in phyla:
            if "厚壁菌门" in p["name"]:
                f_val = p["abundance"]
                for p2 in phyla:
                    if "拟杆菌门" in p2["name"]:
                        derived["FB_RATIO"] = round(f_val / p2["abundance"], 3) if p2["abundance"] else None

    et_val = indicators.get("ENTEROTYPE", {}).get("value")
    if et_val:
        derived["ENTEROTYPE"] = et_val

    phyla = indicators.get("PHYLUM", {}).get("items", [])
    genera = indicators.get("GENUS", {}).get("items", [])

    # Enterotype from top genus
    if genera and not et_val:
        top_genus = max(genera, key=lambda g: g["abundance"])
        derived["ENTEROTYPE"] = top_genus["name"]
        derived["ENTEROTYPE_LATIN"] = top_genus["latin"]

    # Top phyla
    top_phyla = sorted(phyla, key=lambda p: p["abundance"], reverse=True)[:5]
    derived["TOP_PHYLA"] = top_phyla

    # Top genera
    top_genera = sorted(genera, key=lambda g: g["abundance"], reverse=True)[:15]
    derived["TOP_GENERA"] = top_genera

    # Bacteria counts
    beneficial = indicators.get("BENEFICIAL_BACTERIA", {}).get("items", [])
    harmful = indicators.get("HARMFUL_BACTERIA", {}).get("items", [])
    neutral = indicators.get("NEUTRAL_BACTERIA", {}).get("items", [])
    derived["BENEFICIAL_BACTERIA"] = beneficial
    derived["BENEFICIAL_COUNT"] = len(beneficial)
    derived["HARMFUL_BACTERIA"] = harmful
    derived["HARMFUL_COUNT"] = len(harmful)
    derived["NEUTRAL_BACTERIA"] = neutral
    derived["NEUTRAL_COUNT"] = len(neutral)

    # Disease risks
    risks_data = indicators.get("DISEASE_RISKS", {}).get("items", [])
    derived["DISEASE_RISKS"] = risks_data

    # Overall dysbiosis level
    if gmhi_val and gmhi_val < 40:
        derived["DYSBIOSIS_LEVEL"] = "重度紊乱"
    elif gmhi_val and gmhi_val < 60:
        derived["DYSBIOSIS_LEVEL"] = "轻度失调"
    else:
        derived["DYSBIOSIS_LEVEL"] = "正常"

    return derived


def judge_status(key: str, value, ref: str = "") -> dict:
    """Judge indicator status for P99 indicators."""
    num = _parse_num(str(value)) if value is not None else None
    if num is None:
        return {"status": "unknown", "label": "-", "color": "#888"}

    if key == "GMHI":
        return _gmhi_level(num)
    if key == "BE_INDEX":
        return _be_level(num)
    if key in ("PHYLUM", "GENUS", "DISEASE_RISKS"):
        return {"status": "unknown", "label": "-", "color": "#888"}

    return {"status": "unknown", "label": "-", "color": "#888"}


def assess_risks(indicators: dict, derived: dict) -> dict:
    """Assess overall risk levels for P99 report."""
    gmhi = derived.get("GMHI", 0)
    be = derived.get("BE_INDEX", 999)
    dysbiosis = derived.get("DYSBIOSIS_LEVEL", "正常")

    # Overall gut health score (1-5)
    score = 5
    if gmhi < 40 or be < 0.01 or dysbiosis == "重度紊乱":
        score = 1
    elif gmhi < 50 or be < 0.1:
        score = 2
    elif gmhi < 60 or be < 1:
        score = 3
    elif gmhi < 70:
        score = 4

    level_map = {5: "极低风险", 4: "低风险", 3: "中等风险", 2: "较高风险", 1: "高风险"}
    level = level_map.get(score, "一般")

    return {
        "gut_health": {"score": score, "level": level},
        "microbiome": {"score": score, "level": level},
        "immune": {"score": score, "level": level},
    }


# Color constants
STATUS_COLOR = {
    "normal": "#52A867",
    "warning": "#E8732A",
    "danger": "#D94040",
    "unknown": "#888888",
}

STATUS_TEXT = {
    "normal": "正常",
    "warning": "预警",
    "danger": "高风险",
    "unknown": "-",
}

STATUS_BG = {
    "normal": "#E8F5E9",
    "warning": "#FFF3E0",
    "danger": "#FCE8E8",
    "unknown": "#F0F0F0",
}