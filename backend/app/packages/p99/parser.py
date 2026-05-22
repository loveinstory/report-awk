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
    """Parse phylum-level data from page 11 text."""
    section = _extract_section(text, "10.1 肠道菌群门级水平分布", "地址：")
    if not section:
        return []
    return _parse_phylum_section(section)


def _parse_genus_table(text: str) -> list[dict]:
    """Parse genus-level data from page 12 text."""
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


def _parse_gmhi(text: str) -> float | None:
    """Parse GMHI score. Finds the numeric value on its own line near GMHI keyword."""
    m = re.search(r"GMHI", text)
    if not m:
        return None
    pos = m.start()
    section = text[pos:pos + 500]
    values = re.findall(r'\b([\d.]+)\b', section)
    for val_str in values:
        try:
            val = float(val_str)
            if 0 < val < 100:
                return val
        except ValueError:
            continue
    return None


def _parse_be_index(text: str) -> float | None:
    """Parse B/E index from text."""
    m = re.search(r"B/E指?\s*数?\s*[:：]?\s*([\d.]+)", text)
    if m:
        try:
            return float(m.group(1))
        except ValueError:
            return None
    return None


def _parse_shannon_index(text: str) -> float | None:
    """Parse Shannon diversity index from text."""
    # Pattern: "菌群多样性指数2.8409" or similar
    m = re.search(r"菌群多样性指数?\s*[:：]?\s*([\d.]+)", text)
    if m:
        try:
            return float(m.group(1))
        except ValueError:
            pass
    # Alternative: "多样性指数" followed by number
    m = re.search(r"多样性指数?\s*[:：]?\s*([\d.]+)", text)
    if m:
        try:
            val = float(m.group(1))
            if 0 < val < 10:  # Shannon index typically 0-8
                return val
        except ValueError:
            pass
    return None


def _parse_intestinal_age(text: str) -> dict | None:
    """Parse intestinal age from text. Returns {age, chronological_age, deviation} or None."""
    # "肠道年龄 43" or "肠道年龄: 43"
    m = re.search(r"肠道年龄\s*[:：]?\s*(\d+)", text)
    if not m:
        return None
    age = int(m.group(1))

    # Try to find chronological age
    chrono_m = re.search(r"时序年龄\s*[:：]?\s*(\d+)", text)
    chrono_age = int(chrono_m.group(1)) if chrono_m else None

    deviation = None
    if chrono_age is not None:
        deviation = age - chrono_age

    return {
        "age": age,
        "chronological_age": chrono_age,
        "deviation": deviation,
    }


def _parse_fb_ratio(text: str, phyla: list[dict]) -> float | None:
    """Calculate F/B ratio from phylum data."""
    firmicutes = None
    bacteroidota = None
    for p in phyla:
        if p.get("latin") == "Firmicutes":
            firmicutes = p.get("abundance")
        elif p.get("latin") == "Bacteroidota":
            bacteroidota = p.get("abundance")
    if firmicutes is not None and bacteroidota is not None and bacteroidota != 0:
        return round(firmicutes / bacteroidota, 4)
    return None


def _parse_enterotype(text: str) -> str | None:
    """Parse enterotype from text.

    The enterotype value appears after "肠型" marker, possibly on next line.
    Format: "肠型 普雷沃菌属型" or "肠型\n普雷沃菌属型"
    """
    # Look for "肠型" followed by Chinese text on same or next line
    idx = text.find("肠型")
    if idx < 0:
        return None
    # Get text after "肠型"
    after = text[idx + 2:]  # after "肠型"
    # Remove any colon/space separators
    after = re.sub(r"^[\s:：]+", "", after)
    # Get the enterotype name (first contiguous CJK sequence)
    m = re.match(r"^([一-鿿·]+)", after)
    if m:
        return m.group(1)
    return None


