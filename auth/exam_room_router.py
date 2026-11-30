"""
ROUTER PHÒNG THI & GIAO BÀI TRỰC TUYẾN (`auth/exam_room_router.py`)
===================================================================
Endpoints cho Giáo viên tạo phòng thi, ẩn/hiện bài thi, kiểm tra kết quả
của học sinh và xuất bảng điểm; kèm trang Phòng Thi Chính Thức `/thi/{room_code}`.
"""
import csv
import io
import json
from typing import Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from ai_engine.service import detect_speech_lang
from auth.dependencies import get_current_user_optional, is_local_dev_request
from auth.exam_room_service import (
    count_worksheet_questions,
    create_exam_room,
    delete_exam_room,
    get_exam_room_by_code,
    get_teacher_room_detail,
    grade_and_save_exam_submission,
    list_teacher_exam_rooms,
    parse_room_worksheet,
    update_exam_room_settings,
)
from auth.service import get_or_create_oauth_user
from auth.watermark import is_dev_mock_allowed, resolve_effective_vip
from core.config import BASE_DIR, settings
from core.user_db import User

router = APIRouter(tags=["Online Exam Rooms"])
exam_templates = Jinja2Templates(directory=[str(BASE_DIR / "print_engine"), str(BASE_DIR / "templates")])


class CreateExamRoomPayload(BaseModel):
    worksheet_id: str = "8f2a9"
    title: str = ""
    style: str = "standard"
    exam_code: str = "101"
    class_name: str = ""
    time_limit_minutes: int = 15
    is_open: bool = True
    allow_review_answers: bool = True
    note: str = ""


class StudentExamSubmitPayload(BaseModel):
    student_name: str
    student_class: str
    student_code: str = ""
    answers: Dict[str, Dict[str, str]] = {}
    duration_seconds: int = 0
    auto_submitted: bool = False


def _resolve_teacher_user(request: Request, current_user: Optional[User]) -> Optional[User]:
    if current_user is not None:
        return current_user
    if is_local_dev_request(request) or is_dev_mock_allowed(request):
        demo = get_or_create_oauth_user("giaovien.demo@phieubaitap.net", "Giáo Viên Thử Nghiệm")
        if demo:
            request.session["user_id"] = demo.id
            request.session["user_email"] = demo.email
        return demo
    return None


