"""阿里云 OCR: PDF 渲染为图片 -> RecognizeAdvanced -> 全文文本"""
import io
import json
from pathlib import Path
from typing import List, Optional

import fitz
from PIL import Image

from alibabacloud_ocr_api20210707.client import Client as OcrClient
from alibabacloud_ocr_api20210707 import models as ocr_models
from alibabacloud_tea_openapi import models as open_api_models
from alibabacloud_tea_util import models as util_models


def _build_client(access_key_id: str, access_key_secret: str) -> OcrClient:
    config = open_api_models.Config(
        access_key_id=access_key_id,
        access_key_secret=access_key_secret,
        endpoint="ocr-api.cn-hangzhou.aliyuncs.com",
    )
    return OcrClient(config)


def pdf_to_images(pdf_path: str, dpi: int = 200) -> List[bytes]:
    images: List[bytes] = []
    with fitz.open(pdf_path) as doc:
        zoom = dpi / 72
        matrix = fitz.Matrix(zoom, zoom)
        for page in doc:
            pix = page.get_pixmap(matrix=matrix, alpha=False)
            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            buf = io.BytesIO()
            img.save(buf, format="PNG", optimize=True)
            images.append(buf.getvalue())
    return images


def recognize_image(client: OcrClient, image_bytes: bytes) -> tuple[str, dict]:
    body = io.BytesIO(image_bytes)
    request = ocr_models.RecognizeAdvancedRequest(body=body)
    runtime = util_models.RuntimeOptions(read_timeout=60000, connect_timeout=10000)
    response = client.recognize_advanced_with_options(request, runtime)
    raw = response.body.data or ""
    parsed_payload: dict = {}
    text: str = ""
    if isinstance(raw, str) and raw.startswith("{"):
        try:
            parsed_payload = json.loads(raw)
            text = parsed_payload.get("content", "") or _flatten_prism(parsed_payload)
        except json.JSONDecodeError:
            text = raw
    else:
        text = raw or ""
    return text, parsed_payload or {"raw": raw}


def _flatten_prism(parsed: dict) -> str:
    words = parsed.get("prism_wordsInfo") or []
    return "\n".join(w.get("word", "") for w in words if w.get("word"))


def test_credentials(access_key_id: str, access_key_secret: str) -> dict:
    if not access_key_id or not access_key_secret:
        raise ValueError("缺少阿里云 OCR 凭证 (AccessKey ID / Secret)")

    img = Image.new("RGB", (200, 60), color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")

    client = _build_client(access_key_id, access_key_secret)
    request = ocr_models.RecognizeAdvancedRequest(body=io.BytesIO(buf.getvalue()))
    runtime = util_models.RuntimeOptions(read_timeout=15000, connect_timeout=10000)
    response = client.recognize_advanced_with_options(request, runtime)
    return {
        "status_code": response.status_code,
        "request_id": (response.body.request_id if response.body else None),
    }


def ocr_pdf(
    pdf_path: str,
    access_key_id: str,
    access_key_secret: str,
    log_dir: Optional[Path] = None,
    progress_callback=None,
) -> str:
    """OCR a PDF and return merged text. Calls progress_callback(total, current, msg) if provided."""
    if not access_key_id or not access_key_secret:
        raise ValueError("缺少阿里云 OCR 凭证 (AccessKey ID / Secret)")
    client = _build_client(access_key_id, access_key_secret)
    images = pdf_to_images(pdf_path)
    total = len(images)

    if log_dir is not None:
        log_dir.mkdir(parents=True, exist_ok=True)

    parts: List[str] = []
    for idx, img in enumerate(images, 1):
        text, payload = recognize_image(client, img)
        parts.append(f"--- PAGE {idx} ---\n{text}")
        if progress_callback:
            progress_callback(total, idx, f"正在识别第 {idx}/{total} 页...")
        if log_dir is not None:
            (log_dir / f"page_{idx:02d}.png").write_bytes(img)
            (log_dir / f"page_{idx:02d}.json").write_text(
                json.dumps(payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            (log_dir / f"page_{idx:02d}.txt").write_text(text, encoding="utf-8")

    merged = "\n".join(parts)
    if log_dir is not None:
        (log_dir / "merged.txt").write_text(merged, encoding="utf-8")
    return merged
