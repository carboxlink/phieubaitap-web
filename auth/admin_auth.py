import hmac
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request
from config import settings


class AdminAuth(AuthenticationBackend):
    """Bảo vệ trang quản trị /admin bằng tài khoản quản trị riêng trong .env (Fail-Closed)."""

    async def login(self, request: Request) -> bool:
        expected_pw = (settings.ADMIN_PASSWORD or "").strip()
        expected_user = (settings.ADMIN_USERNAME or "admin").strip()
        if not expected_pw:
            return False

        form = await request.form()
        username = str(form.get("username") or "").strip()
        password = str(form.get("password") or "")

        user_ok = hmac.compare_digest(username.encode("utf-8"), expected_user.encode("utf-8"))
        pw_ok = hmac.compare_digest(password.encode("utf-8"), expected_pw.encode("utf-8"))
        if user_ok and pw_ok:
            request.session.update({"is_admin": True})
            return True
        return False

    async def logout(self, request: Request) -> bool:
        request.session.pop("is_admin", None)
        return True

    async def authenticate(self, request: Request) -> bool:
        if not (settings.ADMIN_PASSWORD or "").strip():
            return False
        return request.session.get("is_admin") is True
