import logging
from authlib.integrations.starlette_client import OAuthError
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from auth.dependencies import get_current_user_optional, is_local_dev_request
from auth.google_oauth import (
    EMAIL_RE,
    get_or_create_user,
    google_oauth_enabled,
    list_user_worksheets,
    oauth,
    render_my_worksheets_html,
    save_user_branding,
)
from auth.service import authenticate_user, register_teacher, update_teacher_profile
from core.config import BASE_DIR, settings

log = logging.getLogger("auth")
router = APIRouter()
auth_templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

_OAUTH_ERR_MAP = {
    "oauth_failed": "Đăng nhập Google thất bại hoặc đã bị hủy. Vui lòng thử lại.",
    "unverified_email": "Tài khoản Google chưa xác minh địa chỉ Email.",
    "locked": "Tài khoản này hiện đang tạm khóa. Vui lòng liên hệ Quản trị viên.",
}


def _safe_next_url(raw: str) -> str:
    val = (raw or "/").strip()
    if not val.startswith("/") or val.startswith("//"):
        return "/"
    return val


def _login_session(request: Request, user) -> None:
    request.session.clear()
    request.session["user_id"] = user.id
    request.session["user_email"] = user.email
    if user.role == "admin":
        request.session["admin_user_id"] = user.id


@router.get("/login", response_class=HTMLResponse)
def login_page(
    request: Request,
    err: str = "",
    next: str = "/",
    current_user=Depends(get_current_user_optional),
):
    if current_user:
        return RedirectResponse(url=_safe_next_url(next), status_code=303)
    return auth_templates.TemplateResponse(
        request=request,
        name="auth/login.html",
        context={
            "brand_display": settings.BRAND_DISPLAY,
            "current_user": None,
            "has_google": google_oauth_enabled(),
            "next_url": _safe_next_url(next),
            "error": _OAUTH_ERR_MAP.get(err, ""),
        },
    )


@router.post("/login", response_class=HTMLResponse)
def login_submit(
    request: Request,
    identifier: str = Form(...),
    password: str = Form(...),
    next: str = Form("/"),
):
    user, error_msg = authenticate_user(identifier, password)
    if error_msg or not user:
        return auth_templates.TemplateResponse(
            request=request,
            name="auth/login.html",
            context={
                "brand_display": settings.BRAND_DISPLAY,
                "current_user": None,
                "has_google": google_oauth_enabled(),
                "identifier": identifier,
                "next_url": _safe_next_url(next),
                "error": error_msg,
            },
            status_code=400,
        )
    _login_session(request, user)
    return RedirectResponse(url=_safe_next_url(next), status_code=303)


@router.get("/register", response_class=HTMLResponse)
def register_page(
    request: Request,
    current_user=Depends(get_current_user_optional),
):
    if current_user:
        return RedirectResponse(url="/", status_code=303)
    return auth_templates.TemplateResponse(
        request=request,
        name="auth/register.html",
        context={
            "brand_display": settings.BRAND_DISPLAY,
            "current_user": None,
        },
    )


@router.post("/register", response_class=HTMLResponse)
def register_submit(
    request: Request,
    full_name: str = Form(...),
    contact: str = Form(...),
    password: str = Form(...),
    school_name: str = Form(""),
):
    utm = request.session.get("utm_source")
    user, error_msg = register_teacher(
        full_name=full_name,
        contact=contact,
        password=password,
        school_name=school_name,
        utm_source=utm,
    )
    if error_msg or not user:
        return auth_templates.TemplateResponse(
            request=request,
            name="auth/register.html",
            context={
                "brand_display": settings.BRAND_DISPLAY,
                "current_user": None,
                "full_name": full_name,
                "contact": contact,
                "school_name": school_name,
                "error": error_msg,
            },
            status_code=400,
        )
    _login_session(request, user)
    return RedirectResponse(url="/", status_code=303)


@router.get("/profile", response_class=HTMLResponse)
def profile_page(
    request: Request,
    saved: int = 0,
    current_user=Depends(get_current_user_optional),
):
    if not current_user:
        return RedirectResponse(url="/login?next=/profile", status_code=303)
    return auth_templates.TemplateResponse(
        request=request,
        name="auth/profile.html",
        context={
            "brand_display": settings.BRAND_DISPLAY,
            "current_user": current_user,
            "saved": bool(saved),
        },
    )


@router.post("/profile", response_class=HTMLResponse)
def profile_submit(
    request: Request,
    full_name: str = Form(...),
    phone: str = Form(""),
    department_name: str = Form(""),
    school_name: str = Form(""),
    default_class: str = Form(""),
    default_subject: str = Form(""),
    custom_footer_contact: str = Form(""),
    new_password: str = Form(""),
    current_user=Depends(get_current_user_optional),
):
    if not current_user:
        return RedirectResponse(url="/login?next=/profile", status_code=303)

    updated_user, error_msg = update_teacher_profile(
        user_id=current_user.id,
        full_name=full_name,
        phone=phone,
        department_name=department_name,
        school_name=school_name,
        default_class=default_class,
        default_subject=default_subject,
        custom_footer_contact=custom_footer_contact,
        new_password=new_password,
    )
    if error_msg or not updated_user:
        return auth_templates.TemplateResponse(
            request=request,
            name="auth/profile.html",
            context={
                "brand_display": settings.BRAND_DISPLAY,
                "current_user": current_user,
                "saved": False,
                "error": error_msg,
            },
            status_code=400,
        )
    return RedirectResponse(url="/profile?saved=1", status_code=303)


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
        userinfo = token.get("userinfo") or await oauth.google.userinfo(token=token)
    except OAuthError as exc:
        log.warning("Google OAuth lỗi: %s", exc)
        return RedirectResponse(url="/login?err=oauth_failed", status_code=303)

    email = str((userinfo or {}).get("email") or "").strip().lower()
    if not email or not (userinfo or {}).get("email_verified", False):
        return RedirectResponse(url="/login?err=unverified_email", status_code=303)

    user = get_or_create_user(
        email=email,
        full_name=str(userinfo.get("name") or ""),
        avatar_url=str(userinfo.get("picture") or ""),
        utm_source=request.session.get("utm_source"),
    )
    if not user:
        return RedirectResponse(url="/login?err=locked", status_code=303)
    _login_session(request, user)
    return RedirectResponse(url="/", status_code=303)


@router.post("/auth/quick-login")
def quick_login(request: Request, email: str = Form(...), full_name: str = Form("")):
    if not is_local_dev_request(request):
        return HTMLResponse(
            content="403 Forbidden: Đăng nhập nhanh không mật khẩu đã bị khóa trên môi trường thật.",
            status_code=403,
        )
    norm_email = (email or "").strip().lower()
    if len(norm_email) > 254 or not EMAIL_RE.match(norm_email):
        return RedirectResponse(url="/login?err=invalid_email", status_code=303)
    user = get_or_create_user(email=norm_email, full_name=full_name)
    if not user:
        return RedirectResponse(url="/login?err=locked", status_code=303)
    _login_session(request, user)
    return RedirectResponse(url="/", status_code=303)


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)


@router.post("/auth/branding")
def update_branding(
    request: Request,
    custom_header_title: str = Form(""),
    custom_footer_contact: str = Form(""),
    current_user=Depends(get_current_user_optional),
):
    if not current_user:
        return RedirectResponse(url="/login", status_code=303)
    save_user_branding(current_user.email, custom_header_title, custom_footer_contact)
    return RedirectResponse(url="/my-worksheets", status_code=303)
