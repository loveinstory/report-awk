"""FastAPI 入口: PDF 上传(OCR) -> 结构化数据 -> gpt-image-2 逐页生图 -> 合并 PDF"""
import asyncio
import base64
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Optional

from PIL import Image

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from .ocr import ocr_pdf, test_credentials as ocr_test_credentials
from .image_gen import generate_image, ImageGenError, test_endpoint as image_test_endpoint
from .pdf_builder import build_pdf
from . import tasks as task_mod
from . import config as config_mod
from .packages import get_package

app = FastAPI(title="糖脂代谢健康报告生成 API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

OUTPUT_ROOT = Path(tempfile.gettempdir()) / "health_report_outputs"
OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)

LOG_ROOT = Path(__file__).resolve().parent.parent / "logs" / "ocr"
LOG_ROOT.mkdir(parents=True, exist_ok=True)


def _safe_stem(name: str) -> str:
    stem = Path(name).stem
    return re.sub(r"[^A-Za-z0-9_\-一-鿿]+", "_", stem) or "file"


@app.post("/api/restart")
async def restart_server():
    """重启后端服务"""
    pid = os.getpid()
    kill_port_8000()
    start_backend()
    return {"ok": True, "message": "正在重启...", "pid": pid}


def kill_port_8000():
    """通过 netstat 获取 8000 端口 PID 并 kill"""
    try:
        result = subprocess.run(
            ["netstat", "-ano"],
            capture_output=True, text=True, encoding="utf-8",
        )
        for line in result.stdout.splitlines():
            if ":8000" in line and "LISTENING" in line:
                parts = line.split()
                for i, p in enumerate(parts):
                    if p == "LISTENING" and i + 1 < len(parts):
                        pid = parts[i + 1].strip()
                        subprocess.run(["taskkill", "/F", "/PID", pid], capture_output=True)
                        break
    except Exception:
        pass


def start_backend():
    """启动新的 uvicorn 进程"""
    backend_dir = Path(__file__).resolve().parent.parent
    subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8005"],
        cwd=str(backend_dir),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        stdin=subprocess.DEVNULL,
    )
    # 保存端口到 config.json 供前端查询
    try:
        import json as _json
        cfg_path = backend_dir / "config.json"
        cfg = {}
        if cfg_path.exists():
            cfg = _json.loads(cfg_path.read_text(encoding="utf-8"))
        cfg["_backend_port"] = 8005
        cfg_path.write_text(_json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


@app.get("/api/health")
def health():
    try:
        cfg_path = Path(__file__).resolve().parent.parent / "config.json"
        if cfg_path.exists():
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            port = cfg.get("_backend_port")
            return {"status": "ok", "port": port}
    except Exception:
        pass
    return {"status": "ok", "port": None}


@app.get("/api/config")
def get_config():
    """获取已保存的配置"""
    return config_mod.load_config()


@app.post("/api/config")
def post_config(cfg: dict):
    """保存配置到 backend/config.json"""
    logo_url = cfg.get("brand", {}).get("logoUrl", "") or ""
    print(f"[POST /api/config] logoUrl present={bool(logo_url)}, starts_with_data={logo_url.startswith('data:')}, len={len(logo_url)}")
    config_mod.save_config(cfg)
    return {"ok": True}


def _enrich(parsed: dict, package: str) -> dict:
    pkg = get_package(package)
    indicators = parsed.get("indicators", {})
    for key, item in indicators.items():
        item["judge"] = pkg.judge_status(key, item.get("value"))
    derived = pkg.compute_derived(indicators)
    risks = pkg.assess_risks(indicators, derived)
    print(f"[_enrich] package={package}, indicator_keys={list(indicators.keys())}")
    print(f"[_enrich] derived_keys={list(derived.keys())}")
    print(f"[_enrich] risks_keys={list(risks.keys())}")
    return {
        "patient": parsed.get("patient", {}),
        "indicators": indicators,
        "derived": derived,
        "risks": risks,
        "raw_text": parsed.get("raw_text", ""),
    }


@app.post("/api/parse/start")
async def parse_start_endpoint(
    file: UploadFile = File(...),
    ocr_provider: str = Form("aliyun"),
    aliyun_access_key_id: Optional[str] = Form(None),
    aliyun_access_key_secret: Optional[str] = Form(None),
    use_ocr: bool = Form(True),
    package: str = Form("p01"),
):
    """Save PDF to temp, create parse task, return task_id and stored params.

    The actual OCR runs when the SSE connection is opened at /api/parse/stream/{task_id}.
    """
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "仅支持 PDF 文件")

    suffix = Path(file.filename).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_dir = LOG_ROOT / f"{timestamp}_{_safe_stem(file.filename)}"

    parse_task = task_mod.create_parse_task()
    parse_task.status = "running"
    parse_task.tmp_path = tmp_path
    parse_task.log_dir = log_dir

    # Pack all params so SSE stream can pick them up
    params = {
        "use_ocr": use_ocr,
        "ocr_provider": ocr_provider,
        "aliyun_access_key_id": aliyun_access_key_id,
        "aliyun_access_key_secret": aliyun_access_key_secret,
        "package": package,
    }
    # Store params in the task
    parse_task._params = params

    return {
        "task_id": parse_task.task_id,
        "params": params,
    }


