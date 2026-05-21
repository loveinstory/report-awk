"""P01 糖脂代谢 package — re-exports existing modules directly."""
from app.prompts import PAGES, render_prompt
from app.parser import parse_text, parse_pdf, extract_text_from_pdf, INDICATOR_ALIASES, UNITS
from app.metrics import compute_derived, judge_status, assess_risks, STATUS_RULES, STATUS_COLOR, STATUS_TEXT
from app.context import build_context

__all__ = [
    "PAGES",
    "render_prompt",
    "parse_text",
    "parse_pdf",
    "extract_text_from_pdf",
    "INDICATOR_ALIASES",
    "UNITS",
    "compute_derived",
    "judge_status",
    "assess_risks",
    "STATUS_RULES",
    "STATUS_COLOR",
    "STATUS_TEXT",
    "build_context",
]