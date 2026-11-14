import logging
import os
from datetime import datetime
from pathlib import Path
from sqlalchemy import create_engine, Column, Integer, String, Boolean, Float, DateTime, Text, event
from sqlalchemy.orm import declarative_base, sessionmaker

# ---------------------------------------------------------------------------
# CORE SYSTEM DB: chỉ chứa dữ liệu hệ thống (users, worksheets /q/..., transactions,
# site_settings). Ngân hàng câu hỏi nằm ở databases/{lang}/{curriculum}.db -> xem db_router.py
# Đường dẫn TUYỆT ĐỐI theo vị trí file (trước đây "./worksheet_saas.db" phụ thuộc thư mục chạy).
# ---------------------------------------------------------------------------
_ROOT = Path(__file__).resolve().parent
CORE_DB_PATH = Path(os.getenv("CORE_DB_PATH", _ROOT / "databases" / "core_system.db"))
_LEGACY_DB_PATH = _ROOT / "worksheet_saas.db"

if not CORE_DB_PATH.exists() and _LEGACY_DB_PATH.exists():
    # Chưa chạy scripts/shard_databases.py -> vẫn dùng DB cũ, KHÔNG tạo DB rỗng che mất dữ liệu thật
    logging.getLogger("database").warning(
        "Chưa có %s -> tạm dùng %s. Hãy chạy: python scripts/shard_databases.py",
        CORE_DB_PATH, _LEGACY_DB_PATH.name)
    CORE_DB_PATH = _LEGACY_DB_PATH

CORE_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
DATABASE_URL = f"sqlite:///{CORE_DB_PATH.as_posix()}"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL;")
    cursor.execute("PRAGMA synchronous=NORMAL;")
    cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255))
    avatar_url = Column(String(500))
    credits = Column(Integer, default=3)
    is_vip = Column(Boolean, default=False)
    vip_expires_at = Column(DateTime, nullable=True)
    custom_header_title = Column(String(255), nullable=True)
    custom_footer_contact = Column(String(255), nullable=True)
    utm_source = Column(String(100), nullable=True, index=True)
    utm_medium = Column(String(100), nullable=True)
    utm_campaign = Column(String(150), nullable=True, index=True)
    total_worksheets_created = Column(Integer, default=0)
    total_spent_vnd = Column(Integer, default=0, index=True)
    last_active_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

class Worksheet(Base):
    __tablename__ = "worksheets"
    id = Column(String(36), primary_key=True, index=True)
    user_email = Column(String(255), index=True, nullable=False)
    title = Column(String(255), nullable=False)
    book_series = Column(String(100), index=True)
    grade = Column(Integer, index=True)
    unit_name = Column(String(150))
    worksheet_json = Column(Text, nullable=False)
    prompt_tokens = Column(Integer, default=0)
    cached_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    ai_cost_vnd = Column(Float, default=0.0)
    generation_time_ms = Column(Integer, default=0)
    qr_scan_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True)
    transaction_code = Column(String(50), unique=True, index=True, nullable=False)
    user_email = Column(String(255), index=True, nullable=False)
    amount_vnd = Column(Integer, nullable=False)
    credits_added = Column(Integer, default=0)
    plan_type = Column(String(50), default="CREDITS")
    status = Column(String(30), default="PENDING", index=True)
    ad_event_sent = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

class SiteSetting(Base):
    """Cấu hình web dạng key/value (banner, thông báo, giá khuyến mãi...)."""
    __tablename__ = "site_settings"
    key = Column(String(100), primary_key=True)
    value = Column(Text)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

def init_db():
    Base.metadata.create_all(bind=engine)