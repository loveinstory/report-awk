"""P02 肠道功能 - 衍生指标计算 + 状态判定 + 风险评估"""

STATUS_RULES = {
    "FC": {
        "normal": (0, 50),       # μg/L, <50 normal
        "moderate": (50, 120),   # 50-120 weak positive
        "high": (120, 9999),     # >120 positive/high
    },
    "TOTAL_IGE": {
        "normal": (0, 60),
        "high": (60, 9999),
    },
}

STATUS_TEXT = {
    "normal": "正常",
    "moderate": "弱阳性",
    "high": "阳性",
    "low": "偏低",
}

STATUS_COLOR = {
    "normal": "#52A867",
    "moderate": "#E8732A",
    "high": "#D94040",
    "low": "#888",
}


def judge_status(key: str, value) -> dict:
    if key == "TOTAL_IGE":
        v = _val(value)
        if v is None:
            return {"status": "unknown", "label": "阴性", "color": "#52A867"}
        if v < 60:
            return {"status": "normal", "label": "阴性", "color": "#52A867"}
        if v < 100:
            return {"status": "moderate", "label": "弱阳性", "color": "#E8732A"}
        return {"status": "high", "label": "阳性", "color": "#D94040"}

    if key == "FC":
        if value is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        v = _num(value)
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if v < 50:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        if v < 120:
            return {"status": "moderate", "label": "弱阳性", "color": "#E8732A"}
        return {"status": "high", "label": "阳性", "color": "#D94040"}

    return {"status": "unknown", "label": "-", "color": "#888"}


def _num(v):
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        try:
            return float(v)
        except Exception:
            return None
    return None


def _val(v):
    if v is None:
        return None
    return _num(v)


def compute_derived(indicators: dict) -> dict:
    derived = {}

    fc_item = indicators.get("FC")
    if fc_item:
        derived["FC_DISPLAY"] = fc_item.get("value", "-")
        derived["FC_REF"] = fc_item.get("ref", "≤50") or "≤50"

    ige_item = indicators.get("TOTAL_IGE")
    if ige_item:
        derived["TOTAL_IGE_DISPLAY"] = ige_item.get("value", "-")
        derived["TOTAL_IGE_REF"] = ige_item.get("ref", "<60") or "<60"

    ige_all = indicators.get("IGE_ALL", {}).get("items", {})
    if ige_all:
        positive_count = sum(1 for v in ige_all.values() if v == "阳性")
        derived["IGE_POSITIVE_COUNT"] = positive_count
        derived["IGE_TOTAL_ITEMS"] = len(ige_all)

    return derived


def assess_risks(indicators: dict, derived: dict) -> dict:
    risks = {}

    # --- 肠道炎症风险 ---
    fc_item = indicators.get("FC")
    fc_score = 5
    if fc_item:
        v = _num(fc_item.get("value"))
        if v is not None:
            if v >= 120:
                fc_score -= 3
            elif v >= 50:
                fc_score -= 1
    fc_score = max(1, fc_score)
    risks["gut_inflammation"] = {
        "score": fc_score,
        "level": _level_from_score(fc_score),
    }

    # --- 过敏风险 ---
    ige_all = indicators.get("IGE_ALL", {}).get("items", {})
    allergy_score = 5
    if ige_all:
        positive_count = sum(1 for v in ige_all.values() if v == "阳性")
        if positive_count >= 5:
            allergy_score -= 3
        elif positive_count >= 2:
            allergy_score -= 2
        elif positive_count >= 1:
            allergy_score -= 1

    ige_item = indicators.get("TOTAL_IGE")
    if ige_item:
        v = _num(ige_item.get("value"))
        if v is not None and v >= 100:
            allergy_score -= 1

    allergy_score = max(1, allergy_score)
    risks["allergy"] = {
        "score": allergy_score,
        "level": _level_from_score(allergy_score),
    }

    # --- 消化吸收功能风险 ---
    digestion_score = 5
    if fc_item:
        v = _num(fc_item.get("value"))
        if v is not None and v >= 50:
            digestion_score -= 1
    digestion_score = max(1, digestion_score)
    risks["digestion"] = {
        "score": digestion_score,
        "level": _level_from_score(digestion_score),
    }

    return risks


def _level_from_score(score: int) -> str:
    return {
        5: "极低风险",
        4: "低风险",
        3: "中等风险",
        2: "较高风险",
        1: "高风险",
    }.get(score, "-")