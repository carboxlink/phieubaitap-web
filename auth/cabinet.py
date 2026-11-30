"""
TỦ ĐỀ CỦA TÔI (`saved_worksheets` trong `databases/core_users.db`)
=================================================================
Cho phép Giáo viên lưu trữ các bộ phiếu bài tập / đề thi tâm đắc (kèm Mã đề 101-104,
kiểu đề và ghi chú lớp dạy) để mở lại in ngay cho các học kỳ hoặc năm học tiếp theo.
  - Tài khoản Miễn phí: Lưu tối đa 5 đề tiêu biểu trong Tủ Đề.
  - Tài khoản Giáo viên VIP: Lưu trữ KHÔNG GIỚI HẠN.
"""
import secrets
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from ai_engine.service import get_worksheet_by_id, load_mock_worksheet
from analytics.ads import ads_context
from auth.dependencies import get_current_user_optional
from auth.service import get_or_create_oauth_user, list_user_worksheets
from auth.watermark import is_dev_mock_allowed, resolve_effective_vip
from core.config import BASE_DIR, settings
from core.user_db import SavedWorksheet, User, UserSessionLocal

router = APIRouter(tags=["Teacher Cabinet"])
cabinet_templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


class SaveCabinetPayload(BaseModel):
    worksheet_id: str = "8f2a9"
    title: str = ""
    style: str = "standard"
    exam_code: str = "101"
    note: str = ""


def _resolve_cabinet_user(request: Request, current_user: Optional[User]) -> Optional[User]:
    if current_user is not None:
        return current_user
    if is_dev_mock_allowed(request) and request.session.get("dev_mock_vip") == "vip":
        demo = get_or_create_oauth_user("giaovien.demo@phieubaitap.net", "Giáo Viên Thử Nghiệm")
        if demo:
            request.session["user_id"] = demo.id
            request.session["user_email"] = demo.email
        return demo
    return None


