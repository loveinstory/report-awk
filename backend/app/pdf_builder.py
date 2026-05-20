"""合并 10 张 PNG 为 A4 PDF (参考 p03 技能 build_pdf.py)"""
import os
from pathlib import Path
from typing import List

from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def build_pdf(image_paths: List[str], output_path: str) -> str:
    c = canvas.Canvas(output_path, pagesize=A4)
    page_w, page_h = A4

    for img_path in image_paths:
        if not os.path.exists(img_path):
            continue
        with Image.open(img_path) as img:
            iw, ih = img.size
        scale = min(page_w / iw, page_h / ih)
        dw, dh = iw * scale, ih * scale
        x = (page_w - dw) / 2
        y = (page_h - dh) / 2
        c.drawImage(img_path, x, y, width=dw, height=dh)
        c.showPage()

    c.save()
    return output_path
