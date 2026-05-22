"""P99 深度肠道菌群健康管理评估 - 体检报告解析"""
import re
from pathlib import Path

import fitz  # PyMuPDF for better Unicode text extraction


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text using PyMuPDF to handle Unicode correctly."""
    parts = []
    with fitz.open(pdf_path) as pdf:
        for page in pdf:
            text = page.get_text()
            if text:
                parts.append(text)
            else:
                parts.append("")
    return "\n".join(parts)


def _extract_patient(text: str) -> dict:
    info = {}

    # Name: supports both '姓名:' and '姓名 ' (space-separated OCR text)
    m = re.search(r"姓名\s*[:：]?\s*([^\s　]+)", text)
    if m:
        info["name"] = m.group(1)

    # Gender: supports both '性别:' and '性别 '
    m = re.search(r"性别\s*[:：]?\s*([男女])", text)
    if not m:
        m = re.search(r"别\s*[:：]?\s*([男女])", text)
    if m:
        info["gender"] = m.group(1)

    # Age: supports '年龄: 37 岁' and '年龄 37 岁'
    m = re.search(r"年龄\s*[:：]?\s*(\d+)\s*岁", text)
    if m:
        info["age"] = int(m.group(1))

    for line in text.split("\n"):
        m = re.search(
            r"送检单位\s*[:：]?\s*(\S+?)(?:\s+(?:检验目的|姓\s*名|样本编号|条码号|检测项目)|$)",
            line,
        )
        if m:
            info["company"] = m.group(1).strip()
            break

    m = re.search(r"条\s*码\s*号\s*[:：]?\s*(\d+)", text)
    if m:
        info["sample_id"] = m.group(1)
    else:
        m = re.search(r"条\s*形\s*码\s*[:：]?\s*(\d+)", text)
        if m:
            info["sample_id"] = m.group(1)
        else:
            m = re.search(r"样本编号\s*[:：]?\s*(\S+)", text)
            if m:
                info["sample_id"] = m.group(1)

    m = re.search(r"采样[日期时间]+\s*[:：]?\s*(\d{4}[-/.]\d{1,2}[-/.]\d{1,2})", text)
    if m:
        info["sample_date"] = m.group(1).replace("/", "-").replace(".", "-")
    m = re.search(r"报告[时间日期]+\s*[:：]?\s*(\d{4}[-/.]\d{1,2}[-/.]\d{1,2})", text)
    if m:
        info["report_date"] = m.group(1).replace("/", "-").replace(".", "-")

    m = re.search(r"联系电话\s*[:：]?\s*(\S+)", text)
    if m:
        info["phone"] = m.group(1)

    return info


def _find_all(substring: str, text: str) -> list[int]:
    """Find all occurrences of substring in text."""
    positions = []
    start = 0
    while True:
        idx = text.find(substring, start)
        if idx < 0:
            break
        positions.append(idx)
        start = idx + 1
    return positions


def _parse_num(text: str) -> float | None:
    """Parse first numeric value from text."""
    m = re.search(r"[-+]?\d+\.?\d*", text.strip())
    if m:
        try:
            return float(m.group())
        except ValueError:
            return None
    return None


def _extract_cjk_name(prev: str, suffix: str) -> str:
    """Extract Chinese name from text before '('.

    suffix is '门' for phyla or '属' for genera.
    The Chinese name ends at the last occurrence of suffix in prev,
    and spans all consecutive CJK characters immediately before it.
    Skips non-CJK (spaces, newlines, digits, etc.) when collecting.
    E.g., prev='...放线菌\n门（' -> '放线菌门'
         prev='...普雷沃菌属 9 型（' -> '普雷沃菌属'
    """
    idx = prev.rfind(suffix)
    if idx < 0:
        return prev.strip().split()[-1] if prev.strip() else ""
    # Collect all CJK characters going backward (skipping spaces/newlines)
    start = idx
    while start > 0:
        c = prev[start - 1]
        if '一' <= c <= '鿿' or c in ' \t\n\r　':
            start -= 1
        else:
            break
    return prev[start:idx + 1].replace('\n', '').replace('\r', '').strip()


def _extract_section(text: str, start_marker: str, end_marker: str = None) -> str:
    """Extract text between start_marker and end_marker (or end of text)."""
    start_idx = text.find(start_marker)
    if start_idx < 0:
        return ""
    start_idx += len(start_marker)
    if end_marker:
        end_idx = text.find(end_marker, start_idx)
        if end_idx < 0:
            return ""
        return text[start_idx:end_idx]
    return text[start_idx:]


def _parse_phylum_table(text: str) -> list[dict]:
    """Parse phylum-level data from page 11 text.
    Format: 拟杆菌门（Bacteroidota, 36.77%）等
    Only parses the section between '10.1' and the address line.
    """
    section = _extract_section(text, "10.1 肠道菌群门级水平分布", "地址：")
    if not section:
        return []
    return _parse_phylum_section(section)


def _parse_genus_table(text: str) -> list[dict]:
    """Parse genus-level data from page 12 text.
    Format: 普雷沃菌属 9 型（Prevotella_9, 21.42%）
    Only parses the section between '10.2' and the address line.
    """
    section = _extract_section(text, "10.2 肠道菌群属级水平分布", "地址：")
    if not section:
        return []
    return _parse_genus_section(section)


def _parse_phylum_section(section: str) -> list[dict]:
    """Parse phylum data from a section of text."""
    phyla = []
    open_paren = "（"
    close_paren = "）"

    parts = section.split(open_paren)
    for i in range(1, len(parts)):
        segment = parts[i]
        close_idx = segment.find(close_paren)
        if close_idx < 0:
            continue
        inner = segment[:close_idx]
        pct_idx = inner.rfind("%")
        if pct_idx < 0:
            continue
        last_comma = inner.rfind(",", 0, pct_idx)
        if last_comma < 0:
            last_comma = inner.rfind("，", 0, pct_idx)
        if last_comma < 0:
            continue
        latin = inner[:last_comma].strip()
        abundance_str = inner[last_comma + 1:pct_idx].strip().replace("%", "")
        try:
            abundance = float(abundance_str)
        except ValueError:
            continue
        prev = parts[i - 1]
        chinese = _extract_cjk_name(prev, "门")
        phyla.append({"name": chinese, "latin": latin, "abundance": abundance})
    return phyla


def _parse_genus_section(section: str) -> list[dict]:
    """Parse genus data from a section of text."""
    genera = []
    open_paren = "（"
    close_paren = "）"

    parts = section.split(open_paren)
    for i in range(1, len(parts)):
        segment = parts[i]
        close_idx = segment.rfind(close_paren)
        if close_idx < 0:
            continue
        inner = segment[:close_idx]
        pct_idx = inner.rfind("%")
        if pct_idx < 0:
            continue
        last_comma = inner.rfind(",", 0, pct_idx)
        if last_comma < 0:
            last_comma = inner.rfind("，", 0, pct_idx)
        if last_comma < 0:
            continue
        latin = inner[:last_comma].strip()
        abundance_str = inner[last_comma + 1:pct_idx].strip().replace("%", "")
        try:
            abundance = float(abundance_str)
        except ValueError:
            continue
        if i == 1:
            prev = parts[i - 1]
            chinese = _extract_cjk_name(prev, "属")
        else:
            prev_seg = parts[i - 1]
            prev_close = prev_seg.rfind(close_paren)
            if prev_close >= 0:
                after_close = prev_seg[prev_close + 1:]
                chinese = after_close.lstrip("，").split("（")[0].strip()
                if not chinese.endswith("属"):
                    chinese = _extract_cjk_name(parts[0], "属")
            else:
                chinese = ""
        genera.append({"name": chinese, "latin": latin, "abundance": abundance})
    return genera


def _parse_be_index(text: str) -> float | None:
    """Parse B/E index from text."""
    m = re.search(r"B/E指?\s*数?\s*[:：]?\s*([\d.]+)", text)
    if m:
        try:
            return float(m.group(1))
        except ValueError:
            return None
    return None


def _parse_gmhi(text: str) -> float | None:
    """Parse GMHI score. Finds the numeric value on its own line near GMHI keyword."""
    # Find the GMHI section
    m = re.search(r"GMHI", text)
    if not m:
        return None
    pos = m.start()
    section = text[pos:pos + 500]
    # Find all numeric values in this section
    values = re.findall(r'\b([\d.]+)\b', section)
    for val_str in values:
        try:
            val = float(val_str)
            # A standalone value (not after < or ≤) is likely the real score
            # Also prefer values between 0-100
            if 0 < val < 100:
                return val
        except ValueError:
            continue
    return None


def _parse_disease_risks(text: str) -> list[dict]:
    """Parse disease risk assessments from summary pages."""
    risks = []
    # Simple: look for patterns like (((number))) followed by disease name
    blocks = re.split(r"\({3,}", text)
    for block in blocks:
        if not block.strip():
            continue
        # Find disease name (first Chinese text)
        name_m = re.search(r"([一-鿿·]+)", block)
        if not name_m:
            continue
        disease = name_m.group(1).strip()
        # Find risk level keywords
        level = "一般"
        if re.search(r"注+意+|注意", block):
            level = "注意"
        elif re.search(r"中+风+险+|中风险", block):
            level = "中风险"
        elif re.search(r"高+风+险+|高风险", block):
            level = "高风险"
        risks.append({"disease": disease, "level": level, "raw": block[:100]})
    return risks


def parse_text(text: str, source_name: str = "") -> dict:
    result = {
        "source_file": source_name,
        "patient": _extract_patient(text),
        "indicators": {},
        "raw_text": text,
    }

    # GMHI
    gmhi = _parse_gmhi(text)
    if gmhi:
        result["indicators"]["GMHI"] = {"value": gmhi}

    # B/E index
    be_idx = _parse_be_index(text)
    if be_idx:
        result["indicators"]["BE_INDEX"] = {"value": be_idx}

    # Phylum data (page 11 of source PDF)
    phyla = _parse_phylum_table(text)
    if phyla:
        result["indicators"]["PHYLUM"] = {"items": phyla}

    # Genus data (page 12 of source PDF)
    genera = _parse_genus_table(text)
    if genera:
        result["indicators"]["GENUS"] = {"items": genera}

    # Disease risks
    risks = _parse_disease_risks(text)
    if risks:
        result["indicators"]["DISEASE_RISKS"] = {"items": risks}

    return result


def parse_pdf(pdf_path: str) -> dict:
    text = extract_text_from_pdf(pdf_path)
    return parse_text(text, source_name=Path(pdf_path).name)