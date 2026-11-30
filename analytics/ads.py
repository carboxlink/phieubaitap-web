"""
NGĂN 6 — DỊCH VỤ QUẢNG CÁO THÔNG MINH (AdSense Lazy-Load + House Ads / Affiliate)
"""
import json
import logging
import random
import threading
from pathlib import Path
from typing import Dict, List, Optional

from markupsafe import Markup, escape

from analytics.models import DEFAULT_HOUSE_CAMPAIGNS, AdCampaign
from core.config import settings
from core.database import SiteSetting, UserSessionLocal

log = logging.getLogger("ads")

HOUSE_ADS_FILE = Path(__file__).resolve().parent / "house_ads.json"
_cache_lock = threading.Lock()
_house_cache: Dict[str, object] = {"mtime": None, "ads": []}
ALL_POSITIONS = ("sidebar_right", "print_modal", "in_feed", "header_banner")


def _slot_ids() -> Dict[str, str]:
    pairs = (p.split(":", 1) for p in settings.ADSENSE_SLOTS.split(",") if ":" in p)
    return {k.strip(): v.strip() for k, v in pairs if k.strip() and v.strip()}


def load_house_ads() -> List[dict]:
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
    if any(k in b for k in ("tiếng việt", "tiền tiểu học", "hành trang", "toán", "khoa học tự nhiên", "khtn")):
        return "vi"
    return "en"


def _match_target_score(target: Optional[str], book_series: str, grade: Optional[int]) -> int:
    t = (target or "all").strip().lower()
    if not t or t in ("all", "*"):
        return 1
    tokens = {x.strip() for x in t.replace(";", ",").split(",") if x.strip()}
    haystack = f"{book_series or ''} {_lang_code(book_series)}".lower()
    if grade is not None and (f"grade_{grade}" in tokens or str(grade) in tokens):
        return 100
    if any(tok in haystack for tok in tokens):
        return 100
    return -1


def _serialize_campaign(c: AdCampaign, env_slot_id: str = "") -> dict:
    click_url = f"/go/campaign/{c.id}" if c.id else (c.target_url or "/donate")
    return {
        "id": c.id,
        "title": c.title,
        "slot_position": c.slot_position,
        "ad_type": c.ad_type,
        "image_url": c.image_url or "",
        "target_url": c.target_url or "/donate",
        "click_url": click_url,
        "adsense_slot_id": (c.adsense_slot_id or env_slot_id or "").strip(),
        "description": c.description or "",
        "cta_text": c.cta_text or "Xem chi tiết",
    }


def _ad_matches_grade_and_audience(ad: dict, grade: Optional[int], exclude_adult: bool) -> bool:
    if exclude_adult and ad.get("audience") == "adult":
        return False
    if grade is not None:
        if ad.get("min_grade") is not None and grade < int(ad["min_grade"]):
            return False
        if ad.get("max_grade") is not None and grade > int(ad["max_grade"]):
            return False
    return True


def _pick_house_for_smart_slot(pos: str, lang: str, used: set, grade: Optional[int] = None, exclude_adult: bool = False) -> Optional[dict]:
    ads = [a for a in load_house_ads() if _ad_matches_grade_and_audience(a, grade, exclude_adult)]
    pool = [
        a for a in ads
        if a["id"] not in used
        and (not a.get("slots") or pos in a.get("slots", []))
        and (not a.get("langs") or lang in a.get("langs", []))
    ]
    if not pool:
        pool = [a for a in ads if a["id"] not in used and (not a.get("langs") or lang in a.get("langs", []))]
    if not pool:
        return None
    chosen = random.choices(pool, weights=[max(1, int(a.get("weight", 1))) for a in pool])[0]
    used.add(chosen["id"])
    url = str(chosen.get("url") or "/donate").strip()
    click_url = url if url.startswith("/") else f"/go/{chosen['id']}"
    icon = f"{chosen.get('icon', '').strip()} " if chosen.get("icon") else ""
    return {
        "id": chosen["id"],
        "title": f"{icon}{chosen.get('title', '')}".strip(),
        "slot_position": pos,
        "ad_type": "affiliate_banner",
        "image_url": str(chosen.get("image_url") or ""),
        "target_url": url,
        "click_url": click_url,
        "adsense_slot_id": "",
        "description": str(chosen.get("desc") or chosen.get("description") or ""),
        "cta_text": str(chosen.get("cta") or chosen.get("cta_text") or "Xem ngay"),
        "position": pos,
        "prefer_adsense": False,
    }


