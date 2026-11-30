from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse

from ai_engine.generator import mix_worksheet_from_library
from ai_engine.service import save_library_worksheet

router = APIRouter()


def _mix_non_repeating_worksheet(request: Request, book: str, grade: int, unit_name: str, style: str) -> dict:
    """Tạo đề từ kho dữ liệu nội bộ, không lưu trạng thái cá nhân trên server."""
    return mix_worksheet_from_library(book, grade, unit_name, style=style)


@router.post("/generate")
def generate_new_worksheet(
    request: Request,
    book: str = Form(...),
    grade: int = Form(...),
    unit_name: str = Form(...),
    style: str = Form("standard"),
):
    res = _mix_non_repeating_worksheet(request, book, grade, unit_name, style=style)
    short_id = save_library_worksheet("", book, grade, unit_name, res["worksheet"])
    return RedirectResponse(url=f"/?wid={short_id}&style={style}", status_code=303)