def _parse_bacteria_section(text: str, start_marker: str, end_marker: str = None) -> list[dict]:
    """Parse a beneficial/harmful/neutral bacteria section.

    Format:
    微生物名 拉丁名 检测结果（%） 参考范围(%) 结果评价
    双歧杆菌属 Bifidobacterium 0.1872 0.0282-15.4602
    长双歧杆菌 0.0210 0.0013-11.7723
    ...
    """
    section = _extract_section(text, start_marker, end_marker)
    if not section:
        return []

    lines = section.split("\n")
    bacteria = []
    i = 0
    # Skip header line if present
    if i < len(lines) and ("微生物名" in lines[i] or "拉丁名" in lines[i]):
        i += 1

    # Pattern: latin_name followed by abundance value and ref range
    # Lines can be: "微生物名 拉丁名 检测结果（%） 参考范围(%) 结果评价"
    # Or multi-line where latin name is on one line and result on next
    current_latin = None
    current_name = None

    for line in lines[i:]:
        line = line.strip()
        if not line or line.startswith("地址：") or line.startswith("报告编号"):
            break
        if "微生物名" in line or "拉丁名" in line or "检测结果" in line:
            continue

        # Try to parse: 中文名 拉丁名 value ref_range
        # Pattern: non-latin text followed by latin text in English letters
        # First try to find abundance value
        val_match = re.search(r"ND|([\d.]+)", line)
        if not val_match:
            continue

        value_str = val_match.group(0)
        value = None if value_str == "ND" else float(value_str)

        # Try to extract ref range
        ref_match = re.search(r"([\d.]+)\s*[-–]\s*([\d.]+)", line)
        ref_low = None
        ref_high = None
        if ref_match:
            ref_low = float(ref_match.group(1))
            ref_high = float(ref_match.group(2))

        # Try to extract latin name - look for English words in the line
        latin_match = re.search(r"([A-Z][a-z]+(?:[_]?[A-Za-z]+)*)", line)
        latin = latin_match.group(1) if latin_match else None

        # Try to extract Chinese name - CJK characters before latin
        cjk_match = re.search(r"^([一-鿿]+)", line)
        name = cjk_match.group(1) if cjk_match else None

        # If no Chinese name found but we have content, try to use first CJK sequence
        if not name:
            cjk_all = re.search(r"^[一-鿿]+", line)
            name = cjk_all.group(0) if cjk_all else None

        bacteria.append({
            "name": name or "",
            "latin": latin or "",
            "value": value,
            "ref_low": ref_low,
            "ref_high": ref_high,
        })

    return bacteria


def _parse_bacteria_table_pages(text: str) -> tuple[list[dict], list[dict], list[dict]]:
    """Parse beneficial, harmful, and neutral bacteria from full text.

    Returns (beneficial, harmful, neutral).
    """
    beneficial = []
    harmful = []
    neutral = []

    # Find beneficial section (10.3)
    beneficial_section = _extract_section(text, "10.3 有益菌检测", "10.4 有害菌检测")
    if beneficial_section:
        beneficial = _parse_bacteria_from_section(beneficial_section)

    # Find harmful section (10.4)
    harmful_section = _extract_section(text, "10.4 有害菌检测", "10.5 中性菌检测")
    if harmful_section:
        harmful = _parse_bacteria_from_section(harmful_section)

    # Find neutral section (10.5)
    neutral_section = _extract_section(text, "10.5 中性菌检测", "地址：")
    if neutral_section:
        neutral = _parse_bacteria_from_section(neutral_section)

    return beneficial, harmful, neutral