def get_smart_ads_map(book_series: str = "", grade: Optional[int] = None, exclude_adult: bool = False) -> Dict[str, dict]:
    lang = _lang_code(book_series)
    used: set = set()
    house_out: Dict[str, dict] = {}
    for pos in ALL_POSITIONS:
        picked = _pick_house_for_smart_slot(pos, lang, used, grade=grade, exclude_adult=exclude_adult)
        if not picked and used:
            picked = _pick_house_for_smart_slot(pos, lang, set(), grade=grade, exclude_adult=exclude_adult)
        if picked:
            house_out[pos] = picked
    if house_out:
        return house_out

    env_slots = _slot_ids()
    db = UserSessionLocal()
    try:
        rows = (
            db.query(AdCampaign)
            .filter(AdCampaign.is_active.is_(True))
            .order_by(AdCampaign.priority.desc(), AdCampaign.id.asc())
            .all()
        )
        eligible: List[tuple[int, AdCampaign]] = []
        for r in rows:
            if r.ad_type == "vip_promo":
                continue
            sc = _match_target_score(r.target_subject_or_grade, book_series, grade)
            if sc > 0:
                eligible.append((sc * 1000 + int(r.priority or 0), r))
        eligible.sort(key=lambda x: x[0], reverse=True)

        house_pool = [r for _, r in eligible if r.ad_type == "affiliate_banner"]
        aff_default = next(iter(house_pool), None)

        out: Dict[str, dict] = {}
        for pos in ALL_POSITIONS:
            direct = next((r for _, r in eligible if r.slot_position == pos), None)
            preferred_house = aff_default
            house_row = (
                direct
                if (direct and direct.ad_type == "affiliate_banner")
                else preferred_house
            )
            if house_row is None:
                raw_def = DEFAULT_HOUSE_CAMPAIGNS[0 if pos in ("print_modal", "header_banner") else 1]
                fallback_dict = {**raw_def, "id": 0, "click_url": raw_def["target_url"]}
            else:
                fallback_dict = _serialize_campaign(house_row, env_slots.get(pos, ""))

            slot_id = (direct.adsense_slot_id if (direct and direct.adsense_slot_id) else env_slots.get(pos, "")) or ""
            use_adsense = bool(
                settings.is_adsense_active
                and ((direct and direct.ad_type == "adsense") or (not direct and slot_id))
            )
            out[pos] = {
                **fallback_dict,
                "position": pos,
                "adsense_slot_id": slot_id.strip(),
                "prefer_adsense": use_adsense,
            }
        return out
    except Exception as exc:
        log.warning("Không đọc được bảng ad_campaigns, dùng fallback mặc định: %s", exc)
        return {
            pos: {
                **DEFAULT_HOUSE_CAMPAIGNS[1],
                "id": 0,
                "position": pos,
                "click_url": DEFAULT_HOUSE_CAMPAIGNS[1]["target_url"],
                "adsense_slot_id": "",
                "prefer_adsense": False,
            }
            for pos in ALL_POSITIONS
        }
    finally:
        db.close()


class AdRenderer:
    def __init__(self, user=None, book_series: str = "", force_vip: Optional[bool] = None) -> None:
        self.enabled, self.lang = settings.ADS_ENABLED, _lang_code(book_series)
    @property
    def head(self) -> Markup: return Markup("")
    def __call__(self, key: str, variant: str = "banner") -> Markup: return Markup("")


def get_rail_ads(book_series: str = "", grade: Optional[int] = None, exclude_adult: bool = False) -> List[dict]:
    lang = _lang_code(book_series)
    out: List[dict] = []
    for a in load_house_ads():
        if a["id"] == "support-project" or str(a.get("url") or "").strip() == "/donate": continue
        if a.get("langs") and lang not in a.get("langs", []): continue
        if exclude_adult and a.get("audience") == "adult": continue
        if grade is not None and ((a.get("max_grade") is not None and int(grade) > int(a["max_grade"])) or (a.get("min_grade") is not None and int(grade) < int(a["min_grade"]))): continue
        icon = f"{a.get('icon', '').strip()} " if a.get("icon") else ""
        out.append({"id": a["id"], "title": f"{icon}{a.get('title', '')}".strip(), "description": str(a.get("desc") or a.get("description") or ""), "cta_text": str(a.get("cta") or "Xem ngay"), "click_url": f"/go/{a['id']}", "audience": str(a.get("audience") or "edu")})
    return out


def ads_context(
    user=None,
    book_series: str = "",
    grade: Optional[int] = None,
    force_vip: Optional[bool] = None,
    student_mode: bool = False,
) -> dict:
    renderer = AdRenderer(user, book_series, force_vip=False)
    if not settings.ADS_ENABLED or student_mode:
        return {"ad_slot": renderer, "ad_head": Markup(""), "ads_enabled": False, "adsense_enabled": False, "adsense_client_id": "", "ads_test_mode": False, "smart_ads": {}}
    return {
        "ad_slot": renderer, "ad_head": Markup(""), "ads_enabled": True, "adsense_enabled": False,
        "adsense_client_id": "", "ads_test_mode": settings.ADS_TEST_MODE,
        "smart_ads": get_smart_ads_map(book_series, grade, exclude_adult=student_mode),
        "rail_ads": [] if student_mode else get_rail_ads(book_series, grade, exclude_adult=False),
    }


def build_ads_txt() -> Optional[str]:
    client = settings.effective_adsense_client
    if not client.startswith("ca-pub-"):
        return None
    return f"google.com, {client[3:]}, DIRECT, f08c47fec0942fa0\n"


def _is_safe_redirect_target(url: str) -> bool:
    u = (url or "").strip()
    return u.startswith("/") or u.startswith("https://") or u.startswith("http://")


def resolve_and_record_campaign_click(campaign_id: int) -> Optional[str]:
    db = UserSessionLocal()
    try:
        camp = db.get(AdCampaign, campaign_id)
        if camp is None or not camp.is_active or not _is_safe_redirect_target(camp.target_url or ""):
            return None
        camp.click_count = int(camp.click_count or 0) + 1
        db.commit()
        return str(camp.target_url).strip()
    except Exception as exc:
        db.rollback()
        log.warning("Không ghi nhận được click campaign #%s: %s", campaign_id, exc)
        return None
    finally:
        db.close()


def resolve_and_record_ad_click(ad_id: str) -> Optional[str]:
    ad = next((a for a in load_house_ads() if a["id"] == ad_id), None)
    if ad is None or not _is_safe_redirect_target(str(ad.get("url") or "")):
        return None
    try:
        db = UserSessionLocal()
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
    except Exception as exc:
        log.warning("Không ghi được lượt nhấp %s: %s", ad_id, exc)
    return str(ad["url"])
