"""
NGĂN 6 — MODEL CHIẾN DỊCH QUẢNG CÁO & TÀI TRỢ (`databases/core_users.db`)
=========================================================================
Lưu trữ cấu hình AdSense và quảng cáo tài trợ/affiliate
tách biệt hoàn toàn khỏi các Sharded DB ngân hàng câu hỏi.
"""
import logging
import sqlite3
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text

from core.user_db import USER_DB_PATH, UserBase, UserSessionLocal, user_engine

log = logging.getLogger("ads.models")

SLOT_POSITIONS = (
    ("sidebar_right", "Cột điều khiển bên trái/phải (sidebar_right)"),
    ("print_modal", "Hộp thoại chuẩn bị in A4 (print_modal)"),
    ("in_feed", "Giữa luồng nội dung / Cuối trang (in_feed)"),
    ("header_banner", "Banner đầu bàn làm việc (header_banner)"),
)

AD_TYPES = (
    ("adsense", "Google AdSense (adsense)"),
    ("affiliate_banner", "Tiếp thị liên kết Giáo viên (affiliate_banner)"),
)


class AdCampaign(UserBase):
    __tablename__ = "ad_campaigns"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    slot_position = Column(String(50), nullable=False, default="sidebar_right", index=True)
    ad_type = Column(String(50), nullable=False, default="affiliate_banner", index=True)
    target_subject_or_grade = Column(String(100), nullable=True, default="all", index=True)
    image_url = Column(String(500), nullable=True)
    target_url = Column(String(500), nullable=True)
    adsense_slot_id = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    cta_text = Column(String(100), nullable=True, default="Tìm hiểu ngay")
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    priority = Column(Integer, default=10, nullable=False, index=True)
    click_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<AdCampaign #{self.id} [{self.slot_position}/{self.ad_type}] {self.title}>"


DEFAULT_HOUSE_CAMPAIGNS = [
    {
        "title": "Ủng hộ PhieuBaiTap.net",
        "slot_position": "print_modal",
        "ad_type": "affiliate_banner",
        "target_subject_or_grade": "all",
        "image_url": "",
        "target_url": "/donate",
        "adsense_slot_id": None,
        "description": "Nếu thấy ứng dụng hữu ích, bạn có thể tự nguyện ủng hộ chi phí duy trì và phát triển.",
        "cta_text": "Ủng hộ dự án",
        "is_active": True,
        "priority": 100,
    },
    {
        "title": "Ủng hộ PhieuBaiTap.net",
        "slot_position": "sidebar_right",
        "ad_type": "affiliate_banner",
        "target_subject_or_grade": "all",
        "image_url": "",
        "target_url": "/donate",
        "adsense_slot_id": None,
        "description": "Donate tự nguyện giúp duy trì ứng dụng miễn phí.",
        "cta_text": "Ủng hộ dự án",
        "is_active": True,
        "priority": 90,
    },
]


def _ensure_ad_campaign_columns() -> None:
    """Đảm bảo tương thích ngược nếu bảng ad_campaigns đã tồn tại từ phiên bản trước."""
    if not USER_DB_PATH.exists():
        return
    needed = {
        "description": "TEXT",
        "cta_text": "VARCHAR(100) DEFAULT 'Tìm hiểu ngay'",
        "click_count": "INTEGER DEFAULT 0",
    }
    con = sqlite3.connect(USER_DB_PATH)
    try:
        tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if "ad_campaigns" not in tables:
            return
        existing = {r[1] for r in con.execute("PRAGMA table_info(ad_campaigns)").fetchall()}
        for col, ddl in needed.items():
            if col not in existing:
                con.execute(f"ALTER TABLE ad_campaigns ADD COLUMN {col} {ddl}")
        con.commit()
    finally:
        con.close()


def seed_default_ad_campaigns(force: bool = False) -> int:
    """Khởi tạo các chiến dịch tài trợ/affiliate mặc định."""
    UserBase.metadata.create_all(bind=user_engine)
    _ensure_ad_campaign_columns()
    db = UserSessionLocal()
    inserted = 0
    try:
        legacy_titles = (
            "Nâng cấp Giáo Viên VIP — In Đề A4 Tức Thì Không Quảng Cáo",
            "Giấy In A4 Double A 80gsm & Máy In Đảo Mặt Chuẩn Giáo Viên",
        )
        for campaign in db.query(AdCampaign).filter(AdCampaign.title.in_(legacy_titles)).all():
            campaign.title = "Ủng hộ PhieuBaiTap.net"
            campaign.ad_type = "affiliate_banner"
            campaign.image_url = ""
            campaign.target_url = "/donate"
            campaign.description = "Donate tự nguyện giúp duy trì ứng dụng miễn phí."
            campaign.cta_text = "Ủng hộ dự án"
        db.commit()
        if not force and db.query(AdCampaign).count() > 0:
            return 0
        for item in DEFAULT_HOUSE_CAMPAIGNS:
            exists = (
                db.query(AdCampaign)
                .filter(
                    AdCampaign.slot_position == item["slot_position"],
                    AdCampaign.ad_type == item["ad_type"],
                )
                .first()
            )
            if not exists:
                db.add(AdCampaign(**item))
                inserted += 1
        db.commit()
        if inserted:
            log.info("Đã khởi tạo %d chiến dịch House Ads mặc định trong core_users.db", inserted)
        return inserted
    except Exception as exc:
        db.rollback()
        log.warning("Không thể khởi tạo House Ads mặc định: %s", exc)
        return 0
    finally:
        db.close()

