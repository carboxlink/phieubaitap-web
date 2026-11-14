"""
NGĂN 6 — QUẢNG CÁO (AdSense + Quảng cáo nhà / Affiliate)
=========================================================
Một hàm render duy nhất cho mọi trang: `ad_slot(key, variant)` trả về HTML an toàn.

- ADSENSE_CLIENT + ADSENSE_SLOTS có giá trị  -> thẻ <ins class="adsbygoogle"> thật.
- Chưa có AdSense                             -> "quảng cáo nhà" từ analytics/house_ads.json
                                                 (link affiliate Shopee, sách, nâng VIP...),
                                                 đếm lượt nhấp qua /go/{id}.
- VIP / ADS_ENABLED=False                     -> không render gì.

Nguyên tắc an toàn (chính sách AdSense + Better Ads Standards):
  * Mọi ô quảng cáo có nhãn "Quảng cáo" và class no-print -> KHÔNG BAO GIỜ in ra giấy.
  * Không đặt sát nút "Tạo đề" / "In" (tránh nhấp nhầm -> bị khóa tài khoản).
  * Ô quảng cáo giữ sẵn chiều cao tối thiểu để trang không bị nhảy (CLS).
"""
import json
import logging
import random
import threading
from pathlib import Path
from typing import Dict, List, Optional

from fastapi import APIRouter
from fastapi.responses import PlainTextResponse, RedirectResponse, Response
from markupsafe import Markup, escape

from config import settings

log = logging.getLogger("ads")
router = APIRouter()

HOUSE_ADS_FILE = Path(__file__).resolve().parent / "house_ads.json"
_cache_lock = threading.Lock()
_house_cache: Dict[str, object] = {"mtime": None, "ads": []}


def _slot_ids() -> Dict[str, str]:
    """ADSENSE_SLOTS="home_top:111,side:333" -> {"home_top": "111", "side": "333"}"""
    pairs = (p.split(":", 1) for p in settings.ADSENSE_SLOTS.split(",") if ":" in p)
    return {k.strip(): v.strip() for k, v in pairs if k.strip() and v.strip()}


def load_house_ads() -> List[dict]:
    """Đọc house_ads.json (cache theo mtime: sửa file là có hiệu lực, không cần khởi động lại)."""
    if not HOUSE_ADS_FILE.exists():
        return []
    mtime = HOUSE_ADS_FILE.stat().st_mtime_ns
    with _cache_lock:
        if _house_cache["mtime"] != mtime:
            try:
                data = json.loads(HOUSE_ADS_FILE.read_text(encoding="utf-8"))
                _house_cache["ads"] = [a for a in data.get("ads", []) if a.get("active", True) and a.get("id")]
            except (ValueError, OSError) as exc:
                log.error("house_ads.json lỗi định dạng: %s", exc)
                _house_cache["ads"] = []
            _house_cache["mtime"] = mtime
        return list(_house_cache["ads"])  # type: ignore[arg-type]


def _lang_code(book_series: str) -> str:
    b = (book_series or "").lower()
    if any(k in b for k in ("hsk", "trung", "hán")):
        return "zh"
    if any(k in b for k in ("minna", "nhật", "jlpt")):
        return "ja"
    if any(k in b for k in ("topik", "hàn")):
        return "ko"
    if "tiếng việt" in b:
        return "vi"
    return "en"