def _parse_bacteria_from_section(section: str) -> list[dict]:
    """Parse bacteria entries from a section of text.

    Format:
    微生物名 拉丁名 检测结果（%） 参考范围(%) 结果评价
    双歧杆菌属 Bifidobacterium 0.1872 0.0282-15.4602
    长双歧杆菌 0.0210 0.0013-11.7723
    longum
    ...
    """
    bacteria = []
    lines = section.split("\n")

    current_name = None
    pending_latin = ""  # Accumulated latin from continuation lines

    # Skip header line
    skip_header = False
    for line in lines[:5]:
        if "微生物名" in line or "拉丁名" in line:
            skip_header = True
            break

    start_i = 0
    if skip_header:
        for i, line in enumerate(lines):
            if "微生物名" in line or "拉丁名" in line:
                start_i = i + 1
                break

    i = start_i
    while i < len(lines):
        line = lines[i].strip()
        i += 1

        if not line or "地址：" in line or "报告编号" in line or "报告编号" in line:
            break

        # Skip standalone header words
        if line in ["微生物名", "拉丁名", "检测结果", "参考范围", "结果评价"]:
            continue

        # Check if this is a continuation line (only Latin text)
        if re.match(r"^[A-Z][a-z]+", line) and not re.search(r"[\d.]+", line):
            # This is a Latin continuation line - accumulate it
            pending_latin += line
            continue

        # This line starts a new entry - reset pending latin
        pending_latin = ""

        # Try to extract Chinese name at start of line
        cjk_match = re.match(r"^([一-鿿·]+)\s+", line)
        if cjk_match:
            current_name = cjk_match.group(1)
        elif not current_name:
            current_name = ""

        # Try to extract value (ND or number)
        val_match = re.search(r"\b(ND|[\d.]+)\b", line)
        if not val_match:
            continue
        value_str = val_match.group(1)
        value = None if value_str == "ND" else float(value_str)

        # Try to extract ref range (two numbers with dash/ndash)
        ref_match = re.search(r"([\d.]+)\s*[-–]\s*([\d.]+)", line)
        if not ref_match:
            continue
        ref_low = float(ref_match.group(1))
        ref_high = float(ref_match.group(2))

        # Try to extract Latin name from remaining text after Chinese name
        latin = ""
        if cjk_match:
            after_name = line[len(cjk_match.group(0)):]
            latin_match = re.search(r"([A-Z][a-z]+(?:[_]?[A-Za-z]+)*)", after_name)
            if latin_match:
                latin = latin_match.group(1) + pending_latin
            else:
                latin = pending_latin
        else:
            latin = pending_latin

        bacteria.append({
            "name": current_name or "",
            "latin": latin,
            "value": value,
            "ref_low": ref_low,
            "ref_high": ref_high,
        })
        current_name = ""
        pending_latin = ""

    return bacteria


