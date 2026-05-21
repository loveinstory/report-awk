"""P02 肠道功能综合评估 - 体检报告解析: 粪便钙卫蛋白、过敏原全套、特异性总IgE"""
import re
from pathlib import Path

import pdfplumber


INDICATOR_ALIASES = {
    "FC":        ["粪便钙卫蛋白", "钙卫蛋白检测(Cal)", "钙卫蛋白检测（Cal）", "钙卫蛋白", " fecal calprotectin", "Fcal", "FC"],
    "TOTAL_IGE": ["特异性总IgE", "总IgE", "总免疫球蛋白E", "IgE"],
}

# 14项过敏原检测（按 PDF page 2 + page 3 的实际顺序）
IGE_ALLERGENS = [
    ("IGE_01", "户尘螨/粉尘螨组合"),
    ("IGE_02", "矮豚草/蒿组合"),
    ("IGE_03", "猫/狗毛皮屑组合"),
    ("IGE_04", "蟑螂"),
    ("IGE_05", "霉菌组合"),
    ("IGE_06", "葎草"),
    ("IGE_07", "树组合4（柳/榆/栎/梧桐/三角叶杨）"),
    ("IGE_08", "鸡蛋白"),
    ("IGE_09", "牛奶"),
    ("IGE_10", "鱼/虾/蟹组合"),
    ("IGE_11", "牛/羊肉组合"),
    ("IGE_12", "腰果/花生/黄豆组合"),
    ("IGE_13", "芒果"),
    ("IGE_14", "小麦"),
]

