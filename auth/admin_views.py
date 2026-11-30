from typing import Any
from fastapi import FastAPI, Request
from sqladmin import Admin, ModelView
from sqladmin.filters import AllUniqueStringValuesFilter, BooleanFilter
from starlette.responses import RedirectResponse

from analytics.models import AD_TYPES, SLOT_POSITIONS, AdCampaign
from auth.admin_auth import AdminAuth, normalize_phone
from core.config import settings
from core.database import AdminSessionLocal, SavedWorksheet, SiteSetting, User, Worksheet, user_engine
from core.user_db import hash_password, is_bcrypt_hash


class UserAdmin(ModelView, model=User):
    name = "Giáo viên"
    name_plural = "Danh sách Người dùng"
    icon = "fa-solid fa-users"

    column_list = [
        User.id,
        User.full_name,
        User.email,
        User.school_name,
        User.role,
        User.watermark_enabled,
        User.watermark_text,
        User.is_active,
    ]
    column_searchable_list = [
        User.full_name,
        User.email,
        User.phone,
        User.school_name,
        User.watermark_text,
    ]
    column_filters = [
        AllUniqueStringValuesFilter(User.role, title="Vai trò (Role)"),
        BooleanFilter(User.watermark_enabled, title="Đang bật Watermark"),
        BooleanFilter(User.is_active, title="Đang hoạt động"),
    ]
    form_excluded_columns = [User.created_at]
    form_choices = {
        "watermark_style": [
            ("diagonal", "Chéo giữa trang (Chuẩn)"),
            ("tiled", "Lưới lặp lại chống sao chép (Bảo mật)"),
            ("footer_brand", "Dòng thương hiệu chân trang"),
        ],
    }
    can_export = True

    column_labels = {
        User.id: "ID",
        User.full_name: "Họ và tên",
        User.email: "Email",
        User.phone: "Số điện thoại",
        User.hashed_password: "Mật khẩu (nhập mật khẩu mới sẽ tự mã hóa bcrypt)",
        User.role: "Vai trò (admin / teacher)",
        User.is_active: "Kích hoạt",
        User.department_name: "Phòng / Sở GD&ĐT",
        User.school_name: "Tên Trường học",
        User.default_class: "Lớp mặc định",
        User.default_subject: "Môn / Tổ chuyên môn",
        User.watermark_enabled: "Hiện Watermark",
        User.watermark_text: "Nội dung Watermark",
        User.watermark_opacity: "Độ mờ Watermark (0.04 - 0.20)",
        User.watermark_style: "Kiểu Watermark",
    }

    async def on_model_change(
        self, data: dict, model: Any, is_created: bool, request: Request
    ) -> None:
        if "email" in data and data["email"]:
            data["email"] = str(data["email"]).strip().lower()

        raw_phone = normalize_phone(str(data.get("phone") or ""))
        data["phone"] = raw_phone if raw_phone else None

        role_val = str(data.get("role") or getattr(model, "role", "teacher") or "teacher").strip()
        if role_val not in ("admin", "teacher"):
            role_val = "teacher"
        data["role"] = role_val

        raw_pw = str(data.get("hashed_password") or "").strip()
        if raw_pw and not is_bcrypt_hash(raw_pw):
            hashed = hash_password(raw_pw)
            data["hashed_password"] = hashed
            model.hashed_password = hashed
        elif not is_created and not raw_pw and getattr(model, "hashed_password", None):
            data["hashed_password"] = model.hashed_password


class WorksheetAdmin(ModelView, model=Worksheet):
    name = "Phiếu bài tập"
    name_plural = "Kho Phiếu Đã Tạo"
    icon = "fa-solid fa-file-lines"
    column_list = [
        Worksheet.id,
        Worksheet.user_email,
        Worksheet.title,
        Worksheet.book_series,
        Worksheet.grade,
        Worksheet.qr_scan_count,
        Worksheet.created_at,
    ]
    column_searchable_list = [Worksheet.id, Worksheet.user_email, Worksheet.title, Worksheet.book_series]
    can_export = True


