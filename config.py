import logging
import os
import secrets
from urllib.parse import urlparse
from dotenv import load_dotenv
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv(override=True)

_WEAK_SECRETS = {
    "",
    "phieubaitap-super-secret-key-2026",
    "doi-thanh-chuoi-ngau-nhien-dai-va-bi-mat",
    "changeme",
    "secret",
}


def _is_loopback_url(url: str) -> bool:
    host = (urlparse(url or "").hostname or "").lower()
    return host in ("127.0.0.1", "localhost", "::1")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")

    APP_NAME: str = "PhieuBaiTap.net - Tạo Phiếu Bài Tập Tiếng Anh Chuẩn SGK"
    BRAND_DISPLAY: str = "PhieuBaiTap.net"
    BASE_URL: str = os.getenv("BASE_URL", "https://phieubaitap.net")
    USE_MOCK_DATA: bool = os.getenv("USE_MOCK_DATA", "True").lower() == "true"
    DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    AI_CONCURRENCY_LIMIT: int = int(os.getenv("AI_CONCURRENCY_LIMIT", "25"))
    GOOGLE_CLIENT_ID: str = os.getenv("GOOGLE_CLIENT_ID", "")
    GOOGLE_CLIENT_SECRET: str = os.getenv("GOOGLE_CLIENT_SECRET", "")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "")
    ADMIN_USERNAME: str = os.getenv("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "")
    ALLOW_DEV_QUICK_LOGIN: str = os.getenv("ALLOW_DEV_QUICK_LOGIN", "auto")
    FREE_SIGNUP_CREDITS: int = 3
    PRICE_PACK_TRIAL: int = 15000
    PRICE_PACK_MONTHLY: int = 49000
    PRICE_PACK_VIP: int = 199000
    BANK_CODE: str = os.getenv("BANK_CODE", "MB")
    BANK_ACCOUNT_NO: str = os.getenv("BANK_ACCOUNT_NO", "0912345678")
    BANK_ACCOUNT_NAME: str = os.getenv("BANK_ACCOUNT_NAME", "PHAN VAN HOANH")
    SEPAY_WEBHOOK_SECRET: str = os.getenv("SEPAY_WEBHOOK_SECRET", "")

    # --- Quảng cáo (Ngăn 6: analytics/ads.py) ---
    ADS_ENABLED: bool = True
    ADSENSE_CLIENT: str = ""
    ADSENSE_SLOTS: str = ""
    ADS_TEST_MODE: bool = False

    @model_validator(mode="before")
    @classmethod
    def _normalize_env_flags(cls, data):
        if isinstance(data, dict):
            raw = str(data.get("ADS_TEST_MODE", os.getenv("ADS_TEST_MODE", "auto"))).strip().lower()
            base = str(data.get("BASE_URL", os.getenv("BASE_URL", "https://phieubaitap.net")))
            data["ADS_TEST_MODE"] = raw in ("true", "1", "yes", "on") or (
                raw == "auto" and _is_loopback_url(base)
            )
        return data

    @property
    def is_local_dev(self) -> bool:
        return _is_loopback_url(self.BASE_URL)

    @property
    def dev_quick_login_enabled(self) -> bool:
        """Tuyệt đối KHÔNG bật đăng nhập nhanh không mật khẩu trên môi trường thật."""
        if not self.is_local_dev:
            return False
        flag = (self.ALLOW_DEV_QUICK_LOGIN or "auto").strip().lower()
        return flag in ("auto", "true", "1", "yes")

    def validate_security(self) -> None:
        key = (self.SECRET_KEY or "").strip()
        if key in _WEAK_SECRETS or len(key) < 32:
            if not self.is_local_dev:
                raise RuntimeError(
                    "BẢO MẬT NGHIÊM TRỌNG: SECRET_KEY đang trống hoặc dùng giá trị mặc định/yếu (<32 ký tự). "
                    "Hãy cấu hình SECRET_KEY ngẫu nhiên trong .env trước khi chạy production!"
                )
            self.SECRET_KEY = secrets.token_hex(32)
            logging.getLogger("security").warning(
                "SECRET_KEY chưa đặt hoặc quá ngắn trên localhost -> đã sinh khóa tạm cho phiên chạy này."
            )

    def get_short_qr_url(self, worksheet_id: str) -> str:
        return f"{self.BASE_URL.rstrip('/')}/q/{worksheet_id}"


settings = Settings()
settings.validate_security()
