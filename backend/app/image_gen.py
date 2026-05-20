"""OpenAI 兼容 gpt-image-2 客户端 - 用户自带 base_url + key"""
import base64
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

import httpx


LOG_DIR = Path(__file__).resolve().parent.parent / "logs" / "image_gen"


def _log(msg: str):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    ts_path = LOG_DIR / f"image_gen_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    with open(ts_path, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}\n")


class ImageGenError(Exception):
    pass


def generate_image(
    base_url: str,
    api_key: str,
    prompt: str,
    model: str = "gpt-image-2",
    size: str = "1024x1536",
    timeout: float = 300.0,
) -> bytes:
    if not base_url or not api_key:
        raise ImageGenError("缺少图像生成 base_url 或 API Key")

    base = base_url.rstrip("/")
    # Avoid double appending if base_url already ends with /images/generations, /v1, or /generations
    if base.endswith("/images/generations") or base.endswith("/v1/images/generations") or base.endswith("/generations"):
        url = base
    elif base.endswith("/images"):
        url = base + "/generations"
    elif "/images" in base:
        url = base
    else:
        url = base + "/images/generations"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "prompt": prompt,
        "size": size,
        "n": 1,
    }

    _log(f"[REQUEST] url={url} model={model} size={size}")

    try:
        with httpx.Client(timeout=timeout) as client:
            resp = client.post(url, json=payload, headers=headers)
    except httpx.HTTPError as e:
        _log(f"[HTTP_ERROR] {e}")
        raise ImageGenError(f"图像生成请求失败 (URL={url}): {e}") from e

    _log(f"[RESPONSE] status={resp.status_code} body={resp.text[:500]}")

    if resp.status_code >= 400:
        raise ImageGenError(f"图像生成 API 返回 {resp.status_code} (URL={url}): {resp.text[:500]}")

    try:
        data = resp.json()
    except Exception as e:
        _log(f"[JSON_PARSE_ERROR] status={resp.status_code} error={e} body={resp.text[:300]}")
        raise ImageGenError(f"响应 JSON 解析失败 (status={resp.status_code}): {e}, body={resp.text[:300]}") from e

    item = (data.get("data") or [{}])[0]

    b64 = item.get("b64_json")
    if b64:
        _log(f"[SUCCESS] b64_json len={len(b64)}")
        return base64.b64decode(b64)

    img_url = item.get("url")
    if img_url:
        try:
            with httpx.Client(timeout=timeout) as client:
                r = client.get(img_url)
                r.raise_for_status()
            _log(f"[SUCCESS] url={img_url} size={len(r.content)}")
            return r.content
        except httpx.HTTPError as e:
            _log(f"[IMG_DOWNLOAD_ERROR] {e}")
            raise ImageGenError(f"下载生成图片失败: {e}") from e

    _log(f"[NO_OUTPUT] data keys={list(data.keys())}")
    raise ImageGenError(f"图像生成响应缺少 b64_json/url: {data}")


def test_endpoint(base_url: str, api_key: str, timeout: float = 15.0) -> dict:
    if not base_url or not api_key:
        raise ImageGenError("缺少图像生成 base_url 或 API Key")

    # 用实际生成接口的路径 + /images/generations 做连通性测试
    base = base_url.rstrip("/")
    if base.endswith("/images/generations") or base.endswith("/v1/images/generations") or base.endswith("/generations"):
        test_url = base
    elif base.endswith("/images"):
        test_url = base + "/generations"
    elif "/images" in base:
        test_url = base
    else:
        test_url = base + "/images/generations"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {"model": "gpt-image-2", "prompt": "test", "size": "1024x1024", "n": 1}

    try:
        with httpx.Client(timeout=timeout) as client:
            resp = client.post(test_url, json=payload, headers=headers)
    except httpx.HTTPError as e:
        raise ImageGenError(f"连通测试失败: {e}") from e

    if resp.status_code == 401 or resp.status_code == 403:
        raise ImageGenError(f"鉴权失败 ({resp.status_code}): API Key 无效或权限不足")
    if resp.status_code >= 400:
        raise ImageGenError(f"请求失败 ({resp.status_code}): {resp.text[:300]}")
    return {"status_code": resp.status_code, "ok": True}
