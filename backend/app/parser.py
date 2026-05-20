"""体检化验单解析: 输入纯文本 (OCR 或 pdfplumber) -> 患者信息 + 指标"""
import re
from pathlib import Path

import pdfplumber

INDICATOR_ALIASES = {
    "ALB":     ["白蛋白(ALB)", "白蛋白", "ALB"],
    "GLU":     ["葡萄糖(GLU)", "葡萄糖", "空腹血糖", "GLU"],
    "GSP":     ["糖化血浆蛋白(GSP)", "糖化血清蛋白(GSP)", "糖化血浆蛋白", "糖化血清蛋白", "GSP"],
    "TCH":     ["总胆固醇(TCH)", "总胆固醇", "TCH", "CHOL"],
    "TG":      ["甘油三酯(TG)", "甘油三酯", "TG", "TRIG"],
    "HDL_C":   ["高密度脂蛋白胆固醇(HDL-C)", "高密度脂蛋白胆固醇", "高密度脂蛋白", "HDL-C", "HDL", "HDL_C"],
    "LDL_C":   ["低密度脂蛋白胆固醇(LDL-C)", "低密度脂蛋白胆固醇", "低密度脂蛋白", "LDL-C", "LDL", "LDL_C"],
    "APO_A1":  ["载脂蛋白A1(APO-A1)", "载脂蛋白A1", "APO-A1", "APOA1", "APO_A1"],
    "APO_B":   ["载脂蛋白B(APO-B)", "载脂蛋白B", "APO-B", "APOB", "APO_B"],
    "C_P":     ["C肽(C-P)", "C肽", "C-P", "C_P"],
    "INS":     ["胰岛素(Ins)", "胰岛素", "Ins", "INS"],
    "HBA1C":   ["糖化血红蛋白A1C", "HbA1c", "HBA1C", "A1C"],
    "AVG_GLU": ["平均血糖", "AVG_GLU"],
    "HBA1":    ["糖化血红蛋白A1", "HbA1"],
    "HBA1AB":  ["糖化血红蛋白A1ab", "HbA1ab"],
}

UNITS = {
    "ALB": "g/L", "GLU": "mmol/L", "GSP": "mmol/L", "TCH": "mmol/L",
    "TG": "mmol/L", "HDL_C": "mmol/L", "LDL_C": "mmol/L",
    "APO_A1": "g/L", "APO_B": "g/L",
    "C_P": "ng/mL", "INS": "uU/mL",
    "HBA1C": "%", "AVG_GLU": "mmol/L", "HBA1": "%", "HBA1AB": "%",
}


def extract_text_from_pdf(pdf_path: str) -> str:
    parts = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            parts.append(page.extract_text() or "")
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
    tail = tail.strip()
    # Strip leading punctuation (colon, bullet, etc.) before the number
    tail = re.sub(r"^[：:.\s•·\-–—‒]+", "", tail)
    m = re.match(r"^([\d.]+)\s*([↑↓]?)\s*(.*)", tail)
    if not m:
        # Fallback: find first number anywhere in the tail
        num_match = re.search(r"[\d.]+", tail)
        if num_match:
            return {
                "value": float(num_match.group()),
                "arrow": "",
                "ref": "",
                "unit": UNITS.get(key, ""),
            }
        return None
    try:
        value = float(m.group(1))
    except ValueError:
        return None
    arrow = m.group(2)
    rest = m.group(3).strip()
    ref = ""
    rm = re.search(
        r"(\d+(?:\.\d+)?\s*(?:--|—|-|~)\s*\d+(?:\.\d+)?|\d+(?:\.\d+)?)",
        rest,
    )
    if rm:
        ref = rm.group(0).replace(" ", "").replace("--", "-").replace("—", "-")
    return {
        "value": value,
        "arrow": arrow,
        "ref": ref,
        "unit": UNITS.get(key, ""),
    }


def _find_indicator_matches(text: str):
    """Scan full text, return non-overlapping [(start, end, key, alias), ...] sorted by start.

    OCR returns each table page as a single space-separated line, so per-line parsing
    misses everything but the longest alias on that line. Walking the whole text and
    cutting at alias boundaries instead lets us recover every indicator.
    """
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
        data = _parse_tail(text[end:next_start], key)
        if data is not None:
            result["indicators"].setdefault(key, data)
    return result


def parse_pdf(pdf_path: str) -> dict:
    text = extract_text_from_pdf(pdf_path)
    return parse_text(text, source_name=Path(pdf_path).name)
