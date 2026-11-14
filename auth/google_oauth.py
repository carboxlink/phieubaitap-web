import logging
import re
from datetime import datetime
from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from authlib.integrations.starlette_client import OAuth, OAuthError
from markupsafe import escape

from config import settings
from database import SessionLocal, User, Worksheet
from analytics.ads import ads_context

log = logging.getLogger("auth")
router = APIRouter()
oauth = OAuth()
_EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[^@\s.]+\.[^@\s]{2,}$")
_google_registered = False


def google_oauth_enabled() -> bool:
    global _google_registered
    cid = (settings.GOOGLE_CLIENT_ID or "").strip()
    csec = (settings.GOOGLE_CLIENT_SECRET or "").strip()
    if not (cid and csec):
        return False
    if not _google_registered:
        oauth.register(
            name="google",
            client_id=cid,
            client_secret=csec,
            server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
            client_kwargs={"scope": "openid email profile"},
        )
        _google_registered = True
    return True


def is_local_dev_request(request: Request) -> bool:
    """Chỉ cho phép thao tác giả lập/đăng nhập nhanh khi chạy localhost thực sự."""
    if not settings.dev_quick_login_enabled:
        return False
    fwd = (request.headers.get("x-forwarded-for") or "").split(",")[0].strip()
    if fwd and fwd not in ("127.0.0.1", "::1", "localhost"):
        return False
    client_host = (request.client.host if request.client else "").lower()
    return client_host in ("127.0.0.1", "::1", "localhost", "testclient")


def sync_vip_status(user: User, db) -> User:
    """Tự động gỡ trạng thái VIP ngay khi quá hạn vip_expires_at."""
    if user and user.is_vip and user.vip_expires_at and user.vip_expires_at <= datetime.utcnow():
        user.is_vip = False
        db.commit()
        db.refresh(user)
    return user


def get_current_user(request: Request):
    email = request.session.get("user_email")
    if not email:
        return None
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        if user:
            sync_vip_status(user, db)
        return user
    finally:
        db.close()


