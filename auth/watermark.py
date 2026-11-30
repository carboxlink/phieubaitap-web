"""Quản lý watermark A4; các tùy chọn hiện được mở miễn phí cho mọi người dùng."""
import json
import re
from typing import Optional

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from auth.dependencies import get_current_user_optional, is_local_dev_request
from core.config import settings
from core.user_db import User, UserSessionLocal

FREE_WATERMARK_TEXT = "PhieuBaiTap.net"
FREE_WATERMARK_SUBTEXT = "Hệ thống tạo phiếu bài tập tự động chuẩn A4"
FREE_WATERMARK_OPACITY = 0.08
FREE_WATERMARK_STYLE = "diagonal"
VALID_WATERMARK_STYLES = ("diagonal", "tiled", "footer_brand")

router = APIRouter(tags=["Watermark & VIP"])


class WatermarkSettingsPayload(BaseModel):
    watermark_enabled: bool = True
    watermark_text: str = FREE_WATERMARK_TEXT
    watermark_opacity: float = FREE_WATERMARK_OPACITY
    watermark_style: str = FREE_WATERMARK_STYLE


def clamp_opacity(value: object) -> float:
    try:
        num = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return FREE_WATERMARK_OPACITY
    return round(min(0.20, max(0.04, num)), 2)


def clean_style(value: Optional[str]) -> str:
    s = (value or "").strip().lower()
    return s if s in VALID_WATERMARK_STYLES else FREE_WATERMARK_STYLE


def clean_watermark_text(value: Optional[str], fallback: str = FREE_WATERMARK_TEXT) -> str:
    cleaned = re.sub(r"[\r\n\t\x00-\x1f\x7f]+", " ", str(value or "")).strip()
    cleaned = re.sub(r"\s{2,}", " ", cleaned)[:120]
    return cleaned if cleaned else fallback


def is_dev_mock_allowed(request: Request) -> bool:
    if not settings.dev_mock_auth_enabled:
        return False
    explicit_true = (settings.DEV_MOCK_AUTH or "").strip().lower() in ("true", "1", "yes", "on")
    return explicit_true or is_local_dev_request(request)


def resolve_effective_vip(request: Request, user: Optional[User]) -> tuple[bool, bool]:
    """Toàn bộ tính năng in và hình chìm đều miễn phí."""
    return True, False


def resolve_effective_watermark(request: Request, user: Optional[User]) -> dict:
    """Xác định cấu hình Watermark hợp lệ phía Server cho mỗi lần render trang A4."""
    wm_cfg = {
        "isVip": True,
        "enabled": False,
        "text": "",
        "subtext": "",
        "opacity": 0.0,
        "style": FREE_WATERMARK_STYLE,
    }

    return {
        "effective_is_vip": True,
        "dev_mock_auth_enabled": False,
        "wm_enabled": wm_cfg["enabled"],
        "wm_text": wm_cfg["text"],
        "wm_subtext": wm_cfg["subtext"],
        "wm_opacity": wm_cfg["opacity"],
        "wm_style": wm_cfg["style"],
        "wm_config": wm_cfg,
        "wm_config_json": json.dumps(wm_cfg, ensure_ascii=False),
    }


@router.post("/api/watermark/settings")
async def save_watermark_settings(
    payload: WatermarkSettingsPayload,
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    effective_is_vip, dev_allowed = resolve_effective_vip(request, current_user)
    if current_user is None:
        return JSONResponse(
            status_code=401,
            content={"ok": False, "detail": "Đăng nhập để lưu cấu hình dấu bản quyền."},
        )
    if not effective_is_vip:
        return JSONResponse(
            status_code=403,
            content={
                "ok": False,
                "detail": (
                    "Không thể lưu cấu hình dấu bản quyền lúc này. Vui lòng đăng nhập rồi thử lại."
                ),
            },
        )

    clean_data = {
        "watermark_enabled": bool(payload.watermark_enabled),
        "watermark_text": clean_watermark_text(payload.watermark_text),
        "watermark_opacity": clamp_opacity(payload.watermark_opacity),
        "watermark_style": clean_style(payload.watermark_style),
    }

    if current_user is not None:
        db = UserSessionLocal()
        try:
            db_user = db.get(User, current_user.id)
            if db_user is not None:
                db_user.watermark_enabled = clean_data["watermark_enabled"]
                db_user.watermark_text = clean_data["watermark_text"]
                db_user.watermark_opacity = clean_data["watermark_opacity"]
                db_user.watermark_style = clean_data["watermark_style"]
                db.commit()
        finally:
            db.close()

    if dev_allowed:
        request.session["dev_wm_prefs"] = clean_data

    return JSONResponse(
        content={
            "ok": True,
            "message": "Đã lưu cấu hình hình chìm (Watermark) làm mặc định!",
            "settings": clean_data,
        }
    )


@router.post("/auth/dev-toggle-vip")
async def dev_toggle_vip_mode():
    return JSONResponse(status_code=410, content={"ok": False, "detail": "Phân hạng VIP đã được gỡ bỏ."})

