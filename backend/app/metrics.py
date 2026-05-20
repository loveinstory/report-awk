"""衍生指标计算 + 状态判定 + 风险评估"""
from typing import Optional


def compute_derived(indicators: dict) -> dict:
    derived = {}

    tg = _val(indicators, "TG")
    hdl = _val(indicators, "HDL_C")
    ldl = _val(indicators, "LDL_C")
    tch = _val(indicators, "TCH")
    glu = _val(indicators, "GLU")
    ins = _val(indicators, "INS")
    apo_a1 = _val(indicators, "APO_A1")
    apo_b = _val(indicators, "APO_B")

    if tg is not None and hdl is not None and hdl > 0:
        derived["TG_HDL_RATIO"] = round(tg / hdl, 2)
    if ins is not None and glu is not None:
        derived["HOMA_IR"] = round(ins * glu / 22.5, 2)
    if tch is not None and hdl is not None:
        derived["NON_HDL_C"] = round(tch - hdl, 2)
    if apo_a1 is not None and apo_b is not None and apo_b > 0:
        derived["APO_RATIO"] = round(apo_a1 / apo_b, 2)

    return derived


STATUS_RULES = {
    "TG":      {"normal": (0, 1.7), "high": (1.7, 2.3), "danger": (2.3, 999)},
    "TCH":     {"normal": (0, 5.2), "high": (5.2, 6.2), "danger": (6.2, 999)},
    "HDL_C":   {"normal": (1.0, 1.55), "low": (0, 1.0), "high": (1.55, 999)},
    "LDL_C":   {"normal": (0, 3.4), "high": (3.4, 4.1), "danger": (4.1, 999)},
    "GLU":     {"normal": (3.9, 6.1), "high": (6.1, 7.0), "danger": (7.0, 999), "low": (0, 3.9)},
    "INS":     {"normal": (3, 25), "high": (25, 50), "danger": (50, 999), "low": (0, 3)},
    "C_P":     {"normal": (0.81, 3.85), "low": (0, 0.81), "high": (3.85, 999)},
    "HBA1C":   {"normal": (4.2, 6.2), "high": (6.2, 6.5), "danger": (6.5, 999)},
    "APO_A1":  {"normal": (1.2, 1.6), "low": (0, 1.2), "high": (1.6, 999)},
    "APO_B":   {"normal": (0.8, 1.05), "low": (0, 0.8), "high": (1.05, 999)},
}

STATUS_TEXT = {
    "normal": "正常", "high": "偏高", "low": "偏低", "danger": "高风险",
}

STATUS_COLOR = {
    "normal": "#52A867", "high": "#E8732A", "low": "#E8732A", "danger": "#D94040",
}


def judge_status(key: str, value: float) -> dict:
    rule = STATUS_RULES.get(key)
    if not rule or value is None:
        return {"status": "unknown", "label": "-", "color": "#888"}
    for state, (lo, hi) in rule.items():
        if lo <= value < hi:
            return {"status": state, "label": STATUS_TEXT[state], "color": STATUS_COLOR[state]}
    return {"status": "unknown", "label": "-", "color": "#888"}


def assess_risks(indicators: dict, derived: dict) -> dict:
    risks = {}

    tg_hdl = derived.get("TG_HDL_RATIO")
    homa = derived.get("HOMA_IR")
    non_hdl = derived.get("NON_HDL_C")
    ldl = _val(indicators, "LDL_C")
    hdl = _val(indicators, "HDL_C")
    glu = _val(indicators, "GLU")
    hba1c = _val(indicators, "HBA1C")

    cardio_score = 5
    if tg_hdl is not None and tg_hdl >= 3.0: cardio_score -= 2
    elif tg_hdl is not None and tg_hdl >= 2.0: cardio_score -= 1
    if non_hdl is not None and non_hdl >= 4.1: cardio_score -= 1
    if ldl is not None and ldl >= 3.4: cardio_score -= 1
    if hdl is not None and hdl < 1.0: cardio_score -= 1
    cardio_score = max(1, cardio_score)
    risks["cardiovascular"] = {
        "score": cardio_score,
        "level": _level_from_score(cardio_score),
    }

    metabolic_score = 5
    if tg_hdl is not None and tg_hdl >= 2.0: metabolic_score -= 1
    if homa is not None and homa >= 2.5: metabolic_score -= 1
    if hdl is not None and hdl < 1.0: metabolic_score -= 1
    if glu is not None and glu >= 6.1: metabolic_score -= 1
    metabolic_score = max(1, metabolic_score)
    risks["metabolic"] = {
        "score": metabolic_score,
        "level": _level_from_score(metabolic_score),
    }

    diabetes_score = 5
    if glu is not None and glu >= 7.0: diabetes_score -= 3
    elif glu is not None and glu >= 6.1: diabetes_score -= 1
    if hba1c is not None and hba1c >= 6.5: diabetes_score -= 2
    elif hba1c is not None and hba1c >= 6.0: diabetes_score -= 1
    if homa is not None and homa >= 2.5: diabetes_score -= 1
    diabetes_score = max(1, diabetes_score)
    risks["diabetes"] = {
        "score": diabetes_score,
        "level": _level_from_score(diabetes_score),
    }

    return risks


def _level_from_score(score: int) -> str:
    return {5: "极低风险", 4: "低风险", 3: "中等风险", 2: "较高风险", 1: "高风险"}.get(score, "-")


def _val(indicators: dict, key: str) -> Optional[float]:
    item = indicators.get(key)
    return item["value"] if item else None
