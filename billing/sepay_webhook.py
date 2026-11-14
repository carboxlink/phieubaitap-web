import hmac
import logging
import re
import secrets
from datetime import datetime, timedelta
from urllib.parse import quote

from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from markupsafe import escape
from sqlalchemy.exc import IntegrityError

from config import settings
from database import SessionLocal, User, Transaction
from auth.google_oauth import get_current_user, is_local_dev_request

log = logging.getLogger("billing")
router = APIRouter()
_TX_ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"
_TX_REGEX = re.compile(r"\bPBT[A-Z0-9]{5,12}\b")

PLANS = {
    "TRIAL_15K": {"name": "Gói Trải Nghiệm (15 Đề)", "amount": settings.PRICE_PACK_TRIAL, "credits": 15, "is_vip": False, "days": 0},
    "TEACHER_49K": {"name": "Gói Giáo Viên VIP Tháng (100 Đề)", "amount": settings.PRICE_PACK_MONTHLY, "credits": 100, "is_vip": True, "days": 30},
    "CENTER_199K": {"name": "Gói Học Kỳ / Trung Tâm (500 Đề)", "amount": settings.PRICE_PACK_VIP, "credits": 500, "is_vip": True, "days": 180},
}


def _generate_tx_code() -> str:
    return "PBT" + "".join(secrets.choice(_TX_ALPHABET) for _ in range(8))


def _extract_webhook_secret(request: Request) -> str:
    auth_hdr = (request.headers.get("authorization") or "").strip()
    if auth_hdr:
        low = auth_hdr.lower()
        if low.startswith("apikey "):
            return auth_hdr[7:].strip()
        if low.startswith("bearer "):
            return auth_hdr[7:].strip()
        return auth_hdr
    return (
        request.headers.get("x-sepay-secret")
        or request.headers.get("x-webhook-secret")
        or ""
    ).strip()


def verify_sepay_webhook(request: Request) -> bool:
    """Xác thực khóa bí mật SePay bằng so sánh hằng thời gian (Fail-Closed nếu chưa cấu hình)."""
    expected = (settings.SEPAY_WEBHOOK_SECRET or "").strip()
    if not expected:
        log.error("Từ chối SePay webhook vì SEPAY_WEBHOOK_SECRET chưa được cấu hình trong .env")
        return False
    provided = _extract_webhook_secret(request)
    if not provided:
        return False
    return hmac.compare_digest(provided.encode("utf-8"), expected.encode("utf-8"))