class AdRenderer:
    """Gắn vào context Jinja: {{ ad_slot('home_top') }} / {{ ad_head }}. Một trang không lặp lại cùng 1 quảng cáo nhà."""

    def __init__(self, user=None, book_series: str = "") -> None:
        self.enabled = settings.ADS_ENABLED and not (user is not None and getattr(user, "is_vip", False))
        self.lang = _lang_code(book_series)
        self.slots = _slot_ids()
        self.client = settings.ADSENSE_CLIENT.strip()
        self._used: set = set()

    @property
    def head(self) -> Markup:
        if not (self.enabled and self.client):
            return Markup("")
        return Markup('<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js'
                      f'?client={escape(self.client)}" crossorigin="anonymous"></script>')

    def _pick_house(self, key: str) -> Optional[dict]:
        pool = [a for a in load_house_ads()
                if a["id"] not in self._used
                and key in a.get("slots", [key])
                and self.lang in a.get("langs", [self.lang])]
        if not pool:
            return None
        ad = random.choices(pool, weights=[max(1, int(a.get("weight", 1))) for a in pool])[0]
        self._used.add(ad["id"])
        return ad

    def __call__(self, key: str, variant: str = "banner") -> Markup:
        if not self.enabled:
            return Markup("")
        inner = ""
        if self.client and self.slots.get(key):
            test = ' data-adtest="on"' if settings.ADS_TEST_MODE else ""
            # Banner -> chỉ quảng cáo NGANG (thấp, ~90-100px) để trên điện thoại tổng diện tích
            # quảng cáo không vượt 30% trang; cột bên -> quảng cáo DỌC 160x600.
            ad_format = "vertical" if variant == "side" else "horizontal"
            inner = (f'<ins class="adsbygoogle" style="display:block" data-ad-client="{escape(self.client)}" '
                     f'data-ad-slot="{escape(self.slots[key])}" data-ad-format="{ad_format}" '
                     f'data-full-width-responsive="true"{test}></ins>'
                     '<script>(adsbygoogle = window.adsbygoogle || []).push({});</script>')
        else:
            ad = self._pick_house(key)
            if ad is None:
                return Markup("")
            icon = f'<span class="adx-icon" aria-hidden="true">{escape(ad.get("icon", ""))}</span>' if ad.get("icon") else ""
            inner = (f'<a class="adx-house" href="/go/{escape(ad["id"])}" target="_blank" '
                     f'rel="sponsored nofollow noopener">{icon}'
                     f'<span class="adx-text"><b class="adx-title">{escape(ad.get("title", ""))}</b>'
                     f'<span class="adx-desc">{escape(ad.get("desc", ""))}</span></span>'
                     f'<span class="adx-cta">{escape(ad.get("cta", "Xem ngay"))}</span></a>')
        return Markup(
            f'<aside class="adx-slot adx-{escape(variant)} no-print no-print-ad" data-ad-key="{escape(key)}" '
            f'aria-label="Quảng cáo"><div class="adx-label">Quảng cáo</div>{inner}'
            '<a class="adx-remove" href="/pricing">Tắt quảng cáo – Nâng VIP</a></aside>')


def ads_context(user=None, book_series: str = "") -> dict:
    """Context chuẩn cho mọi template: {"ad_slot": callable, "ad_head": Markup}."""
    renderer = AdRenderer(user, book_series)
    return {"ad_slot": renderer, "ad_head": renderer.head}


# --------------------------------------------------------------------------- routes
@router.get("/ads.txt", include_in_schema=False)
def ads_txt():
    """Bắt buộc với AdSense: xác nhận website được phép bán quảng cáo cho publisher này."""
    client = settings.ADSENSE_CLIENT.strip()
    if not client.startswith("ca-pub-"):
        return Response(status_code=404)
    return PlainTextResponse(f"google.com, {client[3:]}, DIRECT, f08c47fec0942fa0\n")


@router.get("/go/{ad_id}", include_in_schema=False)
def house_ad_click(ad_id: str):
    """Đếm lượt nhấp quảng cáo nhà rồi chuyển hướng. Chỉ tới URL có trong house_ads.json (chống open-redirect)."""
    ad = next((a for a in load_house_ads() if a["id"] == ad_id), None)
    if ad is None or not ad.get("url"):
        return RedirectResponse(url="/", status_code=302)
    try:
        from database import SessionLocal, SiteSetting
        db = SessionLocal()
        try:
            key = f"adclick:{ad_id}"
            row = db.get(SiteSetting, key)
            if row is None:
                db.add(SiteSetting(key=key, value="1"))
            else:
                row.value = str(int(row.value or 0) + 1)
            db.commit()
        finally:
            db.close()
    except Exception as exc:  # đếm lỗi không được chặn người dùng
        log.warning("Không ghi được lượt nhấp %s: %s", ad_id, exc)
    return RedirectResponse(url=ad["url"], status_code=302)