@app.get("/api/parse/stream/{task_id}")
async def parse_stream(
    task_id: str,
    use_ocr: bool = True,
    package: str = "p01",
    aliyun_access_key_id: Optional[str] = None,
    aliyun_access_key_secret: Optional[str] = None,
):
    """Open SSE connection for parse progress.

    Params can come from stored task (set by /api/parse/start) or query string.
    The OCR runs immediately when SSE is opened.
    """
    task = task_mod.get_parse_task(task_id)
    if not task:
        raise HTTPException(404, "解析任务不存在")

    # Params from query string (fallback)
    params: dict = getattr(task, "_params", {}) or {}
    if not params:
        params = {
            "use_ocr": use_ocr,
            "aliyun_access_key_id": aliyun_access_key_id,
            "aliyun_access_key_secret": aliyun_access_key_secret,
            "package": package,
        }

    use_ocr = params.get("use_ocr", True)
    aliyun_access_key_id = params.get("aliyun_access_key_id")
    aliyun_access_key_secret = params.get("aliyun_access_key_secret")
    package = params.get("package", "p01")
    pkg = get_package(package)

    async def event_gen():
        loop = asyncio.get_running_loop()

        def thread_progress(total: int, current: int, message: str):
            loop.call_soon_threadsafe(
                lambda: asyncio.create_task(
                    task_mod.emit_parse_progress(task, total, current, message)
                )
            )

        def do_ocr():
            return ocr_pdf(
                task.tmp_path,
                aliyun_access_key_id or "",
                aliyun_access_key_secret or "",
                task.log_dir,
                thread_progress if use_ocr else None,
            )

        try:
            if use_ocr and aliyun_access_key_id and aliyun_access_key_secret:
                task.log_dir.mkdir(parents=True, exist_ok=True)
                text = await asyncio.to_thread(do_ocr)
                parsed = pkg.parse_text(text, source_name="pdf")
            elif use_ocr:
                raise Exception("OCR 开启但未填写凭证")
            else:
                parsed = pkg.parse_pdf(task.tmp_path)

            enriched = _enrich(parsed, package)
            if task.log_dir and task.log_dir.exists():
                (task.log_dir / "parsed.json").write_text(
                    json.dumps(enriched, ensure_ascii=False, indent=2), encoding="utf-8"
                )
            await task_mod.emit_parse_done(task, enriched)
        except Exception as e:
            await task_mod.emit_parse_error(task, str(e))
        finally:
            Path(task.tmp_path).unlink(missing_ok=True)

        # Drain the queue until None (done signal)
        while True:
            event = await task.queue.get()
            if event is None:
                yield "event: end\ndata: {}\n\n"
                break
            yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"

    return StreamingResponse(event_gen(), media_type="text/event-stream", headers={
        "Cache-Control": "no-cache",
        "X-Accel-Buffering": "no",
    })


