import json
import secrets
from typing import Optional, Tuple

from sqlalchemy.exc import IntegrityError

from core.config import BASE_DIR
from core.database import SavedWorksheet, SessionLocal, UserSessionLocal, Worksheet
from ai_engine.schemas import WorksheetSchema

_WS_ID_ALPHABET = "23456789abcdefghjkmnpqrstuvwxyz"
_EPHEMERAL_WORKSHEETS: dict[str, WorksheetSchema] = {}


def detect_speech_lang(book_series: str) -> str:
    b = (book_series or "").lower()
    if any(k in b for k in ("tiếng việt", "trạng nguyên", "tiền tiểu học", "hành trang", "toán", "khoa học tự nhiên", "khtn")):
        return "vi-VN"
    if "trung" in b or "hsk" in b or "hán" in b:
        return "zh-CN"
    if "nhật" in b or "minna" in b or "jlpt" in b or "jft" in b:
        return "ja-JP"
    if "tiếng hàn" in b or "topik" in b:
        return "ko-KR"
    return "en-US"


def load_mock_worksheet() -> WorksheetSchema:
    raw = (BASE_DIR / "data" / "mock_worksheet.json").read_text(encoding="utf-8")
    return WorksheetSchema(**json.loads(raw))


def get_worksheet_by_id(wid: str) -> Tuple[str, Optional[WorksheetSchema]]:
    if wid == "8f2a9":
        return "8f2a9", load_mock_worksheet()
    if wid in _EPHEMERAL_WORKSHEETS:
        return wid, _EPHEMERAL_WORKSHEETS[wid]
    if wid and wid.startswith("cab_"):
        udb = UserSessionLocal()
        try:
            saved = udb.query(SavedWorksheet).filter(SavedWorksheet.worksheet_id == wid).order_by(SavedWorksheet.id.desc()).first()
            if saved and saved.worksheet_json:
                ws = WorksheetSchema(**json.loads(saved.worksheet_json))
                if saved.title:
                    ws.worksheet_title = saved.title
                return saved.worksheet_id, ws
        finally:
            udb.close()
    db = SessionLocal()
    try:
        row = db.query(Worksheet).filter(Worksheet.id == wid).first()
        if row:
            return row.id, WorksheetSchema(**json.loads(row.worksheet_json))
    finally:
        db.close()

    udb = UserSessionLocal()
    try:
        saved = udb.query(SavedWorksheet).filter(SavedWorksheet.worksheet_id == wid).order_by(SavedWorksheet.id.desc()).first()
        if saved and saved.worksheet_json:
            ws = WorksheetSchema(**json.loads(saved.worksheet_json))
            if saved.title:
                ws.worksheet_title = saved.title
            return saved.worksheet_id, ws
    finally:
        udb.close()
    return "8f2a9", None


def load_worksheet_for_qr(short_id: str) -> WorksheetSchema:
    if short_id in _EPHEMERAL_WORKSHEETS:
        return _EPHEMERAL_WORKSHEETS[short_id]
    db = SessionLocal()
    try:
        row = db.query(Worksheet).filter(Worksheet.id == short_id).first()
        if row:
            row.qr_scan_count = int(row.qr_scan_count or 0) + 1
            ws = WorksheetSchema(**json.loads(row.worksheet_json))
            db.commit()
            return ws
    finally:
        db.close()
    _, ws = get_worksheet_by_id(short_id)
    return ws if ws is not None else load_mock_worksheet()


def _insert_worksheet_with_retry(db, **kwargs) -> str:
    """Lưu phiếu với mã 8 ký tự (~852 tỷ tổ hợp) và tự thử lại nếu đụng khóa chính."""
    for _ in range(8):
        wid = "".join(secrets.choice(_WS_ID_ALPHABET) for _ in range(8))
        try:
            with db.begin_nested():
                db.add(Worksheet(id=wid, **kwargs))
                db.flush()
            return wid
        except IntegrityError:
            continue
    raise RuntimeError("Không thể sinh mã phiếu duy nhất sau 8 lần thử.")


def save_library_worksheet(owner_email: str, book: str, grade: int, unit_name: str, ws_obj: WorksheetSchema) -> str:
    """Giữ đề tạm trong RAM cho phiên render; không ghi DB và không lưu email."""
    short_id = "".join(secrets.choice(_WS_ID_ALPHABET) for _ in range(8))
    _EPHEMERAL_WORKSHEETS[short_id] = ws_obj
    if len(_EPHEMERAL_WORKSHEETS) > 100:
        oldest = next(iter(_EPHEMERAL_WORKSHEETS))
        _EPHEMERAL_WORKSHEETS.pop(oldest, None)
    return short_id