def _parse_disease_risks(text: str) -> list[dict]:
    """Parse disease risk assessments from disease risk section.

    Format from source_p22.txt (structured table):
    编号 疾病类型 疾病名 风险评估值 结果评价
    1 消化系统 溃疡性结肠炎
    ...

    Format from source_p43-p45 (summary with values):
    (((111))) 失眠 (((0444 注注意意)))
    """
    risks = []

    # Find the structured table section (pages 21-23)
    section = _extract_section(text, "十一、疾病风险评估", "十二、物质代谢")
    if not section:
        section = _extract_section(text, "十一、疾病风险评估", "十二、")

    # Parse structured table: "number disease_type disease_name"
    # Each non-empty line that starts with a digit is a disease entry
    disease_type_map = {
        "消化系统": ["溃疡性结肠炎", "腹泻", "便秘", "肠易激综合征", "克罗恩病"],
        "心血管疾病": ["心血管病", "高血压", "冠心病"],
        "代谢性疾病": ["非酒精性脂肪性肝病", "代谢综合征", "2型糖尿病", "高脂血症"],
        "神经精神疾病": ["快速眼动睡眠行为障碍", "失眠", "抑郁症"],
        "免疫相关疾病": ["类风湿关节炎", "食物过敏", "IgA肾病", "过敏性鼻炎", "自身免疫性肝炎"],
        "肿瘤": ["结直肠肿瘤", "胃癌"],
    }

    # Build initial risk list from structured table
    # Lines are like: "1 消化系统 溃疡性结肠炎"
    current_type = None
    for line in section.split("\n"):
        line = line.strip()
        if not line:
            continue
        if "编号" in line or "疾病类型" in line or "疾病名" in line or "风险评估值" in line or "结果评价" in line:
            continue
        # Check if line starts with digit
        m = re.match(r"^(\d+)\s+([^\s]+)\s+(.+)$", line)
        if m:
            num = int(m.group(1))
            potential_type = m.group(2)
            disease_name = m.group(3).strip()
            # Check if potential_type is a known disease type
            if potential_type in disease_type_map:
                current_type = potential_type
            else:
                # The type might be part of disease name or missing - don't update current_type
                pass
            risks.append({
                "id": num,
                "type": current_type or "未知",
                "name": disease_name,
                "value": None,
                "level": None,
            })

    # Parse risk values from summary section (pages 43-45)
    # Format: (((number))) disease_name (((value level_description)))
    summary_section = _extract_section(text, "二二二、、、疾疾疾病病病分分分析析析", "地址：")
    if not summary_section:
        summary_section = _extract_section(text, "二、疾病分析", "地址：")

    # Parse entries like (((111))) 失眠 (((0444 注注意意)))
    # The OCR produces garbage like "000444444" instead of "0.44"
    # We extract the value by finding the first plausible decimal in the value region
    entry_pattern = re.findall(
        r"\({3,}\s*(\d+)\s*\){3,}\s*([^\(]{2,20}?)\s*\({3,}\s*([\d.]+)\s*([^\)]+?)\s*\){3,}",
        summary_section
    )

    # Create a mapping by disease name for values
    value_by_name = {}
    for num_str, disease_name, value_str, level_desc in entry_pattern:
        # Try to convert value - if it's garbage like "000444444", extract first decimal
        try:
            value = float(value_str)
        except ValueError:
            # Try to find first decimal number in the string
            m = re.search(r"([\d.]+)", value_str)
            if m:
                try:
                    value = float(m.group(1))
                except ValueError:
                    continue
            else:
                continue

        # Determine level from level_desc
        level = "一般"
        if "中风险" in level_desc or "中风" in level_desc:
            level = "中风险"
        elif "高风险" in level_desc or "高风" in level_desc:
            level = "高风险"
        elif "注意" in level_desc or "注" in level_desc:
            level = "注意"

        value_by_name[disease_name.strip()] = {"value": value, "level": level}

    # Merge values into risks by matching disease name
    for risk in risks:
        if risk["name"] in value_by_name:
            risk["value"] = value_by_name[risk["name"]]["value"]
            risk["level"] = value_by_name[risk["name"]]["level"]

    return risks


def _parse_metabolism(text: str) -> dict:
    """Parse metabolism and nutrients section."""
    result = {}

    section = _extract_section(text, "十二、物质代谢与营养素评估", "十三、")
    if not section:
        section = _extract_section(text, "物质代谢与营养素评估", "免疫力")

    # Look for metabolic indicators
    # 宏量营养素, 短链脂肪酸, 维生素, etc.
    if "宏量营养素" in text or "短链脂肪酸" in text or "维生素" in text:
        result["has_metabolism_data"] = True

        # Try to find vitamin data
        vit_pattern = re.findall(r"维生素([A-Z0-9]+|[^\s]+)\s*[:：]?\s*([\d.]+|正常|偏低|偏高)", text)
        if vit_pattern:
            result["vitamins"] = {}
            for name, status in vit_pattern:
                result["vitamins"][f"维生素{name}"] = status

    return result


def _parse_immunity(text: str) -> dict | None:
    """Parse immunity indicators from text.

    The immunity values appear in the summary section (pages 43-45):
    "肠道免疫力（16.08）与抗炎能力（1.58）均在正常参考范围内"
    """
    result = {}

    # Pattern: "肠道免疫力（16.08）与抗炎能力（1.58）"
    m = re.search(r"肠道免疫力\s*[（(]\s*([\d.]+)\s*[）)]\s*与\s*抗炎能力\s*[（(]\s*([\d.]+)\s*[）)]", text)
    if m:
        result["intestinal_immunity"] = float(m.group(1))
        result["intestinal_anti_inflammatory"] = float(m.group(2))

    return result if result else None