@app.post("/api/parse")
async def parse_endpoint(
    file: UploadFile = File(...),
    ocr_provider: str = Form("aliyun"),
    aliyun_access_key_id: Optional[str] = Form(None),
    aliyun_access_key_secret: Optional[str] = Form(None),
    use_ocr: bool = Form(True),
    package: str = Form("p01"),
):
    """Synchronous parse endpoint (no progress streaming)."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "仅支持 PDF 文件")

    suffix = Path(file.filename).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_dir = LOG_ROOT / f"{timestamp}_{_safe_stem(file.filename)}"
    pkg = get_package(package)

    try:
        if use_ocr and aliyun_access_key_id and aliyun_access_key_secret:
            log_dir.mkdir(parents=True, exist_ok=True)
            try:
                text = await asyncio.to_thread(
                    ocr_pdf, tmp_path, aliyun_access_key_id, aliyun_access_key_secret, log_dir, None
                )
                parsed = pkg.parse_text(text, source_name=Path(file.filename).name)
            except Exception as e:
                raise HTTPException(500, f"OCR 失败: {e}")
        else:
            parsed = pkg.parse_pdf(tmp_path)
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    enriched = _enrich(parsed, package)
    if log_dir.exists():
        (log_dir / "parsed.json").write_text(
            json.dumps(enriched, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    return enriched


class OcrTestRequest(BaseModel):
    aliyun_access_key_id: str
    aliyun_access_key_secret: str


@app.post("/api/test/ocr")
async def test_ocr_endpoint(req: OcrTestRequest):
    try:
        result = await asyncio.to_thread(
            ocr_test_credentials,
            req.aliyun_access_key_id,
            req.aliyun_access_key_secret,
        )
    except Exception as e:
        raise HTTPException(400, f"OCR 测试失败: {e}")
    return {"ok": True, **result}


class ImageGenTestRequest(BaseModel):
    base_url: str
    api_key: str


@app.post("/api/test/image-gen")
async def test_image_gen_endpoint(req: ImageGenTestRequest):
    try:
        result = await asyncio.to_thread(image_test_endpoint, req.base_url, req.api_key)
    except ImageGenError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(400, f"图像生成测试失败: {e}")
    return {"ok": True, **result}


class GenerateStartRequest(BaseModel):
    package: str = "p01"
    patient: dict
    indicators: dict
    derived: dict
    risks: dict
    brand: dict
    image_base_url: str
    image_api_key: str
    image_model: str = "gpt-image-2"
    image_size: str = "1024x1536"


@app.post("/api/generate/start")
async def generate_start(req: GenerateStartRequest):
    if not req.image_base_url or not req.image_api_key:
        raise HTTPException(400, "请填写图像生成 base_url 与 API Key")

    pkg = get_package(req.package)
    parsed = {"patient": req.patient, "indicators": req.indicators}
    base_ctx = pkg.build_context(parsed, req.derived, req.risks, req.brand)

    task = task_mod.create_task(OUTPUT_ROOT)

    asyncio.create_task(_run_generation(task, base_ctx, req, pkg))
    return {"task_id": task.task_id}


def _save_logo(brand: dict) -> Optional[str]:
    """Read saved logo file from backend/logos/ and return its path."""
    logo_url = brand.get("logoUrl", "") or ""
    print(f"[_save_logo] logoUrl type={type(logo_url).__name__}, starts_with_data={logo_url.startswith('data:')}, len={len(logo_url) if logo_url else 0}")

    # 如果是 base64 data URI，说明是刚上传还没走 saveConfig，直接解码存文件
    if logo_url.startswith("data:"):
        try:
            header, data = logo_url.split(",", 1)
            img_data = base64.b64decode(data)
            logos_dir = Path(__file__).resolve().parent.parent / "logos"
            logos_dir.mkdir(parents=True, exist_ok=True)
            tmp_path = logos_dir / "current_logo.png"
            tmp_path.write_bytes(img_data)
            print(f"[_save_logo] base64 logo saved to {tmp_path}, size={len(img_data)} bytes")
            return str(tmp_path)
        except Exception as e:
            print(f"[_save_logo] FAILED to save base64 logo: {e}")
            import traceback; traceback.print_exc()
            return None

    # 否则是文件名，从项目根目录 logos/ 读取
    if logo_url:
        logos_dir = Path(__file__).resolve().parent.parent / "logos"
        logo_path = logos_dir / logo_url
        print(f"[_save_logo] looking for logo file: {logo_path}, exists={logo_path.exists()}")
        if logo_path.exists():
            print(f"[_save_logo] found logo at {logo_path}")
            return str(logo_path)
        print(f"[_save_logo] logo file not found: {logo_path}")
    else:
        print(f"[_save_logo] logoUrl is empty, nothing to load")
    return None


def _write_placeholder(path: Path):
    """Write a solid-color placeholder PNG for failed pages."""
    try:
        img = Image.new("RGB", (1024, 1536), color=(240, 246, 250))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        path.write_bytes(buf.read())
    except Exception as e:
        print(f"[_write_placeholder] failed: {e}")


def _composite_logo(img_path: str, logo_path: str, target_size: tuple[int, int] = (1024, 1536)):
    """Overlay logo PNG onto the generated image at top-left corner."""
    try:
        print(f"[_composite_logo] img_path={img_path}, logo_path={logo_path}")
        bg = Image.open(img_path).convert("RGBA")
        logo = Image.open(logo_path).convert("RGBA")
        iw, ih = bg.size
        lw, lh = logo.size
        print(f"[_composite_logo] bg size={iw}x{ih}, logo size={lw}x{lh}")

        # Logo occupies roughly 80px height at 1536px image height → scale proportionally
        logo_display_h = int(round(ih * 80 / 1536))
        logo_display_w = int(round(logo_display_h * lw / lh))
        logo_display_w = min(lw, logo_display_w)
        logo_display_h = int(round(logo_display_w * lh / lw))
        logo_resized = logo.resize((logo_display_w, logo_display_h), Image.LANCZOS)
        print(f"[_composite_logo] resized logo to {logo_display_w}x{logo_display_h}")

        pad = int(round(iw * 12 / 1024))  # ~12px at 1024 width
        bg.paste(logo_resized, (pad, pad), logo_resized)
        bg_rgb = bg.convert("RGB")
        buf = io.BytesIO()
        bg_rgb.save(buf, format="PNG")
        buf.seek(0)
        Path(img_path).write_bytes(buf.read())
        print(f"[_composite_logo] SUCCESS, saved to {img_path}")
    except Exception as e:
        print(f"[_composite_logo] FAILED: {e}")
        import traceback
        traceback.print_exc()


def _make_safe_prompt(package: str, idx: int, ctx: dict) -> str:
    """被内容政策拦截时，返回不含医疗/饮食词汇的简化版 prompt"""
    page_num = ctx.get("PAGE_NUM", f"{idx+1:02d}")
    primary = ctx.get("PRIMARY_COLOR", "#1B6FB0")
    secondary = ctx.get("SECONDARY_COLOR", "#4A9D5E")

    p01_safe = {
        0: f"""Professional medical health report cover page. A4 portrait. Pure white background.