UNITS = {
    "FC": "μg/L",
    "TOTAL_IGE": "kU/L",
}


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text using pdfplumber chars to get proper Unicode characters."""
    parts = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            chars = page.chars
            if not chars:
                parts.append("")
                continue
            sorted_chars = sorted(chars, key=lambda c: (round(c.get("top", 0) / 10), c.get("x0", 0)))
            text_parts = []
            prev_top = None
            prev_x0 = None
            for c in sorted_chars:
                t = c.get("text", "")
                top = round(c.get("top", 0) / 10)
                x0 = c.get("x0", 0)
                if prev_top is not None and (top - prev_top > 5):
                    text_parts.append("\n")
                elif prev_x0 is not None and (x0 - prev_x0 > 20):
                    text_parts.append(" ")
                text_parts.append(t)
                prev_top = top
                prev_x0 = x0 + c.get("width", 0)
            parts.append("".join(text_parts))
    return "\n".join(parts)


def _extract_patient(text: str) -> dict:
    info = {}

    m = re.search(r"姓\s*名\s*[:：]\s*([^\s　]+)", text)
    if m:
        info["name"] = m.group(1)

    m = re.search(r"性\s*别\s*[:：]\s*([男女])", text)
    if not m:
        m = re.search(r"别\s*[:：]\s*([男女])", text)
    if m:
        info["gender"] = m.group(1)

    m = re.search(r"年\s*龄\s*[:：]\s*(\d+)\s*岁", text)
    if m:
        info["age"] = int(m.group(1))

    for line in text.split("\n"):
        m = re.search(
            r"送检单位\s*[:：]\s*(\S+?)(?:\s+(?:检验目的|姓\s*名|样本编号|条码号|检测项目)|$)",
            line,
        )
        if m:
            info["company"] = m.group(1).strip()
            break

    m = re.search(r"条\s*码\s*号\s*[:：]\s*(\d+)", text)
    if m:
        info["sample_id"] = m.group(1)
    else:
        m = re.search(r"条\s*形\s*码\s*[:：]\s*(\d+)", text)
        if m:
            info["sample_id"] = m.group(1)
        else:
            m = re.search(r"样本编号\s*[:：]\s*(\S+)", text)
            if m:
                info["sample_id"] = m.group(1)

    m = re.search(r"采样[日期时间]+\s*[:：]\s*(\d{4}[-/.]\d{1,2}[-/.]\d{1,2})", text)
    if m:
        info["sample_date"] = m.group(1).replace("/", "-").replace(".", "-")
    m = re.search(r"报告[时间日期]+\s*[:：]\s*(\d{4}[-/.]\d{1,2}[-/.]\d{1,2})", text)
    if m:
        info["report_date"] = m.group(1).replace("/", "-").replace(".", "-")

    return info


def _parse_tail(tail: str, key: str):
    """Parse indicator value from text following the indicator name.

    Handles both numeric values (e.g. "16.0") and text results (e.g. "弱阳性", "阳性↑").
    """
    tail = tail.strip()
    tail = re.sub(r"^[：:.\s•·\-–—‒]+", "", tail)

    # Try numeric first
    m = re.match(r"^([\d.]+)\s*(.*)", tail)
    if m:
        try:
            value = float(m.group(1))
        except ValueError:
            # Fall through to text parsing
            pass
        else:
            rest = m.group(2).strip()
            ref = ""
            rm = re.search(
                r"(\d+(?:\.\d+)?\s*(?:--|—|-|~)\s*\d+(?:\.\d+)?|\d+(?:\.\d+)?(?:\s*(?:≤|>=|<|>))?)",
                rest,
            )
            if rm:
                ref = rm.group(0)
            return {"value": value, "arrow": "", "ref": ref, "unit": UNITS.get(key, "")}

    # Non-numeric result — look for result patterns at the START of tail
    # Priority order: 弱阳性 > 阳性 > 阴性
    # This avoids picking up 阳/阴 from interpretation text that follows
    result_text = None
    arrow = ""
    if tail.startswith("弱阳性") or tail.startswith("弱阳性↑"):
        result_text = "弱阳性"
        arrow = "↑" if "↑" in tail[:5] else ""
    elif tail.startswith("阳性") or tail.startswith("阳性↑"):
        result_text = "阳性"
        arrow = "↑" if "↑" in tail[:5] else ""
    elif tail.startswith("阴性"):
        result_text = "阴性"
    elif re.match(r"^[阳阴]", tail):
        # 阳 or 阴 at the very start (could be standalone or part of a word)
        m2 = re.match(r"^([阳阴][阳阴]?)", tail)
        if m2:
            result_text = m2.group(1)
    if result_text is not None:
        return {"value": result_text, "arrow": arrow, "ref": "", "unit": UNITS.get(key, "")}

    # No recognizable pattern
    return None

    # No recognizable pattern
    return None


def _parse_ige_result(text: str) -> str:
    """Parse IgE result: 阳性/阴性 or numeric"""
    t = text.strip()
    if "阴" in t:
        return "阴性"
    if "阳" in t:
        return "阳性"
    m = re.search(r"[\d.]+", t)
    if m:
        return t
    return t if t else "阴性"


def _find_indicator_matches(text: str):
    """Find all indicator name positions in text."""
    matches = []
    for key, aliases in INDICATOR_ALIASES.items():
        for alias in aliases:
            start = 0
            while True:
                idx = text.find(alias, start)
                if idx < 0:
                    break
                matches.append((idx, idx + len(alias), key, alias))
                start = idx + 1

    # Add allergen section detection
    allergen_section_start = text.find("过敏原")
    if allergen_section_start >= 0:
        matches.append((allergen_section_start, allergen_section_start + 4, "IGE_ALL", "过敏原"))

    matches.sort(key=lambda m: (m[0], -(m[1] - m[0])))
    filtered = []
    last_end = -1
    for m in matches:
        if m[0] >= last_end:
            filtered.append(m)
            last_end = m[1]
    return filtered


def _parse_ige_all_section(text: str, start: int, next_start: int) -> dict:
    """Parse the 14-item allergen IgE section.

    Scans the ENTIRE text for allergen matches to handle PDFs where the
    '过敏原' keyword appears in interpretation text rather than table header.
    """
    results = {}
    for key, alias in IGE_ALLERGENS:
        # Search for the allergen name in the full text
        idx = text.find(alias)
        if idx < 0:
            # Try partial match (first meaningful part)
            short = alias.split("/")[0].split("（")[0].strip()
            if short and short != alias:
                idx = text.find(short)
        if idx >= 0:
            chunk = text[idx:]
            m = re.search(r"[阴阳]", chunk[:50])
            if m:
                results[key] = "阳性" if m.group(0) == "阳" else "阴性"
            else:
                results[key] = "阴性"
        else:
            results[key] = "阴性"
    return results


def parse_text(text: str, source_name: str = "") -> dict:
    result = {
        "source_file": source_name,
        "patient": _extract_patient(text),
        "indicators": {},
        "raw_text": text,
    }

    matches = _find_indicator_matches(text)

    for i, (_start, end, key, _alias) in enumerate(matches):
        next_start = matches[i + 1][0] if i + 1 < len(matches) else len(text)

        if key == "IGE_ALL":
            ige_results = _parse_ige_all_section(text, end, next_start)
            result["indicators"]["IGE_ALL"] = {"items": ige_results}
            continue

        data = _parse_tail(text[end:next_start], key)
        if data is not None:
            result["indicators"].setdefault(key, data)

    # Also try to scan for each allergen individually if IGE_ALL wasn't found
    if "IGE_ALL" not in result["indicators"]:
        ige_results = {}
        for key, alias in IGE_ALLERGENS:
            idx = text.find(alias)
            if idx >= 0:
                chunk = text[idx:idx + 50]
                ige_results[key] = _parse_ige_result(chunk)
            else:
                ige_results[key] = "阴性"
        if ige_results:
            result["indicators"]["IGE_ALL"] = {"items": ige_results}

    return result


def parse_pdf(pdf_path: str) -> dict:
    text = extract_text_from_pdf(pdf_path)
    return parse_text(text, source_name=Path(pdf_path).name)