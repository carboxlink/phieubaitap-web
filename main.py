import json
import logging
import secrets
from pathlib import Path

from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.exc import IntegrityError
from starlette.middleware.sessions import SessionMiddleware
from sqladmin import Admin, ModelView

from config import settings
import db_router
from database import engine, SessionLocal, init_db, User, Worksheet, Transaction
from ai_engine.schemas import WorksheetSchema
from ai_engine.generator import (
    get_language_curriculum_tree, detect_language_label,
    create_worksheet_ai, mix_worksheet_from_library,
    get_available_units_tree,
)
from auth.admin_auth import AdminAuth
from auth.google_oauth import router as auth_router, get_current_user
from billing.sepay_webhook import router as billing_router
from analytics.ads import router as ads_router, ads_context

_WS_ID_ALPHABET = "23456789abcdefghjkmnpqrstuvwxyz"

init_db()
if not db_router.shards_ready():
    logging.getLogger("startup").critical(
        "KHÔNG TÌM THẤY KHO ĐỀ trong %s. Khôi phục từ databases/backups/ hoặc chạy "
        "python scripts/shard_databases.py --force-rebuild-from-json", db_router.DATABASES_DIR
    )

app = FastAPI(title=settings.APP_NAME)
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    same_site="lax",
    https_only=not settings.is_local_dev,
    max_age=14 * 24 * 3600,
)
app.mount("/print_engine", StaticFiles(directory="print_engine"), name="print_engine")
templates = Jinja2Templates(directory="print_engine")

app.include_router(auth_router)
app.include_router(billing_router)
app.include_router(ads_router)

admin = Admin(
    app,
    engine,
    title="Quản Trị PhieuBaiTap.net",
    authentication_backend=AdminAuth(secret_key=settings.SECRET_KEY),
)


class UserAdmin(ModelView, model=User):
    column_list = [
        User.id, User.email, User.full_name, User.credits,
        User.is_vip, User.vip_expires_at, User.custom_header_title, User.total_spent_vnd, User.created_at,
    ]
    can_export = True


class WorksheetAdmin(ModelView, model=Worksheet):
    column_list = [
        Worksheet.id, Worksheet.user_email, Worksheet.title,
        Worksheet.book_series, Worksheet.grade, Worksheet.qr_scan_count, Worksheet.created_at,
    ]
    can_export = True


class TransactionAdmin(ModelView, model=Transaction):
    column_list = [
        Transaction.transaction_code, Transaction.user_email,
        Transaction.amount_vnd, Transaction.plan_type, Transaction.status, Transaction.created_at,
    ]
    can_export = True


admin.add_view(UserAdmin)
admin.add_view(WorksheetAdmin)
admin.add_view(TransactionAdmin)


def _new_worksheet_id() -> str:
    return "".join(secrets.choice(_WS_ID_ALPHABET) for _ in range(8))


def _insert_worksheet_with_retry(db, **kwargs) -> str:
    """Lưu phiếu với mã 8 ký tự (~852 tỷ tổ hợp) và tự thử lại nếu đụng khóa chính."""
    for _ in range(8):
        wid = _new_worksheet_id()
        try:
            with db.begin_nested():
                db.add(Worksheet(id=wid, **kwargs))
                db.flush()
            return wid
        except IntegrityError:
            continue
    raise RuntimeError("Không thể sinh mã phiếu duy nhất sau 8 lần thử.")


def detect_speech_lang(book_series: str) -> str:
    b = (book_series or "").lower()
    if "trung" in b or "hsk" in b or "hán" in b:
        return "zh-CN"
    if "nhật" in b or "minna" in b or "jlpt" in b:
        return "ja-JP"
    if "hàn" in b or "topik" in b:
        return "ko-KR"
    if "tiếng việt" in b:
        return "vi-VN"
    if "pháp" in b:
        return "fr-FR"
    return "en-US"


def load_mock_worksheet() -> WorksheetSchema:
    return WorksheetSchema(**json.loads(Path("data/mock_worksheet.json").read_text(encoding="utf-8")))


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(status_code=204)


@app.get("/", response_class=HTMLResponse)
def preview_a4_worksheet(request: Request, wid: str = None, utm_source: str = None):
    if utm_source and "utm_source" not in request.session:
        request.session["utm_source"] = utm_source[:100]
    user = get_current_user(request)
    short_id = "8f2a9"
    worksheet_data = None
    if wid:
        db = SessionLocal()
        try:
            row = db.query(Worksheet).filter(Worksheet.id == wid).first()
            if row:
                short_id = row.id
                worksheet_data = WorksheetSchema(**json.loads(row.worksheet_json))
        finally:
            db.close()
    if not worksheet_data:
        worksheet_data = load_mock_worksheet()

    custom_header = user.custom_header_title if (user and user.is_vip and user.custom_header_title) else None
    custom_footer = user.custom_footer_contact if (user and user.is_vip and user.custom_footer_contact) else None

    units_tree = get_language_curriculum_tree()
    flat_tree = get_available_units_tree()
    pool_keys = db_router.list_pool_keys()

    return templates.TemplateResponse(
        request=request,
        name="base_a4.html",
        context={
            "user": user,
            "worksheet": worksheet_data,
            "brand_display": settings.BRAND_DISPLAY,
            "short_id": short_id,
            "qr_url": settings.get_short_qr_url(short_id),
            "custom_header": custom_header,
            "custom_footer": custom_footer,
            "lang_tree_json": json.dumps(units_tree, ensure_ascii=False),
            "current_lang": detect_language_label(worksheet_data.book_series),
            "speech_lang": detect_speech_lang(worksheet_data.book_series),
            "qr_text": settings.get_short_qr_url(short_id),
            "style": request.query_params.get("style", "standard"),
            "units_tree_json": json.dumps(flat_tree, ensure_ascii=False),
            "pool_keys_json": json.dumps(pool_keys, ensure_ascii=False),
            **ads_context(user, worksheet_data.book_series),
        },
    )