TOP-LEFT: blank (logo will be added later).
CENTER: '糖脂代谢功能评估' bold large text in {primary}.
CENTER: '健康管理报告' second line bold in {primary}.
Center: soft blue-green abstract scientific illustration.
BOTTOM: patient info card with name, gender, age, phone, company, sample_id, date.
FOOTER: company name centered, page number '{page_num}' bottom right.
Color scheme: {primary} blue, {secondary} green.""",

        1: f"""Professional medical health report page. A4 portrait. White background.
TOP-LEFT blank (logo later). TOP-RIGHT: '{page_num}' badge in {primary}.
Title: '评估结果概述与核心指标'.
Content: 2x2 grid of indicator cards (TG, HDL-C, LDL-C, GLU) with values and status badges.
AI interpretation card below.
FOOTER: company name centered, page '{page_num}' right.
Colors: {primary} blue, {secondary} green.""",

        2: f"""Professional medical health report page. A4 portrait. White background.
TOP-LEFT blank (logo later). Title: '血糖代谢与胰岛功能'.
Content: data table with glucose indicators, insulin and C-peptide cards.
Summary checklist. Tip box. FOOTER centered page '{page_num}'.
Colors: {primary} blue, {secondary} green.""",

        3: f"""Professional medical health report page. A4 portrait. White background.
