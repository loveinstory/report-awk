"""P05 压力激素与睡眠状态评估 - 指标状态判断、派生计算、风险评估"""

STATUS_TEXT = {
    "normal": "正常",
    "moderate": "轻度异常",
    "high": "显著升高",
    "low": "偏低",
    "unknown": "-",
}

STATUS_COLOR = {
    "normal": "#52A867",
    "moderate": "#E8732A",
    "high": "#D94040",
    "low": "#E8732A",
    "unknown": "#888",
}


def _num(value) -> float | None:
    try:
        return float(str(value).replace("<", "").replace(">", "").replace("=", "").strip())
    except (ValueError, TypeError):
        return None


def judge_status(key: str, value) -> dict:
    """Return status dict for a given indicator key and value."""
    v = _num(value)

    if key == "ACTH":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if 1.59 <= v <= 13.98:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        if v < 1.59:
            return {"status": "low", "label": "偏低", "color": "#E8732A"}
        return {"status": "high", "label": "升高", "color": "#D94040"}

    if key == "CORT":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        # Morning reference: 125.5-574.4; Afternoon: 69.5-343.5
        if 125.5 <= v <= 574.4:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        if v < 125.5:
            return {"status": "low", "label": "偏低", "color": "#E8732A"}
        return {"status": "high", "label": "升高", "color": "#D94040"}

    if key == "NE":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if v <= 4.43:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        return {"status": "high", "label": "升高", "color": "#D94040"}

    if key == "E":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if v <= 0.61:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        return {"status": "high", "label": "升高", "color": "#D94040"}

    if key == "DA":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if v <= 0.20:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        return {"status": "high", "label": "升高", "color": "#D94040"}

    if key == "HVA":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if v < 182:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        return {"status": "high", "label": "升高", "color": "#D94040"}

    if key == "VMA":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if v < 101:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        return {"status": "high", "label": "升高", "color": "#D94040"}

    if key == "MN":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if v < 0.90:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        return {"status": "high", "label": "升高", "color": "#D94040"}

    if key == "NMN":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if v < 0.77:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        return {"status": "high", "label": "升高", "color": "#D94040"}

    if key == "MT_3":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if v < 0.11:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        return {"status": "high", "label": "升高", "color": "#D94040"}

    if key == "FT3":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if 2.69 <= v <= 5.85:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        if v < 2.69:
            return {"status": "low", "label": "偏低", "color": "#E8732A"}
        return {"status": "high", "label": "升高", "color": "#D94040"}

    if key == "FT4":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if 9.14 <= v <= 19.3:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        if v < 9.14:
            return {"status": "low", "label": "偏低", "color": "#E8732A"}
        return {"status": "high", "label": "升高", "color": "#D94040"}

    if key == "T3":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if 0.77 <= v <= 2.41:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        if v < 0.77:
            return {"status": "low", "label": "偏低", "color": "#E8732A"}
        return {"status": "high", "label": "升高", "color": "#D94040"}

    if key == "T4":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if 62.29 <= v <= 150.84:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        if v < 62.29:
            return {"status": "low", "label": "偏低", "color": "#E8732A"}
        return {"status": "high", "label": "升高", "color": "#D94040"}

    if key == "TSH":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if 0.28 <= v <= 4.3:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        if v < 0.28:
            return {"status": "low", "label": "偏低", "color": "#E8732A"}
        return {"status": "high", "label": "显著升高", "color": "#D94040"}

    if key == "TGAb":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if v < 4.11:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        return {"status": "high", "label": "升高", "color": "#D94040"}

    if key == "TPOAb":
        if v is None:
            return {"status": "unknown", "label": "-", "color": "#888"}
        if v < 5.63:
            return {"status": "normal", "label": "正常", "color": "#52A867"}
        return {"status": "high", "label": "显著升高", "color": "#D94040"}

    return {"status": "unknown", "label": "-", "color": "#888"}