@router.post("/api/exam-rooms/create")
def api_create_exam_room(
    payload: CreateExamRoomPayload,
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    teacher = _resolve_teacher_user(request, current_user)
    if teacher is None:
        next_path = f"/?wid={payload.worksheet_id}&style={payload.style}"
        return JSONResponse(status_code=401, content={
            "ok": False, "need_login": True, "login_url": f"/login?next={next_path}",
            "detail": "Vui lòng đăng nhập tài khoản Giáo viên để tạo Phòng Thi & lưu bảng điểm học sinh!",
        })
    room = create_exam_room(
        teacher=teacher, worksheet_id=payload.worksheet_id, title=payload.title,
        style=payload.style, exam_code=payload.exam_code, class_name=payload.class_name,
        time_limit_minutes=payload.time_limit_minutes, is_open=payload.is_open,
        allow_review_answers=payload.allow_review_answers, note=payload.note,
    )
    share_url = f"{str(request.base_url).rstrip('/')}/thi/{room.room_code}"
    return JSONResponse(content={
        "ok": True, "room_code": room.room_code, "share_url": share_url,
        "manage_url": f"/exam-rooms/{room.room_code}", "is_open": room.is_open,
        "time_limit_minutes": room.time_limit_minutes, "title": room.title,
        "message": f"Đã tạo Phòng Thi '{room.title}' (Mã phòng: {room.room_code})!",
    })


@router.post("/api/exam-rooms/{room_code}/toggle")
async def api_toggle_exam_room(
    room_code: str,
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    teacher = _resolve_teacher_user(request, current_user)
    if teacher is None:
        raise HTTPException(status_code=401, detail="Vui lòng đăng nhập.")

    ctype = (request.headers.get("content-type") or "").lower()
    is_open_val: Optional[bool] = None
    time_limit_val: Optional[int] = None
    allow_review_val: Optional[bool] = None
    next_url = "/exam-rooms"

    if "application/json" in ctype:
        body = await request.json()
        if "is_open" in body:
            is_open_val = bool(body["is_open"])
        if body.get("time_limit_minutes") is not None:
            time_limit_val = int(body["time_limit_minutes"])
        if body.get("allow_review_answers") is not None:
            allow_review_val = bool(body["allow_review_answers"])
    else:
        form = await request.form()
        if "is_open" in form:
            is_open_val = str(form.get("is_open")).lower() in ("1", "true", "on", "yes")
        if form.get("time_limit_minutes") is not None:
            try:
                time_limit_val = int(form.get("time_limit_minutes") or 15)
            except ValueError:
                pass
        if "allow_review_answers" in form:
            allow_review_val = str(form.get("allow_review_answers")).lower() in ("1", "true", "on", "yes")
        if form.get("next_url"):
            next_url = str(form.get("next_url"))

    if is_open_val is None and time_limit_val is None and allow_review_val is None:
        current = get_exam_room_by_code(room_code)
        if current:
            is_open_val = not current.is_open

    updated = update_exam_room_settings(
        teacher_id=teacher.id, room_code=room_code, is_open=is_open_val,
        time_limit_minutes=time_limit_val, allow_review_answers=allow_review_val,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Không tìm thấy phòng thi.")

    if "application/json" in ctype or "application/json" in (request.headers.get("accept") or "").lower():
        return JSONResponse({
            "ok": True, "room_code": updated.room_code, "is_open": updated.is_open,
            "time_limit_minutes": updated.time_limit_minutes, "allow_review_answers": updated.allow_review_answers,
        })
    return RedirectResponse(url=next_url, status_code=303)


@router.post("/api/exam-rooms/{room_code}/delete")
def api_delete_exam_room(
    room_code: str,
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    teacher = _resolve_teacher_user(request, current_user)
    if teacher is None:
        raise HTTPException(status_code=401, detail="Vui lòng đăng nhập.")
    delete_exam_room(teacher.id, room_code)
    if "application/json" in (request.headers.get("accept") or "").lower():
        return JSONResponse({"ok": True})
    return RedirectResponse(url="/exam-rooms", status_code=303)


@router.get("/exam-rooms", response_class=HTMLResponse)
def teacher_exam_rooms_dashboard(
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    teacher = _resolve_teacher_user(request, current_user)
    if teacher is None:
        return RedirectResponse(url="/login?next=/exam-rooms", status_code=303)
    effective_vip, _ = resolve_effective_vip(request, teacher)
    return exam_templates.TemplateResponse(request=request, name="auth/exam_rooms.html", context={
        "brand_display": settings.BRAND_DISPLAY, "current_user": teacher,
        "effective_is_vip": effective_vip, "rooms_data": list_teacher_exam_rooms(teacher.id),
        "selected_room": None, "submissions": [], "base_url": str(request.base_url).rstrip("/"),
    })


@router.get("/exam-rooms/{room_code}", response_class=HTMLResponse)
def teacher_exam_room_detail_page(
    room_code: str,
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    teacher = _resolve_teacher_user(request, current_user)
    if teacher is None:
        return RedirectResponse(url=f"/login?next=/exam-rooms/{room_code}", status_code=303)
    effective_vip, _ = resolve_effective_vip(request, teacher)
    room, submissions = get_teacher_room_detail(teacher.id, room_code)
    if not room:
        return RedirectResponse(url="/exam-rooms", status_code=303)

    parsed_subs = [{"sub": s, "details": json.loads(s.details_json or "{}")} for s in submissions]
    avg_score = round(sum(s.score_10 for s in submissions) / len(submissions), 2) if submissions else 0.0
    max_score = round(max(s.score_10 for s in submissions), 2) if submissions else 0.0
    return exam_templates.TemplateResponse(request=request, name="auth/exam_rooms.html", context={
        "brand_display": settings.BRAND_DISPLAY, "current_user": teacher, "effective_is_vip": effective_vip,
        "rooms_data": list_teacher_exam_rooms(teacher.id), "selected_room": room, "submissions": parsed_subs,
        "avg_score": avg_score, "max_score": max_score,
        "pass_count": sum(1 for s in submissions if s.score_10 >= 5.0),
        "good_count": sum(1 for s in submissions if s.score_10 >= 8.0),
        "base_url": str(request.base_url).rstrip("/"),
    })


@router.get("/exam-rooms/{room_code}/export.csv")
def export_exam_room_csv(
    room_code: str,
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    teacher = _resolve_teacher_user(request, current_user)
    if teacher is None:
        raise HTTPException(status_code=401, detail="Vui lòng đăng nhập.")
    room, submissions = get_teacher_room_detail(teacher.id, room_code)
    if not room:
        raise HTTPException(status_code=404, detail="Không tìm thấy phòng thi.")

    buf = io.StringIO()
    buf.write("\ufeff")
    writer = csv.writer(buf)
    writer.writerow(["STT", "Họ và tên học sinh", "Lớp", "Số báo danh / Mã HS", "Điểm (Hệ 10)", "Số câu đúng", "Tổng số câu", "Thời gian làm bài (giây)", "Hình thức nộp", "Thời điểm nộp bài"])
    for idx, s in enumerate(submissions, start=1):
        writer.writerow([
            idx, s.student_name, s.student_class, s.student_code or "", s.score_10,
            s.correct_count, s.total_questions, s.duration_seconds,
            "Hết giờ tự thu" if s.auto_submitted else "Nộp chủ động",
            s.submitted_at.strftime("%d/%m/%Y %H:%M:%S") if s.submitted_at else "",
        ])
    return Response(
        content=buf.getvalue(), media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="BangDiem_{room.room_code}.csv"'},
    )


@router.get("/thi/{room_code}", response_class=HTMLResponse)
def student_exam_room_page(room_code: str, request: Request):
    room = get_exam_room_by_code(room_code)
    if not room:
        raise HTTPException(status_code=404, detail="Không tìm thấy Phòng Thi này. Vui lòng kiểm tra lại đường link.")
    ws = parse_room_worksheet(room)
    return exam_templates.TemplateResponse(request=request, name="exam_room_student.html", context={
        "brand_display": settings.BRAND_DISPLAY, "room": room, "worksheet": ws,
        "total_questions": count_worksheet_questions(ws), "speech_lang": detect_speech_lang(ws.book_series),
    })


@router.post("/api/exam-rooms/{room_code}/submit")
def api_submit_student_exam(room_code: str, payload: StudentExamSubmitPayload):
    result, err = grade_and_save_exam_submission(
        room_code=room_code, student_name=payload.student_name, student_class=payload.student_class,
        student_code=payload.student_code, answers=payload.answers,
        duration_seconds=payload.duration_seconds, auto_submitted=payload.auto_submitted,
    )
    if err or not result:
        return JSONResponse(status_code=400, content={"ok": False, "detail": err or "Không thể nộp bài lúc này."})
    return JSONResponse(content=result)