TOP-LEFT blank (logo later). Title: '血脂全谱深度评估分析'.
Content: 2x2 grid of lipid cards (TG, TCH, HDL-C, LDL-C) with values and badges.
Apo lipoprotein table. HDL-C interpretation card.
FOOTER centered, page '{page_num}' right.
Colors: {primary} blue, {secondary} green.""",

        4: f"""Professional medical health report page. A4 portrait. White background.
TOP-LEFT blank (logo later). Title: '关键代谢平衡指数分析'.
Content: TG/HDL-C ratio bar chart, HOMA-IR gauge, Non-HDL-C bar chart.
All with values and interpretation boxes. FOOTER centered page '{page_num}'.
Colors: {primary} blue, {secondary} green.""",

        5: f"""Professional medical health report page. A4 portrait. White background.
TOP-LEFT blank (logo later). Title: '疾病风险综合评估'.
Content: 3 risk assessment cards (cardiovascular, metabolic, diabetes).
Each with level stars, checklist items, interpretation boxes.
FOOTER centered page '{page_num}'. Colors: {primary} blue, {secondary} green.""",

        6: f"""Professional medical health report page. A4 portrait. White background.
TOP-LEFT blank (logo later). Title: '精准干预方案 · 饮食管理'.
Content: diet principle card, three color-light food guide (green/yellow/red),
daily diet plan suggestion. FOOTER centered page '{page_num}'.
Colors: {primary} blue, {secondary} green.""",

        7: f"""Professional medical health report page. A4 portrait. White background.
TOP-LEFT blank (logo later). Title: '精准干预方案 · 运动与生活方式'.
Content: exercise prescription card, lifestyle adjustment card,
mental health and stress management card.
FOOTER centered page '{page_num}'. Colors: {primary} blue, {secondary} green.""",

        8: f"""Professional medical health report page. A4 portrait. White background.
TOP-LEFT blank (logo later). Title: '营养素补充与功能医学干预'.
Content: nutrition supplements card, functional medicine card.
FOOTER centered page '{page_num}'. Colors: {primary} blue, {secondary} green.""",

        9: f"""Professional medical health report closing page. A4 portrait. White background.
TOP-LEFT blank (logo later). Title: '知识科普与长期健康管理'.
Content: health tip text, disclaimer box, company contact info.
FOOTER centered, page '{page_num}' right. Colors: {primary} blue, {secondary} green.""",
    }

    p02_safe = {
        0: f"""Professional medical health report cover page. A4 portrait. Pure white background.
TOP-LEFT: blank (logo will be added later).
CENTER: '肠道功能综合评估' bold large text in {primary}.
CENTER: '健康管理报告' second line bold in {primary}.
Center: soft blue-green abstract scientific illustration.
BOTTOM: patient info card with name, gender, age, phone, company, sample_id, date.
FOOTER: company name centered, page number '{page_num}' bottom right.
Color scheme: {primary} blue, {secondary} green.""",

        1: f"""Professional medical health report page. A4 portrait. White background.
TOP-LEFT blank (logo later). TOP-RIGHT: '{page_num}' badge in {primary}.
Title: '评估结果概览'.
Content: 2 indicator cards (FC, Total IgE) with values and status badges.
AI summary card below.
FOOTER: company name centered, page '{page_num}' right.
Colors: {primary} blue, {secondary} green.""",

        2: f"""Professional medical health report page. A4 portrait. White background.
TOP-LEFT blank (logo later). Title: '肠道微生态深度评估'.
Content: gut microbiome overview card, dysbiosis signs list.
Summary checklist. FOOTER centered page '{page_num}'.
Colors: {primary} blue, {secondary} green.""",

        3: f"""Professional medical health report page. A4 portrait. White background.
TOP-LEFT blank (logo later). Title: '肠道屏障功能分析'.
Content: gut barrier function card, leaky gut markers.
Interpretation box. FOOTER centered page '{page_num}'.
Colors: {primary} blue, {secondary} green.""",

        4: f"""Professional medical health report page. A4 portrait. White background.
TOP-LEFT blank (logo later). Title: '肠道炎症与免疫功能'.
Content: FC result card with value and status, Total IgE card.
Immune interpretation box. FOOTER centered page '{page_num}'.
Colors: {primary} blue, {secondary} green.""",

        5: f"""Professional medical health report page. A4 portrait. White background.