class SavedWorksheetAdmin(ModelView, model=SavedWorksheet):
    name = "Đề trong Tủ Đề"
    name_plural = "Tủ Đề Của Giáo Viên"
    icon = "fa-solid fa-bookmark"
    column_list = [
        SavedWorksheet.id,
        SavedWorksheet.user_email,
        SavedWorksheet.exam_code,
        SavedWorksheet.title,
        SavedWorksheet.book_series,
        SavedWorksheet.grade,
        SavedWorksheet.created_at,
    ]
    column_searchable_list = [SavedWorksheet.user_email, SavedWorksheet.title, SavedWorksheet.worksheet_id]
    can_export = True


class AdCampaignAdmin(ModelView, model=AdCampaign):
    name = "Chiến dịch Quảng cáo"
    name_plural = "Quản lý Quảng cáo & Affiliate"
    icon = "fa-solid fa-bullhorn"

    column_list = [
        AdCampaign.id,
        AdCampaign.title,
        AdCampaign.slot_position,
        AdCampaign.ad_type,
        AdCampaign.target_subject_or_grade,
        AdCampaign.priority,
        AdCampaign.is_active,
        AdCampaign.click_count,
    ]
    column_searchable_list = [
        AdCampaign.title,
        AdCampaign.target_subject_or_grade,
        AdCampaign.adsense_slot_id,
    ]
    column_filters = [
        AllUniqueStringValuesFilter(AdCampaign.slot_position, title="Vị trí đặt (Slot)"),
        AllUniqueStringValuesFilter(AdCampaign.ad_type, title="Loại quảng cáo"),
        BooleanFilter(AdCampaign.is_active, title="Đang bật"),
    ]
    column_default_sort = [(AdCampaign.priority, True)]
    form_excluded_columns = [AdCampaign.created_at]
    form_choices = {
        "slot_position": list(SLOT_POSITIONS),
        "ad_type": list(AD_TYPES),
    }
    column_labels = {
        AdCampaign.id: "ID",
        AdCampaign.title: "Tiêu đề chiến dịch",
        AdCampaign.slot_position: "Vị trí hiển thị",
        AdCampaign.ad_type: "Loại hình",
        AdCampaign.target_subject_or_grade: "Mục tiêu Khối/Môn (all, grade_3, toeic...)",
        AdCampaign.image_url: "Ảnh Banner URL",
        AdCampaign.target_url: "Link đích (Affiliate / VIP)",
        AdCampaign.adsense_slot_id: "Mã AdSense Slot ID",
        AdCampaign.description: "Mô tả ngắn",
        AdCampaign.cta_text: "Nút kêu gọi (CTA)",
        AdCampaign.is_active: "Đang bật",
        AdCampaign.priority: "Độ ưu tiên (cao xếp trước)",
        AdCampaign.click_count: "Lượt nhấp",
    }
    can_export = True


class SiteSettingAdmin(ModelView, model=SiteSetting):
    name = "Cấu hình"
    name_plural = "Cấu hình Hệ thống"
    icon = "fa-solid fa-gear"
    column_list = [SiteSetting.key, SiteSetting.value, SiteSetting.updated_at]


def setup_admin(app: FastAPI) -> Admin:
    admin = Admin(
        app,
        engine=user_engine,
        session_maker=AdminSessionLocal,
        title="Quản Trị PhieuBaiTap.net",
        authentication_backend=AdminAuth(secret_key=settings.SECRET_KEY),
    )
    admin.add_view(UserAdmin)
    admin.add_view(SavedWorksheetAdmin)
    admin.add_view(AdCampaignAdmin)
    admin.add_view(WorksheetAdmin)
    admin.add_view(SiteSettingAdmin)
    return admin