@router.get("/pricing", response_class=HTMLResponse)
def pricing_page(request: Request, reason: str = None, tx: str = None):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    qr_html = ""
    if tx:
        db = SessionLocal()
        try:
            tx_row = db.query(Transaction).filter(
                Transaction.transaction_code == tx.strip().upper(),
                Transaction.user_email == user.email,
            ).first()
        finally:
            db.close()

        if tx_row:
            if tx_row.status == "COMPLETED":
                qr_html = (
                    '<div style="background:#ecfdf5; border:2px solid #10b981; border-radius:12px; padding:16px; '
                    'margin-bottom:20px; text-align:center; color:#065f46; font-weight:bold;">'
                    f'✅ Đơn {escape(tx_row.transaction_code)} đã thanh toán thành công! Số dư hiện tại: {int(user.credits or 0)} đề.</div>'
                )
            else:
                acc = quote(settings.BANK_ACCOUNT_NAME)
                code_esc = escape(tx_row.transaction_code)
                qr_url = (
                    f"https://img.vietqr.io/image/{quote(settings.BANK_CODE)}-{quote(settings.BANK_ACCOUNT_NO)}-compact2.png"
                    f"?amount={int(tx_row.amount_vnd)}&addInfo={quote(tx_row.transaction_code)}&accountName={acc}"
                )
                sim_btn = (
                    f'<form action="/billing/simulate-webhook/{code_esc}" method="post" style="margin-top:12px;">'
                    f'<button type="submit" style="background:#10b981; color:#fff; border:none; padding:10px 18px; '
                    f'border-radius:6px; font-weight:bold; cursor:pointer;">'
                    f'⚡ [Chỉ Localhost] Giả lập đã chuyển khoản {int(tx_row.amount_vnd):,}đ</button></form>'
                    if is_local_dev_request(request) else ""
                )
                qr_html = f"""
                <div style="background:#eff6ff; border:2px solid #2563eb; border-radius:12px; padding:18px; margin-bottom:20px; text-align:center;">
                    <h3>📲 Quét mã VietQR để cộng lượt tự động</h3>
                    <p>Số tiền: <b style="color:#dc2626;">{int(tx_row.amount_vnd):,}đ</b> | Nội dung chuyển khoản: <b style="background:#fef08a; padding:3px 8px;">{code_esc}</b></p>
                    <img src="{escape(qr_url)}" alt="VietQR" style="max-width:240px; border-radius:8px; background:#fff; padding:6px;"><br>
                    {sim_btn}
                </div>"""

    html = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bảng Giá | {escape(settings.BRAND_DISPLAY)}</title></head>
    <body style="font-family:sans-serif; background:#f8fafc; padding:25px;">
        <div style="max-width:900px; margin:0 auto;">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:20px;">
                <h2 style="margin:0;">💎 Nạp Lượt Tạo Đề & Nâng Cấp VIP ({escape(user.email)} - Còn {int(user.credits or 0)} đề)</h2>
                <a href="/" style="background:#1e293b; color:#fff; padding:8px 14px; border-radius:6px; text-decoration:none;">← Về Trang Tạo Đề</a>
            </div>
            {qr_html}
            <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(240px, 1fr)); gap:16px;">
                <form action="/billing/create-order" method="post" style="background:#fff; padding:20px; border-radius:10px; border:1px solid #cbd5e1;">
                    <h3>Gói Trải Nghiệm</h3><h2 style="color:#2563eb;">15.000đ / 15 đề</h2>
                    <p style="font-size:13px;">Đầy đủ Đáp án & Mã QR nghe phát âm</p>
                    <input type="hidden" name="plan_code" value="TRIAL_15K">
                    <button type="submit" style="width:100%; background:#3b82f6; color:#fff; border:none; padding:10px; border-radius:6px; font-weight:bold; cursor:pointer;">Chọn Gói 15k</button>
                </form>
                <form action="/billing/create-order" method="post" style="background:#fff; padding:20px; border-radius:10px; border:2px solid #2563eb;">
                    <h3>🔥 Giáo Viên VIP Tháng</h3><h2 style="color:#2563eb;">49.000đ / 100 đề</h2>
                    <p style="font-size:13px;">Đóng dấu Tên Lớp, tắt quảng cáo 30 ngày (cộng dồn)</p>
                    <input type="hidden" name="plan_code" value="TEACHER_49K">
                    <button type="submit" style="width:100%; background:#2563eb; color:#fff; border:none; padding:10px; border-radius:6px; font-weight:bold; cursor:pointer;">Chọn Gói VIP 49k</button>
                </form>
                <form action="/billing/create-order" method="post" style="background:#fff; padding:20px; border-radius:10px; border:1px solid #cbd5e1;">
                    <h3>👑 VIP Học Kỳ</h3><h2 style="color:#0f172a;">199.000đ / 500 đề</h2>
                    <p style="font-size:13px;">Full quyền lợi VIP 180 ngày (cộng dồn hạn còn lại)</p>
                    <input type="hidden" name="plan_code" value="CENTER_199K">
                    <button type="submit" style="width:100%; background:#0f172a; color:#fff; border:none; padding:10px; border-radius:6px; font-weight:bold; cursor:pointer;">Chọn Gói VIP 199k</button>
                </form>
            </div>
        </div>
    </body></html>"""
    return HTMLResponse(content=html)


@router.post("/billing/create-order")
def create_order(request: Request, plan_code: str = Form(...)):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    code_key = plan_code if plan_code in PLANS else "TEACHER_49K"
    plan = PLANS[code_key]

    db = SessionLocal()
    try:
        tx_code = ""
        for _ in range(8):
            candidate = _generate_tx_code()
            db.add(Transaction(
                transaction_code=candidate,
                user_email=user.email,
                amount_vnd=plan["amount"],
                credits_added=plan["credits"],
                plan_type=code_key,
                status="PENDING",
            ))
            try:
                db.commit()
                tx_code = candidate
                break
            except IntegrityError:
                db.rollback()
        if not tx_code:
            raise RuntimeError("Không thể sinh mã giao dịch duy nhất sau 8 lần thử.")
    finally:
        db.close()
    return RedirectResponse(url=f"/pricing?tx={tx_code}", status_code=303)


def fulfill_transaction(tx_code: str, transfer_amount: int) -> bool:
    """Cộng lượt & gia hạn VIP cộng dồn một cách nguyên tử (chống cộng trùng khi webhook gọi lặp)."""
    if transfer_amount <= 0:
        return False
    now = datetime.utcnow()
    db = SessionLocal()
    try:
        tx = db.query(Transaction).filter(Transaction.transaction_code == tx_code).first()
        if not tx or tx.status != "PENDING" or transfer_amount < tx.amount_vnd:
            return False

        updated = db.query(Transaction).filter(
            Transaction.id == tx.id,
            Transaction.status == "PENDING",
            Transaction.amount_vnd <= transfer_amount,
        ).update({"status": "COMPLETED", "completed_at": now}, synchronize_session=False)
        if updated != 1:
            db.rollback()
            return False

        user = db.query(User).filter(User.email == tx.user_email).first()
        if user:
            user.credits = int(user.credits or 0) + int(tx.credits_added or 0)
            user.total_spent_vnd = int(user.total_spent_vnd or 0) + int(transfer_amount)
            plan = PLANS.get(tx.plan_type, {})
            if plan.get("is_vip") and plan.get("days", 0) > 0:
                base_time = (
                    user.vip_expires_at
                    if (user.is_vip and user.vip_expires_at and user.vip_expires_at > now)
                    else now
                )
                user.is_vip = True
                user.vip_expires_at = base_time + timedelta(days=int(plan["days"]))
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


@router.post("/api/sepay/webhook")
async def sepay_webhook(request: Request):
    if not verify_sepay_webhook(request):
        return JSONResponse({"success": False, "error": "Unauthorized"}, status_code=401)
    try:
        payload = await request.json()
    except Exception:
        return JSONResponse({"success": False, "error": "Invalid JSON"}, status_code=400)
    if not isinstance(payload, dict):
        return JSONResponse({"success": False, "error": "Invalid payload"}, status_code=400)

    if str(payload.get("transferType", "in")).lower() != "in":
        return JSONResponse({"success": False, "ignored": "not_incoming"})

    try:
        amount = int(float(payload.get("transferAmount") or 0))
    except (TypeError, ValueError):
        amount = 0

    raw_text = f"{payload.get('content', '')} {payload.get('description', '')}".upper()
    match = _TX_REGEX.search(raw_text)
    if match and amount > 0:
        ok = fulfill_transaction(match.group(0), amount)
        return JSONResponse({"success": ok})
    return JSONResponse({"success": False})


@router.post("/billing/simulate-webhook/{tx_code}")
def simulate_webhook(request: Request, tx_code: str):
    if not is_local_dev_request(request):
        return HTMLResponse(
            content="403 Forbidden: Chức năng giả lập thanh toán đã bị khóa trên môi trường thật.",
            status_code=403,
        )
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)

    clean_code = (tx_code or "").strip().upper()
    db = SessionLocal()
    try:
        tx = db.query(Transaction).filter(
            Transaction.transaction_code == clean_code,
            Transaction.user_email == user.email,
        ).first()
        amt = int(tx.amount_vnd) if tx else 0
    finally:
        db.close()

    if amt > 0:
        fulfill_transaction(clean_code, amt)
    return RedirectResponse(url="/my-worksheets", status_code=303)