TOP-LEFT blank (logo later). Title: '消化吸收功能综合评估'.
Content: digestion function card, absorption metrics.
Summary checklist. FOOTER centered page '{page_num}'.
Colors: {primary} blue, {secondary} green.""",

        6: f"""Professional medical health report page. A4 portrait. White background.
TOP-LEFT blank (logo later). Title: '精准干预方案 · 饮食管理'.
Content: diet principle card, three color-light food guide (green/yellow/red),
daily diet plan suggestion. FOOTER centered page '{page_num}'.
Colors: {primary} blue, {secondary} green.""",

        7: f"""Professional medical health report page. A4 portrait. White background.
TOP-LEFT blank (logo later). Title: '精准干预方案 · 运动与生活方式'.
Content: exercise prescription card, lifestyle adjustment card,
mental health and stress management card.
FOOTER centered page '{page_num}'. Colors: {primary} blue, {secondary} green.""",

        8: f"""Professional medical health report page. A4 portrait. White background.
TOP-LEFT blank (logo later). Title: '营养素补充与功能医学干预'.
Content: nutrition supplements card, functional medicine card.
FOOTER centered page '{page_num}'. Colors: {primary} blue, {secondary} green.""",

        9: f"""Professional medical health report closing page. A4 portrait. White background.
TOP-LEFT blank (logo later). Title: '知识科普与长期健康管理'.
Content: health tip text, disclaimer box, company contact info.
FOOTER centered, page '{page_num}' right. Colors: {primary} blue, {secondary} green.""",
    }

    safe_map = {"p01": p01_safe, "p02": p02_safe}
    # p05 and p99 also use their own prompts which are descriptive enough
    return safe_map.get(package, p01_safe).get(idx, f"Professional report page {page_num}. White background. A4 portrait.")


async def _run_generation(task, base_ctx: dict, req: GenerateStartRequest, pkg):
    task.status = "running"
    image_paths = []
    patient = req.patient or {}
    pkg_meta = {
        "p01": "糖脂代谢健康管理报告",
        "p02": "肠道功能健康管理报告",
        "p05": "压力激素健康管理报告",
        "p99": "深度肠道菌群健康管理报告",
    }
    pdf_name_parts = [
        pkg_meta.get(req.package, "健康管理报告"),
        req.brand.get("companyName", ""),
        patient.get("name", ""),
        patient.get("report_date", ""),
    ]
    pdf_filename = "_".join(p for p in pdf_name_parts if p) + ".pdf"
    pages = pkg.PAGES

    try:
        logo_path = _save_logo(req.brand)
        for idx, page in enumerate(pages):
            page_num = f"{idx + 1:02d}"
            ctx = {**base_ctx, "PAGE_NUM": page_num}
            prompt = pkg.render_prompt(idx, ctx)

            await task_mod.emit(task, {
                "type": "page_start",
                "index": idx,
                "page_num": page_num,
                "title": page["title"],
            })

            try:
                img_bytes = await asyncio.to_thread(
                    generate_image,
                    req.image_base_url,
                    req.image_api_key,
                    prompt,
                    req.image_model,
                    req.image_size,
                )
            except ImageGenError as e:
                err_str = str(e)
                # content_policy_violation → 用简化版 prompt 重试一次
                if "content_policy_violation" in err_str or "content_filter" in err_str:
                    print(f"[_run_generation] content_policy_violation，第 {idx} 页改用简化 prompt 重试")
                    try:
                        simple_prompt = _make_safe_prompt(req.package, idx, ctx)
                        img_bytes = await asyncio.to_thread(
                            generate_image,
                            req.image_base_url,
                            req.image_api_key,
                            simple_prompt,
                            req.image_model,
                            req.image_size,
                        )
                    except ImageGenError as e2:
                        err_str = str(e2)
                        await task_mod.emit(task, {
                            "type": "page_error",
                            "index": idx,
                            "error": f"简化重试也失败: {err_str}",
                        })
                        existing = next((p for p in task.pages if p["index"] == idx), None)
                        if existing:
                            existing.update({"status": "error", "error": f"简化重试也失败: {err_str}"})
                        else:
                            task.pages.append({
                                "index": idx,
                                "page_num": page_num,
                                "title": page["title"],
                                "filename": page["filename"],
                                "status": "error",
                                "error": f"简化重试也失败: {err_str}",
                            })
                        task.status = "partial"
                        task.error = "部分页面生成失败"
                        placeholder_path = task.output_dir / page["filename"]
                        _write_placeholder(placeholder_path)
                        image_paths.append(str(placeholder_path))
                        continue
                else:
                    await task_mod.emit(task, {
                        "type": "page_error",
                        "index": idx,
                        "error": err_str,
                    })
                    existing = next((p for p in task.pages if p["index"] == idx), None)
                    if existing:
                        existing.update({"status": "error", "error": err_str})
                    else:
                        task.pages.append({
                            "index": idx,
                            "page_num": page_num,
                            "title": page["title"],
                            "filename": page["filename"],
                            "status": "error",
                            "error": err_str,
                        })
                    task.status = "partial"
                    task.error = "部分页面生成失败"
                    placeholder_path = task.output_dir / page["filename"]
                    _write_placeholder(placeholder_path)
                    image_paths.append(str(placeholder_path))
                    continue

            out_path = task.output_dir / page["filename"]
            out_path.write_bytes(img_bytes)
            if logo_path:
                _composite_logo(str(out_path), logo_path)
            image_paths.append(str(out_path))
            task.pages.append({
                "index": idx,
                "page_num": page_num,
                "title": page["title"],
                "filename": page["filename"],
            })

            await task_mod.emit(task, {
                "type": "page_done",
                "index": idx,
                "page_num": page_num,
                "title": page["title"],
                "filename": page["filename"],
                "url": f"/api/files/{task.task_id}/{page['filename']}",
            })

        pdf_path = task.output_dir / pdf_filename
        await asyncio.to_thread(build_pdf, image_paths, str(pdf_path))
        task.pdf_filename = pdf_filename
        task.status = "done"
        await task_mod.emit(task, {
            "type": "complete",
            "pdf_filename": pdf_filename,
            "pdf_url": f"/api/files/{task.task_id}/{pdf_filename}",
        })
    except Exception as e:
        task.status = "error"
        task.error = str(e)
        await task_mod.emit(task, {"type": "error", "error": str(e)})
    finally:
        await task_mod.emit_done(task)


class GenerateRetryRequest(BaseModel):
    package: str = "p01"
    task_id: str
    failed_indices: list[int]
    patient: dict
    indicators: dict
    derived: dict
    risks: dict
    brand: dict
    image_base_url: str
    image_api_key: str
    image_model: str = "gpt-image-2"
    image_size: str = "1024x1536"


@app.post("/api/generate/retry")
async def generate_retry(req: GenerateRetryRequest):
    """重试失败的页面"""
    task = task_mod.get_task(req.task_id)
    if not task:
        raise HTTPException(404, "任务不存在")

    asyncio.create_task(_retry_failed_pages(task, req))
    return {"ok": True, "task_id": req.task_id, "retry_count": len(req.failed_indices)}


async def _retry_failed_pages(task, req: GenerateRetryRequest):
    pkg = get_package(req.package)
    task.status = "retrying"
    parsed = {"patient": req.patient, "indicators": req.indicators}
    base_ctx = pkg.build_context(parsed, req.derived, req.risks, req.brand)
    done_count = 0
    pages = pkg.PAGES

    try:
        logo_path = _save_logo(req.brand)
        for idx in req.failed_indices:
            if idx >= len(pages):
                continue
            page = pages[idx]
            page_num = f"{idx + 1:02d}"

            await task_mod.emit(task, {
                "type": "page_retry_start",
                "index": idx,
                "page_num": page_num,
                "title": page["title"],
            })

            try:
                ctx = {**base_ctx, "PAGE_NUM": page_num}
                prompt = pkg.render_prompt(idx, ctx)
                img_bytes = await asyncio.to_thread(
                    generate_image,
                    req.image_base_url,
                    req.image_api_key,
                    prompt,
                    req.image_model,
                    req.image_size,
                )
            except ImageGenError as e:
                err_str = str(e)
                if "content_policy_violation" in err_str or "content_filter" in err_str:
                    print(f"[_retry_failed_pages] content_policy_violation，第 {idx} 页改用简化 prompt 重试")
                    try:
                        simple_prompt = _make_safe_prompt(req.package, idx, ctx)
                        img_bytes = await asyncio.to_thread(
                            generate_image,
                            req.image_base_url,
                            req.image_api_key,
                            simple_prompt,
                            req.image_model,
                            req.image_size,
                        )
                    except ImageGenError as e2:
                        await task_mod.emit(task, {
                            "type": "page_error",
                            "index": idx,
                            "error": f"简化重试也失败: {str(e2)}",
                        })
                        continue
                else:
                    await task_mod.emit(task, {
                        "type": "page_error",
                        "index": idx,
                        "error": err_str,
                    })
                    continue

            out_path = task.output_dir / page["filename"]
            out_path.write_bytes(img_bytes)
            if logo_path:
                _composite_logo(str(out_path), logo_path)

            for p in task.pages:
                if p["index"] == idx:
                    p["status"] = "done"
                    p["filename"] = page["filename"]
                    p["url"] = f"/api/files/{task.task_id}/{page['filename']}"
                    break

            await task_mod.emit(task, {
                "type": "page_done",
                "index": idx,
                "page_num": page_num,
                "title": page["title"],
                "filename": page["filename"],
                "url": f"/api/files/{task.task_id}/{page['filename']}",
            })
            done_count += 1

        # Build PDF with ALL pages (done + error placeholders) to get a complete 10-page PDF
        all_pages = task.pages if task.pages else []
        if all_pages:
            image_paths = []
            for idx, p in enumerate(all_pages):
                page_file = pages[idx]["filename"]
                img_path = task.output_dir / page_file
                if img_path.exists():
                    image_paths.append(str(img_path))
                elif p.get("status") == "error":
                    # Use placeholder for failed pages
                    ph = task.output_dir / page_file
                    _write_placeholder(ph)
                    image_paths.append(str(ph))
            pdf_path = task.output_dir / task.pdf_filename
            await asyncio.to_thread(build_pdf, image_paths, str(pdf_path))
            task.status = "done"
            await task_mod.emit(task, {
                "type": "complete",
                "pdf_filename": task.pdf_filename,
                "pdf_url": f"/api/files/{task.task_id}/{task.pdf_filename}",
            })
        else:
            task.status = "partial"
    except Exception as e:
        task.status = "error"
        task.error = str(e)
        await task_mod.emit(task, {"type": "error", "error": str(e)})
    finally:
        await task_mod.emit_done(task)


@app.get("/api/logos/{filename}")
async def get_logo(filename: str):
    """Serve saved logo files"""
    if ".." in filename or "/" in filename or "\\" in filename:
        raise HTTPException(404, "Invalid filename")
    logo_path = OUTPUT_ROOT.parent / "logos" / filename
    if not logo_path.exists():
        raise HTTPException(404, "Logo file not found")
    return FileResponse(str(logo_path), media_type="image/png")


@app.get("/api/generate/stream/{task_id}")
async def generate_stream(task_id: str):
    task = task_mod.get_task(task_id)
    if not task:
        raise HTTPException(404, "任务不存在")

    async def event_gen():
        while True:
            event = await task.queue.get()
            if event is None:
                yield "event: end\ndata: {}\n\n"
                break
            yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"

    return StreamingResponse(event_gen(), media_type="text/event-stream", headers={
        "Cache-Control": "no-cache",
        "X-Accel-Buffering": "no",
    })


@app.get("/api/files/{task_id}/{filename}")
async def get_file(task_id: str, filename: str):
    task = task_mod.get_task(task_id)
    if not task:
        raise HTTPException(404, "任务不存在")
    file_path = task.output_dir / filename
    if not file_path.exists() or ".." in filename or "/" in filename or "\\" in filename:
        raise HTTPException(404, "文件不存在")
    media = "application/pdf" if filename.endswith(".pdf") else "image/png"
    return FileResponse(str(file_path), media_type=media, filename=filename)
