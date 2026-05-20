"""
体检化验单 PDF 解析器 - 验证版

用法:
    python parse_lab_pdf.py <pdf_path>

输出:
    JSON 格式的结构化数据 (患者信息 + 12 项指标)
"""
import sys
import re
import json
import io
from pathlib import Path

import pdfplumber

INDICATOR_ALIASES = {
    "ALB":   ["白蛋白(ALB)", "白蛋白", "ALB"],
    "GLU":   ["葡萄糖(GLU)", "葡萄糖", "空腹血糖", "GLU"],
    "GSP":   ["糖化血浆蛋白(GSP)", "糖化血浆蛋白", "糖化血清蛋白", "GSP"],
    "TCH":   ["总胆固醇(TCH)", "总胆固醇", "TCH", "CHOL"],
    "TG":    ["甘油三酯(TG)", "甘油三酯", "TG", "TRIG"],
    "HDL_C": ["高密度脂蛋白胆固醇(HDL-C)", "高密度脂蛋白胆固醇", "高密度脂蛋白", "HDL-C", "HDL"],
    "LDL_C": ["低密度脂蛋白胆固醇(LDL-C)", "低密度脂蛋白胆固醇", "低密度脂蛋白", "LDL-C", "LDL"],
    "APO_A1":   ["载脂蛋白A1(APO-A1)", "载脂蛋白A1", "APO-A1", "APOA1"],
    "APO_B":    ["载脂蛋白B(APO-B)", "载脂蛋白B", "APO-B", "APOB"],
    "C_P":   ["C肽(C-P)", "C肽", "C-P"],
    "INS":   ["胰岛素(Ins)", "胰岛素", "Ins", "INS"],
    "HBA1C": ["糖化血红蛋白A1C", "HbA1c", "HBA1C", "A1C"],
    "AVG_GLU": ["平均血糖"],
    "HBA1":  ["糖化血红蛋白A1", "HbA1"],
    "HBA1AB": ["糖化血红蛋白A1ab", "HbA1ab"],
}

UNITS = {
    "ALB": "g/L", "GLU": "mmol/L", "GSP": "mmol/L", "TCH": "mmol/L",
    "TG": "mmol/L", "HDL_C": "mmol/L", "LDL_C": "mmol/L",
    "APO_A1": "g/L", "APO_B": "g/L",
    "C_P": "ng/mL", "INS": "uU/mL",
    "HBA1C": "%", "AVG_GLU": "mmol/L", "HBA1": "%", "HBA1AB": "%",
}


def extract_text_pages(pdf_path: str) -> list[str]:
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            pages.append(page.extract_text() or "")
    return pages


def extract_patient_info(full_text: str) -> dict:
    info = {}

    m = re.search(r"姓\s*名\s*[:：]\s*([^\s　]+)", full_text)
    if m:
        info["name"] = m.group(1)

    m = re.search(r"性\s*别\s*[:：]\s*([男女])", full_text)
    if m:
        info["gender"] = m.group(1)

    m = re.search(r"年\s*龄\s*[:：]\s*(\d+)\s*岁", full_text)
    if m:
        info["age"] = int(m.group(1))

    for line in full_text.split("\n"):
        m = re.search(r"送检单位\s*[:：]\s*(\S+?)(?:\s+(?:检验目的|姓\s*名|样本编号|条码号|检测项目)|$)", line)
        if m:
            info["company"] = m.group(1).strip()
            break

    m = re.search(r"条\s*码\s*号\s*[:：]\s*(\d+)", full_text)
    if m:
        info["sample_id"] = m.group(1)

    m = re.search(r"采样时间\s*[:：]\s*(\d{4}-\d{2}-\d{2})", full_text)
    if m:
        info["sample_date"] = m.group(1)
    m = re.search(r"报告时间\s*[:：]\s*(\d{4}-\d{2}-\d{2})", full_text)
    if m:
        info["report_date"] = m.group(1)

    return info


def parse_indicator_line(line: str) -> tuple[str, dict] | None:
    """
    每行典型格式:
      项目名(英文) 数值 [↑↓] 参考范围 单位 检验方法
      e.g. "甘油三酯(TG) 4.31 ↑ ≤1.71 mmol/L 酶法-比色法"
    """
    line = line.strip()
    if not line:
        return None

    matched_key = None
    matched_alias = None
    for key, aliases in INDICATOR_ALIASES.items():
        for alias in aliases:
            if alias in line:
                if matched_alias is None or len(alias) > len(matched_alias):
                    matched_key = key
                    matched_alias = alias
    if not matched_key:
        return None

    rest = line[line.index(matched_alias) + len(matched_alias):].strip()

    m = re.match(r"([\d.]+)\s*([↑↓]?)\s*(.*)", rest)
    if not m:
        return None

    value_str, arrow, tail = m.group(1), m.group(2), m.group(3).strip()
    try:
        value = float(value_str)
    except ValueError:
        return None

    ref = ""
    ref_match = re.match(
        r"([≤≥<>＜＞]\s*[\d.]+|[\d.]+\s*(?:--|—|-|~)\s*[\d.]+|[\d.]+)",
        tail,
    )
    if ref_match:
        ref = ref_match.group(1).replace(" ", "").replace("--", "-").replace("—", "-")

    return matched_key, {
        "value": value,
        "arrow": arrow,
        "ref": ref,
        "unit": UNITS.get(matched_key, ""),
    }


def parse_pdf(pdf_path: str) -> dict:
    pages_text = extract_text_pages(pdf_path)
    full_text = "\n".join(pages_text)

    result = {
        "source_file": Path(pdf_path).name,
        "pages": len(pages_text),
        "patient": extract_patient_info(full_text),
        "indicators": {},
    }

    for line in full_text.split("\n"):
        parsed = parse_indicator_line(line)
        if parsed:
            key, data = parsed
            if key not in result["indicators"]:
                result["indicators"][key] = data

    return result


def main():
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8":
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

    if len(sys.argv) < 2:
        print("Usage: python parse_lab_pdf.py <pdf_path> [<pdf_path> ...]")
        sys.exit(1)

    for pdf_path in sys.argv[1:]:
        if not Path(pdf_path).exists():
            print(f"NOT FOUND: {pdf_path}")
            continue
        print(f"\n{'='*80}\nParsing: {pdf_path}\n{'='*80}")
        try:
            result = parse_pdf(pdf_path)
            print(json.dumps(result, ensure_ascii=False, indent=2))
        except Exception as e:
            print(f"ERROR: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()