def compute_derived(indicators: dict) -> dict:
    """Compute derived metrics for P05."""
    derived = {}

    acth = indicators.get("ACTH", {})
    cort = indicators.get("CORT", {})
    tsh = indicators.get("TSH", {})
    tpab = indicators.get("TPOAb", {})
    tgab = indicators.get("TGAb", {})
    ne = indicators.get("NE", {})
    hva = indicators.get("HVA", {})
    vma = indicators.get("VMA", {})

    # HPA axis summary
    acth_v = _num(acth.get("value"))
    cort_v = _num(cort.get("value"))
    if acth_v is not None and cort_v is not None:
        if 1.59 <= acth_v <= 13.98 and 125.5 <= cort_v <= 574.4:
            derived["HPA_STATUS"] = "正常"
        elif cort_v > 574.4 or acth_v > 13.98:
            derived["HPA_STATUS"] = "升高"
        elif cort_v < 125.5 or acth_v < 1.59:
            derived["HPA_STATUS"] = "偏低"
        else:
            derived["HPA_STATUS"] = "需关注"
    else:
        derived["HPA_STATUS"] = "-"

    # Thyroid status
    tsh_v = _num(tsh.get("value"))
    ft4_v = _num(indicators.get("FT4", {}).get("value"))
    ft3_v = _num(indicators.get("FT3", {}).get("value"))
    tpab_v = _num(tpab.get("value"))
    tgab_v = _num(tgab.get("value"))

    if tsh_v is not None:
        if tsh_v > 10:
            derived["THYROID_STATUS"] = "甲减"
        elif tsh_v < 0.28:
            derived["THYROID_STATUS"] = "甲亢"
        elif 0.28 <= tsh_v <= 4.3:
            derived["THYROID_STATUS"] = "正常"
        else:
            derived["THYROID_STATUS"] = "需复查"
    else:
        derived["THYROID_STATUS"] = "-"

    # Autoimmune thyroiditis flag
    if tpab_v is not None and tgab_v is not None:
        if tpab_v > 100 or tgab_v > 4.11:
            derived["THYROID_AUTOIMMUNE"] = "阳性"
            derived["THYROID_NOTE"] = "桥本甲状腺炎"
        else:
            derived["THYROID_AUTOIMMUNE"] = "阴性"
            derived["THYROID_NOTE"] = "-"
    else:
        derived["THYROID_AUTOIMMUNE"] = "-"
        derived["THYROID_NOTE"] = "-"

    # Sympathetic tone
    ne_v = _num(ne.get("value"))
    if ne_v is not None:
        if ne_v < 0.41:
            derived["SYMPATHETIC_TONE"] = "偏低"
        elif ne_v > 4.43:
            derived["SYMPATHETIC_TONE"] = "偏高"
        else:
            derived["SYMPATHETIC_TONE"] = "正常"
    else:
        derived["SYMPATHETIC_TONE"] = "-"

    # Dopamine代谢
    hva_v = _num(hva.get("value"))
    vma_v = _num(vma.get("value"))
    if hva_v is not None and vma_v is not None:
        if hva_v < 182 and vma_v < 101:
            derived["CATECHOLAMINE_METABOLISM"] = "正常"
        else:
            derived["CATECHOLAMINE_METABOLISM"] = "异常"
    else:
        derived["CATECHOLAMINE_METABOLISM"] = "-"

    # Total items count
    derived["TOTAL_INDICATORS"] = len(indicators)

    # Abnormal count
    abnormal_keys = ["ACTH", "CORT", "TSH", "TPOAb", "TGAb"]
    abnormal_count = 0
    for k in abnormal_keys:
        item = indicators.get(k, {})
        st = judge_status(k, item.get("value"))
        if st["status"] in ("high", "low"):
            abnormal_count += 1
    derived["ABNORMAL_COUNT"] = abnormal_count

    return derived


def assess_risks(indicators: dict, derived: dict) -> dict:
    """Assess risks for P05 - stress axis, thyroid, sympathetic nervous system."""
    tsh = _num(indicators.get("TSH", {}).get("value"))
    tpab = _num(indicators.get("TPOAb", {}).get("value"))
    tgab = _num(indicators.get("TGAb", {}).get("value"))
    cort = _num(indicators.get("CORT", {}).get("value"))
    ne = _num(indicators.get("NE", {}).get("value"))

    # Stress axis risk
    stress_score = 5
    stress_level = "极低风险"
    if cort is not None and cort > 574.4:
        stress_score = 8
        stress_level = "较高风险"
    elif cort is not None and cort < 125.5:
        stress_score = 7
        stress_level = "中等风险"
    elif cort is not None and 125.5 <= cort <= 574.4:
        stress_score = 3
        stress_level = "低风险"

    # Thyroid risk
    thyroid_score = 5
    thyroid_level = "极低风险"
    if tsh is not None and tsh > 10:
        thyroid_score = 9
        thyroid_level = "高风险"
    elif tsh is not None and 4.3 < tsh <= 10:
        thyroid_score = 7
        thyroid_level = "中等风险"
    elif tpab is not None and tpab > 100:
        thyroid_score = 8
        thyroid_level = "较高风险"

    # Autonomic/sympathetic risk
    autonomic_score = 5
    autonomic_level = "极低风险"
    if ne is not None and ne > 4.43:
        autonomic_score = 7
        autonomic_level = "中等风险"
    elif ne is not None and ne < 0.41:
        autonomic_score = 6
        autonomic_level = "低风险"

    return {
        "stress_axis": {"score": stress_score, "level": stress_level},
        "thyroid": {"score": thyroid_score, "level": thyroid_level},
        "autonomic": {"score": autonomic_score, "level": autonomic_level},
    }