@app.post("/generate")
def generate_new_worksheet(
    request: Request,
    book: str = Form(...),
    grade: int = Form(...),
    unit_name: str = Form(...),
    mode: str = Form("library"),
    style: str = Form("standard"),
    custom_prompt: str = Form(""),
):
    user = get_current_user(request)

    if mode == "library":
        res = mix_worksheet_from_library(book, grade, unit_name)
        ws_obj: WorksheetSchema = res["worksheet"]
        owner_email = user.email if user else "free_guest@phieubaitap.net"

        db = SessionLocal()
        try:
            short_id = _insert_worksheet_with_retry(
                db,
                user_email=owner_email,
                title=ws_obj.worksheet_title,
                book_series=book,
                grade=grade,
                unit_name=unit_name,
                worksheet_json=ws_obj.model_dump_json(),
                ai_cost_vnd=0.0,
            )
            db.commit()
        finally:
            db.close()
        return RedirectResponse(url=f"/?wid={short_id}&style={style}", status_code=303)

    if not user:
        return RedirectResponse(url="/login", status_code=303)
    if (user.credits or 0) <= 0:
        return RedirectResponse(url="/pricing?reason=out_of_credits", status_code=303)

    res = create_worksheet_ai(book, grade, unit_name, custom_prompt=custom_prompt)
    ws_obj: WorksheetSchema = res["worksheet"]

    db = SessionLocal()
    try:
        deducted = db.query(User).filter(
            User.email == user.email,
            User.credits > 0,
        ).update(
            {
                User.credits: User.credits - 1,
                User.total_worksheets_created: User.total_worksheets_created + 1,
            },
            synchronize_session=False,
        )
        if deducted != 1:
            db.rollback()
            return RedirectResponse(url="/pricing?reason=out_of_credits", status_code=303)

        short_id = _insert_worksheet_with_retry(
            db,
            user_email=user.email,
            title=ws_obj.worksheet_title,
            book_series=book,
            grade=grade,
            unit_name=unit_name,
            worksheet_json=ws_obj.model_dump_json(),
            prompt_tokens=res.get("prompt_tokens", 0),
            completion_tokens=res.get("completion_tokens", 0),
            ai_cost_vnd=res["ai_cost_vnd"],
            generation_time_ms=res.get("generation_time_ms", 0),
        )
        db.commit()
    finally:
        db.close()
    return RedirectResponse(url=f"/?wid={short_id}&style={style}", status_code=303)


@app.get("/q/{short_id}", response_class=HTMLResponse)
def qr_audio_landing_page(request: Request, short_id: str):
    """Trang phụ huynh quét QR trên phiếu: nghe phát âm + xem đáp án (+ quảng cáo, Ngăn 6)."""
    db = SessionLocal()
    try:
        row = db.query(Worksheet).filter(Worksheet.id == short_id).first()
        if row:
            row.qr_scan_count = int(row.qr_scan_count or 0) + 1
            ws = WorksheetSchema(**json.loads(row.worksheet_json))
            db.commit()
        else:
            ws = load_mock_worksheet()
    finally:
        db.close()

    letters = ["A", "B", "C", "D"]
    right = {
        r.right_column_match.split(".", 1)[0].strip(): r.right_column_match.split(".", 1)[-1].strip()
        for r in ws.matching_section
    }
    dialogues = [(p.left_column_word, right.get(p.correct_match_letter, "")) for p in ws.matching_section]
    return templates.TemplateResponse(request=request, name="qr_landing.html", context={
        "ws": ws,
        "dialogues": [d for d in dialogues if d[1]],
        "speech_lang": detect_speech_lang(ws.book_series),
        "brand_display": settings.BRAND_DISPLAY,
        "match_ans": " | ".join(f"{p.id}-{p.correct_match_letter}" for p in ws.matching_section),
        "mcq_ans": " | ".join(f"{q.id}:{letters[q.correct_option_index]}" for q in ws.mcq_section),
        "fill_ans": " | ".join(f"{f.id}: {f.correct_word}" for f in ws.fill_blank_section.questions),
        **ads_context(get_current_user(request), ws.book_series),
    })


if __name__ == "__main__":
    import os
    import uvicorn

    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    reload_flag = os.getenv("RELOAD", "true").lower() == "true"
    uvicorn.run("main:app", host=host, port=port, reload=reload_flag)