def get_or_create_user(email: str, full_name: str = "", avatar_url: str = "", utm_source: str = None):
    norm_email = email.strip().lower()
    clean_name = (full_name or "").strip()[:120]
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == norm_email).first()
        if not user:
            user = User(
                email=norm_email,
                full_name=clean_name or norm_email.split("@")[0],
                avatar_url=(avatar_url or "").strip()[:500] or None,
                credits=settings.FREE_SIGNUP_CREDITS,
                is_vip=False,
                utm_source=(utm_source or "direct")[:100],
            )
            db.add(user)
        else:
            user.last_active_at = datetime.utcnow()
            if clean_name and not user.full_name:
                user.full_name = clean_name
            if avatar_url:
                user.avatar_url = avatar_url.strip()[:500]
            sync_vip_status(user, db)
        db.commit()
        db.refresh(user)
        return user
    finally:
        db.close()


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request, err: str = ""):
    has_google = google_oauth_enabled()
    allow_dev = is_local_dev_request(request)
    err_map = {
        "oauth_failed": "Đăng nhập Google thất bại hoặc đã bị hủy. Vui lòng thử lại.",
        "unverified_email": "Tài khoản Google chưa xác minh địa chỉ email.",
        "invalid_email": "Địa chỉ email không hợp lệ.",
    }
    err_html = (
        f'<div style="background:#fef2f2; color:#b91c1c; border:1px solid #fecaca; padding:10px 12px; '
        f'border-radius:8px; font-size:13px; margin-bottom:14px;">⚠️ {escape(err_map[err])}</div>'
        if err in err_map else ""
    )

    google_block = (
        '<a href="/auth/google" style="display:flex; align-items:center; justify-content:center; gap:10px; '
        'width:100%; box-sizing:border-box; background:#2563eb; color:#fff; text-decoration:none; '
        'padding:12px 16px; border-radius:8px; font-weight:700; font-size:15px; margin-bottom:14px;">'
        '🔐 Tiếp tục bằng tài khoản Google (Gmail)</a>'
        if has_google else
        '<div style="background:#fffbeb; color:#92400e; border:1px solid #fde68a; padding:12px; '
        'border-radius:8px; font-size:13px; margin-bottom:14px;">'
        'Chưa cấu hình <code>GOOGLE_CLIENT_ID</code> / <code>GOOGLE_CLIENT_SECRET</code> trong <code>.env</code> '
        'để bật Đăng nhập Google chính thức.</div>'
    )

    dev_block = (
        '<form action="/auth/quick-login" method="post" style="background:#f8fafc; padding:16px; '
        'border-radius:8px; border:1px dashed #94a3b8;">'
        '<div style="font-size:12px; font-weight:700; color:#0f766e; margin-bottom:8px;">'
        '🛠️ CHẾ ĐỘ DEV LOCALHOST (tự động khóa trên tên miền thật)</div>'
        '<label style="font-size:13px; font-weight:700; display:block; margin-bottom:6px;">📧 Nhập Gmail thử nghiệm:</label>'
        '<input type="email" name="email" required placeholder="giaovien@gmail.com" '
        'style="width:100%; padding:10px; border:1px solid #94a3b8; border-radius:6px; box-sizing:border-box; margin-bottom:10px;">'
        '<label style="font-size:13px; font-weight:700; display:block; margin-bottom:6px;">👤 Họ tên / Tên lớp:</label>'
        '<input type="text" name="full_name" placeholder="Cô Mai Tiếng Anh" '
        'style="width:100%; padding:10px; border:1px solid #94a3b8; border-radius:6px; box-sizing:border-box; margin-bottom:12px;">'
        '<button type="submit" style="width:100%; background:#0f172a; color:#fff; border:none; padding:11px; '
        'border-radius:6px; font-weight:bold; cursor:pointer;">🚀 Đăng nhập nhanh (Localhost)</button>'
        '</form>'
        if allow_dev else ""
    )

    brand = escape(settings.BRAND_DISPLAY)
    html = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Đăng nhập Gmail | {brand}</title></head>
    <body style="font-family:sans-serif; background:#f1f5f9; display:flex; justify-content:center; align-items:center; min-height:90vh; margin:0; padding:16px;">
        <div style="background:#fff; max-width:430px; width:100%; padding:26px; border-radius:12px; box-shadow:0 4px 16px rgba(0,0,0,0.08);">
            <h2 style="margin-top:0;">👋 Đăng nhập {brand}</h2>
            <p style="color:#475569; font-size:14px;">Đăng nhập bằng Gmail để nhận ngay <b>{settings.FREE_SIGNUP_CREDITS} lượt tạo đề AI miễn phí</b> và lưu kho đề cá nhân.</p>
            {err_html}{google_block}{dev_block}
            <div style="text-align:center; margin-top:14px;"><a href="/" style="font-size:13px; color:#64748b;">← Quay lại trang xem trước A4</a></div>
        </div>
    </body></html>"""
    return HTMLResponse(content=html)


@router.get("/auth/google")
async def google_login(request: Request):
    if not google_oauth_enabled():
        return RedirectResponse(url="/login", status_code=303)
    redirect_uri = f"{settings.BASE_URL.rstrip('/')}/auth/google/callback"
    return await oauth.google.authorize_redirect(request, redirect_uri)


@router.get("/auth/google/callback", name="google_auth_callback")
async def google_auth_callback(request: Request):
    if not google_oauth_enabled():
        return RedirectResponse(url="/login", status_code=303)
    try:
        token = await oauth.google.authorize_access_token(request)
        userinfo = token.get("userinfo")
        if not userinfo:
            userinfo = await oauth.google.userinfo(token=token)
    except OAuthError as exc:
        log.warning("Google OAuth lỗi: %s", exc)
        return RedirectResponse(url="/login?err=oauth_failed", status_code=303)

    email = str((userinfo or {}).get("email") or "").strip().lower()
    if not email or not (userinfo or {}).get("email_verified", False):
        return RedirectResponse(url="/login?err=unverified_email", status_code=303)

    utm = request.session.get("utm_source")
    user = get_or_create_user(
        email=email,
        full_name=str(userinfo.get("name") or ""),
        avatar_url=str(userinfo.get("picture") or ""),
        utm_source=utm,
    )
    request.session.clear()
    request.session["user_email"] = user.email
    return RedirectResponse(url="/", status_code=303)


@router.post("/auth/quick-login")
def quick_login(request: Request, email: str = Form(...), full_name: str = Form("")):
    if not is_local_dev_request(request):
        return HTMLResponse(
            content="403 Forbidden: Đăng nhập nhanh không mật khẩu đã bị khóa trên môi trường thật.",
            status_code=403,
        )
    norm_email = (email or "").strip().lower()
    if len(norm_email) > 254 or not _EMAIL_RE.match(norm_email):
        return RedirectResponse(url="/login?err=invalid_email", status_code=303)
    user = get_or_create_user(email=norm_email, full_name=full_name)
    request.session.clear()
    request.session["user_email"] = user.email
    return RedirectResponse(url="/", status_code=303)


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)


@router.get("/my-worksheets", response_class=HTMLResponse)
def my_worksheets_page(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    db = SessionLocal()
    try:
        items = db.query(Worksheet).filter(Worksheet.user_email == user.email).order_by(Worksheet.created_at.desc()).all()
    finally:
        db.close()

    rows = "".join([
        f'<tr><td style="padding:10px; border-bottom:1px solid #e2e8f0;"><b>{escape(w.id)}</b></td>'
        f'<td style="padding:10px; border-bottom:1px solid #e2e8f0;">{escape(w.title)}</td>'
        f'<td style="padding:10px; border-bottom:1px solid #e2e8f0;">{escape(w.book_series)} - Lớp {int(w.grade or 0)}</td>'
        f'<td style="padding:10px; border-bottom:1px solid #e2e8f0;"><a href="/?wid={escape(w.id)}" '
        f'style="background:#10b981; color:#fff; padding:6px 12px; border-radius:6px; text-decoration:none; font-weight:bold;">🖨️ Mở & In lại</a></td></tr>'
        for w in items
    ]) or '<tr><td colspan="4" style="padding:16px; text-align:center;">Chưa có đề nào.</td></tr>'

    vip_label = (
        f"Có 👑 (đến {user.vip_expires_at.strftime('%d/%m/%Y')})"
        if (user.is_vip and user.vip_expires_at) else ("Có 👑" if user.is_vip else "Chưa")
    )
    ads = ads_context(user)
    html = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Kho Đề Của Tôi | {escape(settings.BRAND_DISPLAY)}</title>
    <link rel="stylesheet" href="/print_engine/ads.css">{ads["ad_head"]}</head>
    <body style="font-family:sans-serif; background:#f8fafc; padding:25px;">
        <div style="max-width:880px; margin:0 auto;">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:20px;">
                <div>
                    <h2 style="margin:0;">📂 Kho Đề Của Tôi & Thương Hiệu Giáo Viên</h2>
                    <p style="margin:4px 0 0 0;">Tài khoản: <b>{escape(user.email)}</b> | Còn: <b>{int(user.credits or 0)} lượt</b> | VIP: <b>{escape(vip_label)}</b></p>
                </div>
                <div>
                    <a href="/pricing" style="background:#f59e0b; color:#111; padding:8px 14px; border-radius:6px; text-decoration:none; font-weight:bold; margin-right:6px;">💎 Nạp Lượt</a>
                    <a href="/" style="background:#1e293b; color:#fff; padding:8px 14px; border-radius:6px; text-decoration:none; font-weight:bold;">← Về Trang A4</a>
                </div>
            </div>
            <div style="background:#fff; padding:18px; border-radius:10px; border:1px solid #cbd5e1; margin-bottom:20px;">
                <h3 style="margin-top:0;">🏷️ Cài đặt Đóng dấu Thương hiệu Giáo viên lên tờ giấy A4</h3>
                <form action="/auth/branding" method="post" style="display:grid; grid-template-columns:1fr 1fr auto; gap:10px; align-items:end;">
                    <div>
                        <label style="font-size:12px; font-weight:bold;">Tiêu đề Lớp học / Trường (Đầu trang A4):</label>
                        <input type="text" name="custom_header_title" maxlength="120" value="{escape(user.custom_header_title or '')}" placeholder="LỚP TIẾNG ANH CÔ MAI" style="width:100%; padding:8px; box-sizing:border-box;">
                    </div>
                    <div>
                        <label style="font-size:12px; font-weight:bold;">Liên hệ / SĐT Zalo (Chân trang A4):</label>
                        <input type="text" name="custom_footer_contact" maxlength="120" value="{escape(user.custom_footer_contact or '')}" placeholder="Zalo: 0912.345.678" style="width:100%; padding:8px; box-sizing:border-box;">
                    </div>
                    <button type="submit" style="background:#2563eb; color:#fff; border:none; padding:9px 16px; border-radius:6px; font-weight:bold; cursor:pointer;">💾 Lưu</button>
                </form>
            </div>
            <div style="margin-bottom:20px;">{ads["ad_slot"]("list", "banner")}</div>
            <div style="background:#fff; padding:18px; border-radius:10px; border:1px solid #cbd5e1;">
                <table style="width:100%; border-collapse:collapse; text-align:left;">
                    <thead><tr style="background:#f1f5f9;"><th style="padding:10px;">Mã Đề</th><th style="padding:10px;">Tiêu đề</th><th style="padding:10px;">Sách/Lớp</th><th style="padding:10px;">Thao tác</th></tr></thead>
                    <tbody>{rows}</tbody>
                </table>
            </div>
        </div>
    </body></html>"""
    return HTMLResponse(content=html)


@router.post("/auth/branding")
def update_branding(request: Request, custom_header_title: str = Form(""), custom_footer_contact: str = Form("")):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    db = SessionLocal()
    try:
        u = db.query(User).filter(User.email == user.email).first()
        if u:
            u.custom_header_title = (custom_header_title or "").strip()[:120]
            u.custom_footer_contact = (custom_footer_contact or "").strip()[:120]
            db.commit()
    finally:
        db.close()
    return RedirectResponse(url="/my-worksheets", status_code=303)
