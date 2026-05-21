"""P05 压力激素与睡眠状态评估 - 体检报告解析: ACTH、皮质醇、儿茶酚胺谱、甲功7项"""
import re
from pathlib import Path

import pdfplumber


# ACTH / 皮质醇
INDICATOR_ALIASES = {
    "ACTH":     ["促肾上腺皮质激素（ACTH）", "促肾上腺皮质激素(ACTH)", "促肾上腺皮质激素", "ACTH"],
    "CORT":     ["皮质醇（CORT）", "皮质醇(CORT)", "皮质醇", "CORT"],
    "NE":       ["去甲肾上腺素(NE)", "去甲肾上腺素", "NE"],
    "E":        ["肾上腺素"],
    "DA":       ["多巴胺"],
    "HVA":      ["高香草酸(HVA)", "高香草酸", "HVA"],
    "VMA":      ["香草扁桃酸(VMA)", "香草扁桃酸", "VMA"],
    "MN":       ["3-甲氧基肾上腺素(MN)", "3-甲氧基肾上腺素", "MN"],
    "NMN":      ["3-甲氧基去甲肾上腺素(NMN)", "3-甲氧基去甲肾上腺素", "NMN"],
    "MT_3":     ["3-甲氧基酪胺(MT_3)", "3-甲氧基酪胺", "MT_3"],
    "FT3":      ["游离T3(FT3)", "游离T3（FT3）", "游离三碘甲状腺原氨酸(FT3)", "游离三碘甲状腺原氨酸（FT3）", "游离三碘甲腺原氨酸", "FT3"],
    "FT4":      ["游离T4(FT4)", "游离T4（FT4）", "游离四碘甲腺原氨酸(FT4)", "游离四碘甲腺原氨酸（FT4）", "游离四碘甲腺原氨酸", "FT4"],
    "T3":       ["三碘甲状腺原氨酸(T3)", "三碘甲状腺原氨酸（T3）", "总T3(T3)", "总T3（T3）", "三碘甲腺原氨酸", "T3"],
    "T4":       ["甲状腺素(T4)", "甲状腺素（T4）", "总T4(T4)", "总T4（T4）", "四碘甲腺原氨酸", "T4"],
    "TSH":      ["促甲状腺激素(TSH)", "促甲状腺激素（TSH）", "促甲状腺激素", "TSH"],
    "TGAb":     ["抗甲状腺球蛋白抗体(TGAb)", "抗甲状腺球蛋白抗体（TGAb）", "甲状腺球蛋白抗体", "TGAb"],
    "TPOAb":    ["抗甲状腺过氧化物酶抗体(TPOAb)", "抗甲状腺过氧化物酶抗体（TPOAb）", "甲状腺过氧化物酶抗体", "TPOAb"],
}

UNITS = {
    "ACTH":  "pmol/L",
    "CORT":  "nmol/L",
    "NE":    "nmol/L",
    "E":     "nmol/L",
    "DA":    "nmol/L",
    "HVA":   "nmol/L",
    "VMA":   "nmol/L",
    "MN":    "nmol/L",
    "NMN":   "nmol/L",
    "MT_3":  "nmol/L",
    "FT3":   "pmol/L",
    "FT4":   "pmol/L",
    "T3":    "nmol/L",
    "T4":    "nmol/L",
    "TSH":   "mIU/L",
    "TGAb":  "IU/mL",
    "TPOAb": "IU/mL",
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


def _parse_value(text: str) -> tuple:
    """Parse a numeric value that may be prefixed with < > or =.

    Returns (numeric_string, raw_text).
    """
    text = text.strip()
    # Handle < or > or =
    m = re.match(r"^([<>=]+)?(.+)", text)
    prefix = m.group(1) or ""
    rest = m.group(2).strip()
    # Extract numeric
    num_m = re.search(r"[\d.]+", rest)
    if num_m:
        return rest, f"{prefix}{num_m.group()}"
    return rest, rest


def _parse_tail(tail: str, key: str):
    """Parse indicator value from text following the indicator name.

    Handles numeric values with optional < > prefix, and non-numeric values.
    """
    tail = tail.strip()
    tail = re.sub(r"^[：:.\s•·\-–—‒]+", "", tail)
    if not tail:
        return None

    # Skip non-numeric prefix (e.g. "LC-MS/MS法") to find the first value
    numeric_match = re.search(r"^[^0-9<>≤≥]*?([<>=]?\s*[0-9][\d.]*)", tail)
    if numeric_match:
        raw_val = numeric_match.group(1).strip()
        rest = tail[numeric_match.end():].strip()
        # Extract reference range: first try "125.5-574.4" range pattern
        # (dots in numbers avoid matching times like "06:00-10:00")
        ref = ""
        range_m = re.search(r"(\d+\.\d+\s*(?:--|—|-)\s*\d+\.\d+)", rest)
        if range_m:
            ref = range_m.group(1)
        else:
            # Single-sided bound: "<0.50" or "≤0.61"
            bound_m = re.search(r"[≤<>]\s*(\d+\.\d+)", rest)
            if bound_m:
                ref = bound_m.group(1)
        return {"value": raw_val, "arrow": "", "ref": ref, "unit": UNITS.get(key, "")}

    # Non-numeric result (e.g. "阴性", "阳性")
    if "阴" in tail:
        return {"value": "阴性", "arrow": "", "ref": "", "unit": UNITS.get(key, "")}
    if "阳" in tail:
        return {"value": "阳性", "arrow": "", "ref": "", "unit": UNITS.get(key, "")}

    return None


def _find_indicator_matches(text: str):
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
    matches.sort(key=lambda m: (m[0], -(m[1] - m[0])))
    filtered = []
    last_end = -1
    for m in matches:
        if m[0] >= last_end:
            filtered.append(m)
            last_end = m[1]
    return filtered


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
        tail = text[end:next_start]
        data = _parse_tail(tail, key)
        if data is not None:
            result["indicators"].setdefault(key, data)

    return result


def parse_pdf(pdf_path: str) -> dict:
    text = extract_text_from_pdf(pdf_path)
    return parse_text(text, source_name=Path(pdf_path).name)