"""配置持久化：OCR 凭证、图像生成配置、品牌配置"""
import base64
import json
from pathlib import Path

_CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.json"
# logos 放在项目根目录 d:/awk-report/health-report-tool/logos/
_BACKEND_DIR = Path(__file__).resolve().parent.parent  # = d:/awk-report/health-report-tool/backend
_PROJECT_ROOT = _BACKEND_DIR.parent  # = d:/awk-report/health-report-tool
_LOGOS_DIR = _PROJECT_ROOT / "logos"
_LOGOS_DIR.mkdir(parents=True, exist_ok=True)


def _load() -> dict:
    if not _CONFIG_PATH.exists():
        return {}
    try:
        return json.loads(_CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save(data: dict) -> None:
    _CONFIG_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load_config() -> dict:
    data = _load()

    # logo_url: config 里存的是文件路径，加载时转回 base64 data URI
    logo_url = data.get("brand", {}).get("logo_url", "")
    if logo_url:
        logo_path = _LOGOS_DIR / logo_url
        if logo_path.exists():
            try:
                b64 = base64.b64encode(logo_path.read_bytes()).decode("ascii")
                # 假设 PNG，根据实际可扩展
                logo_url = f"data:image/png;base64,{b64}"
            except Exception:
                logo_url = ""
        else:
            logo_url = ""
    else:
        logo_url = ""

    return {
        "ocr": {
            "useOcr": data.get("ocr", {}).get("use_ocr", True),
            "aliyunAccessKeyId": data.get("ocr", {}).get("aliyun_access_key_id", ""),
            "aliyunAccessKeySecret": data.get("ocr", {}).get("aliyun_access_key_secret", ""),
        },
        "imageGen": {
            "baseUrl": data.get("image_gen", {}).get("base_url", ""),
            "apiKey": data.get("image_gen", {}).get("api_key", ""),
            "model": data.get("image_gen", {}).get("model", "gpt-image-2"),
            "size": data.get("image_gen", {}).get("size", "1024x1536"),
        },
        "brand": {
            "primary": data.get("brand", {}).get("primary", "#1F618D"),
            "secondary": data.get("brand", {}).get("secondary", "#27AE60"),
            "logoUrl": logo_url,
            "companyName": data.get("brand", {}).get("company_name", ""),
            "companyFullName": data.get("brand", {}).get("company_full_name", ""),
            "phone": data.get("brand", {}).get("phone", ""),
            "website": data.get("brand", {}).get("website", ""),
            "address": data.get("brand", {}).get("address", ""),
        },
    }


def save_config(cfg: dict) -> None:
    # logo: 前端传 base64 data URI，保存时写文件，config.json 只存文件名
    logo_url = cfg.get("brand", {}).get("logoUrl", "") or ""
    logo_filename = ""

    if logo_url.startswith("data:"):
        try:
            header, b64_data = logo_url.split(",", 1)
            img_bytes = base64.b64decode(b64_data)
            logo_filename = "current_logo.png"
            logo_path = _LOGOS_DIR / logo_filename
            logo_path.write_bytes(img_bytes)
            print(f"[config] logo saved to {logo_path} ({len(img_bytes)} bytes)")
        except Exception as e:
            print(f"[config] logo save failed: {e}")
            logo_filename = ""
    elif logo_url:
        # 已经是路径，直接使用
        logo_filename = logo_url

    data = {
        "ocr": {
            "use_ocr": cfg.get("ocr", {}).get("useOcr", True),
            "aliyun_access_key_id": cfg.get("ocr", {}).get("aliyunAccessKeyId", ""),
            "aliyun_access_key_secret": cfg.get("ocr", {}).get("aliyunAccessKeySecret", ""),
        },
        "image_gen": {
            "base_url": cfg.get("imageGen", {}).get("baseUrl", ""),
            "api_key": cfg.get("imageGen", {}).get("apiKey", ""),
            "model": cfg.get("imageGen", {}).get("model", "gpt-image-2"),
            "size": cfg.get("imageGen", {}).get("size", "1024x1536"),
        },
        "brand": {
            "primary": cfg.get("brand", {}).get("primary", "#1F618D"),
            "secondary": cfg.get("brand", {}).get("secondary", "#27AE60"),
            "logo_url": logo_filename,
            "company_name": cfg.get("brand", {}).get("companyName", ""),
            "company_full_name": cfg.get("brand", {}).get("companyFullName", ""),
            "phone": cfg.get("brand", {}).get("phone", ""),
            "website": cfg.get("brand", {}).get("website", ""),
            "address": cfg.get("brand", {}).get("address", ""),
        },
    }
    _save(data)
