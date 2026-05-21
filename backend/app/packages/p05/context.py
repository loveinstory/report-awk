"""P05 压力激素与睡眠状态评估 - 构建 prompt 渲染上下文"""
from app.packages.p05.metrics import STATUS_COLOR, STATUS_TEXT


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


def _ind(key: str, indicators: dict) -> dict:
    item = indicators.get(key) or {}
    v = item.get("value")
    j = item.get("judge", {})
    status_key = j.get("status", "unknown")
    return {
        "value": v if v is not None else "-",
        "ref": item.get("ref", "") or "-",
        "unit": item.get("unit", ""),
        "status": j.get("label", "-"),
        "color": j.get("color", "#888"),
        "status_bg": STATUS_BG.get(status_key, "#F0F0F0"),
        "raw_status": status_key,
    }


def build_context(parsed: dict, derived: dict, risks: dict, brand: dict) -> dict:
    indicators = parsed.get("indicators", {})
    patient = parsed.get("patient", {})

    ctx = {
        "patient": patient,
        "indicators": indicators,
        "derived": derived,
        "risks": risks,
        "brand": brand,
        "pages": [],
    }

    # ACTH
    ctx["acth"] = _ind("ACTH", indicators)
    ctx["cort"] = _ind("CORT", indicators)
    ctx["tsh"] = _ind("TSH", indicators)
    ctx["ft3"] = _ind("FT3", indicators)
    ctx["ft4"] = _ind("FT4", indicators)
    ctx["t3"] = _ind("T3", indicators)
    ctx["t4"] = _ind("T4", indicators)
    ctx["tgab"] = _ind("TGAb", indicators)
    ctx["tpab"] = _ind("TPOAb", indicators)
    ctx["ne"] = _ind("NE", indicators)
    ctx["e"] = _ind("E", indicators)
    ctx["da"] = _ind("DA", indicators)
    ctx["hva"] = _ind("HVA", indicators)
    ctx["vma"] = _ind("VMA", indicators)
    ctx["nmn"] = _ind("NMN", indicators)
    ctx["mn"] = _ind("MN", indicators)
    ctx["mt3"] = _ind("MT_3", indicators)

    # Risk color helpers
    for domain in ("stress_axis", "thyroid", "autonomic"):
        r = risks.get(domain, {})
        r_color = LEVEL_COLOR.get(r.get("level", ""), "#888")
        ctx[f"{domain}_color"] = r_color
        ctx[f"{domain}_score"] = r.get("score", "-")
        ctx[f"{domain}_level"] = r.get("level", "-")

    return ctx