def parse_text(text: str, source_name: str = "") -> dict:
    print(f"[P99 parse_text] source={source_name}, text_len={len(text)}")
    result = {
        "source_file": source_name,
        "patient": _extract_patient(text),
        "indicators": {},
        "raw_text": text,
    }

    # GMHI
    gmhi = _parse_gmhi(text)
    if gmhi is not None:
        result["indicators"]["GMHI"] = {"value": gmhi}
        print(f"[P99 parse_text] GMHI = {gmhi}")

    # Shannon diversity index
    shannon = _parse_shannon_index(text)
    if shannon is not None:
        result["indicators"]["SHANNON_INDEX"] = {"value": shannon}
        print(f"[P99 parse_text] SHANNON_INDEX = {shannon}")

    # Intestinal age
    intestinal_age = _parse_intestinal_age(text)
    if intestinal_age is not None:
        result["indicators"]["INTESTINAL_AGE"] = intestinal_age
        print(f"[P99 parse_text] INTESTINAL_AGE = {intestinal_age}")

    # B/E index
    be_idx = _parse_be_index(text)
    if be_idx is not None:
        result["indicators"]["BE_INDEX"] = {"value": be_idx}
        print(f"[P99 parse_text] BE_INDEX = {be_idx}")

    # Enterotype
    enterotype = _parse_enterotype(text)
    if enterotype is not None:
        result["indicators"]["ENTEROTYPE"] = {"value": enterotype}
        print(f"[P99 parse_text] ENTEROTYPE = {enterotype}")

    # Phylum data (page 11 of source PDF)
    phyla = _parse_phylum_table(text)
    if phyla:
        result["indicators"]["PHYLUM"] = {"items": phyla}
        print(f"[P99 parse_text] PHYLUM count = {len(phyla)}")

    # F/B ratio (calculated from phylum data)
    fb_ratio = _parse_fb_ratio(text, phyla)
    if fb_ratio is not None:
        result["indicators"]["FB_RATIO"] = {"value": fb_ratio}
        print(f"[P99 parse_text] FB_RATIO = {fb_ratio}")

    # Genus data (page 12 of source PDF)
    genera = _parse_genus_table(text)
    if genera:
        result["indicators"]["GENUS"] = {"items": genera}
        print(f"[P99 parse_text] GENUS count = {len(genera)}")

    # Beneficial, harmful, neutral bacteria
    beneficial, harmful, neutral = _parse_bacteria_table_pages(text)
    if beneficial:
        result["indicators"]["BENEFICIAL_BACTERIA"] = {"items": beneficial}
        print(f"[P99 parse_text] BENEFICIAL_BACTERIA count = {len(beneficial)}")
    if harmful:
        result["indicators"]["HARMFUL_BACTERIA"] = {"items": harmful}
        print(f"[P99 parse_text] HARMFUL_BACTERIA count = {len(harmful)}")
    if neutral:
        result["indicators"]["NEUTRAL_BACTERIA"] = {"items": neutral}
        print(f"[P99 parse_text] NEUTRAL_BACTERIA count = {len(neutral)}")

    # Disease risks
    risks = _parse_disease_risks(text)
    if risks:
        result["indicators"]["DISEASE_RISKS"] = {"items": risks}
        print(f"[P99 parse_text] DISEASE_RISKS count = {len(risks)}")

    # Metabolism
    metabolism = _parse_metabolism(text)
    if metabolism:
        result["indicators"]["METABOLISM"] = metabolism
        print(f"[P99 parse_text] METABOLISM = {metabolism}")

    # Immunity
    immunity = _parse_immunity(text)
    if immunity:
        result["indicators"]["IMMUNITY"] = immunity
        print(f"[P99 parse_text] IMMUNITY = {immunity}")

    print(f"[P99 parse_text] DONE, indicator_keys = {list(result['indicators'].keys())}")
    return result


def parse_pdf(pdf_path: str) -> dict:
    text = extract_text_from_pdf(pdf_path)
    return parse_text(text, source_name=Path(pdf_path).name)