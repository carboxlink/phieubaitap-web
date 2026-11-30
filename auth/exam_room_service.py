"""
NGHIỆP VỤ PHÒNG THI & GIAO BÀI TRỰC TUYẾN (`auth/exam_room_service.py`)
=======================================================================
Xử lý tạo phòng thi, bật/tắt (Ẩn/Hiện) bài thi theo ý Giáo viên, chấm bài
tự động 100% ở Backend và lưu kết quả vào tài khoản của Giáo viên.
"""
import json
import re
import secrets
from typing import Any, Dict, List, Optional, Tuple

from ai_engine.schemas import WorksheetSchema as WorksheetContent
from ai_engine.service import get_worksheet_by_id, load_mock_worksheet
from auth.exam_room_models import ExamRoom, ExamSubmission, ensure_exam_room_tables
from core.user_db import User, UserSessionLocal

_LETTERS = ["A", "B", "C", "D"]


def _norm_ans(val: str) -> str:
    clean = re.sub(r"[.!?,;:]+$", "", (val or "").strip().lower())
    return re.sub(r"\s+", " ", clean)


def _generate_room_code() -> str:
    alphabet = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"
    return "THI" + "".join(secrets.choice(alphabet) for _ in range(5))


def parse_room_worksheet(room: ExamRoom) -> WorksheetContent:
    try:
        return WorksheetContent.model_validate_json(room.worksheet_json)
    except Exception:
        _, ws = get_worksheet_by_id(room.worksheet_id)
        return ws or load_mock_worksheet()


def count_worksheet_questions(ws: WorksheetContent) -> int:
    total = (
        len(ws.matching_section or [])
        + len(ws.mcq_section or [])
        + len((ws.fill_blank_section.questions if ws.fill_blank_section else []) or [])
        + len(ws.scramble_section or [])
    )
    if ws.reading_section and ws.reading_section.questions:
        total += len(ws.reading_section.questions)
    return total


def create_exam_room(
    teacher: User, worksheet_id: str, title: str = "", style: str = "standard",
    exam_code: str = "101", class_name: str = "", time_limit_minutes: int = 15,
    is_open: bool = True, allow_review_answers: bool = True, note: str = "",
) -> ExamRoom:
    ensure_exam_room_tables()
    wid = (worksheet_id or "8f2a9").strip()[:36]
    resolved_id, ws_obj = get_worksheet_by_id(wid)
    if ws_obj is None:
        ws_obj, resolved_id = load_mock_worksheet(), "8f2a9"

    clean_title = (title or ws_obj.worksheet_title or "Đề kiểm tra trực tuyến").strip()[:240]
    ws_obj.worksheet_title = clean_title
    clean_class = (class_name or teacher.default_class or "").strip()[:100]
    clean_note = (note or "").strip()[:480]
    limit_min = max(0, min(180, int(time_limit_minutes if time_limit_minutes is not None else 15)))

    db = UserSessionLocal()
    try:
        code = _generate_room_code()
        while db.query(ExamRoom).filter(ExamRoom.room_code == code).first() is not None:
            code = _generate_room_code()

        room = ExamRoom(
            room_code=code, teacher_id=teacher.id, teacher_email=teacher.email,
            teacher_name=(teacher.full_name or teacher.email or "Giáo viên").strip()[:150],
            school_name=(teacher.school_name or "").strip()[:200] or None,
            worksheet_id=resolved_id, title=clean_title, book_series=ws_obj.book_series,
            grade=int(ws_obj.grade or 3), unit_name=ws_obj.unit_topic,
            style=(style or "standard").strip()[:50], exam_code=(exam_code or "101").strip()[:20],
            class_name=clean_class or None, time_limit_minutes=limit_min, is_open=bool(is_open),
            allow_review_answers=bool(allow_review_answers), note=clean_note or None,
            worksheet_json=ws_obj.model_dump_json(), submission_count=0,
        )
        db.add(room)
        db.commit()
        db.refresh(room)
        db.expunge(room)
        return room
    finally:
        db.close()


def get_exam_room_by_code(room_code: str) -> Optional[ExamRoom]:
    ensure_exam_room_tables()
    clean_code = (room_code or "").strip().upper()[:24]
    if not clean_code:
        return None
    db = UserSessionLocal()
    try:
        room = db.query(ExamRoom).filter(ExamRoom.room_code == clean_code).first()
        if room:
            db.expunge(room)
        return room
    finally:
        db.close()


def update_exam_room_settings(
    teacher_id: int,
    room_code: str,
    is_open: Optional[bool] = None,
    time_limit_minutes: Optional[int] = None,
    allow_review_answers: Optional[bool] = None,
) -> Optional[ExamRoom]:
    ensure_exam_room_tables()
    clean_code = (room_code or "").strip().upper()[:24]
    db = UserSessionLocal()
    try:
        room = db.query(ExamRoom).filter(ExamRoom.room_code == clean_code, ExamRoom.teacher_id == teacher_id).first()
        if not room:
            return None
        if is_open is not None:
            room.is_open = bool(is_open)
        if time_limit_minutes is not None:
            room.time_limit_minutes = max(0, min(180, int(time_limit_minutes)))
        if allow_review_answers is not None:
            room.allow_review_answers = bool(allow_review_answers)
        db.commit()
        db.refresh(room)
        db.expunge(room)
        return room
    finally:
        db.close()


def delete_exam_room(teacher_id: int, room_code: str) -> bool:
    ensure_exam_room_tables()
    clean_code = (room_code or "").strip().upper()[:24]
    db = UserSessionLocal()
    try:
        room = db.query(ExamRoom).filter(ExamRoom.room_code == clean_code, ExamRoom.teacher_id == teacher_id).first()
        if not room:
            return False
        db.query(ExamSubmission).filter(ExamSubmission.room_id == room.id).delete()
        db.delete(room)
        db.commit()
        return True
    finally:
        db.close()


def _grade_worksheet_answers(ws: WorksheetContent, sub: Dict[str, Dict[str, str]]) -> Tuple[int, int, Dict[str, Any]]:
    details: Dict[str, Dict[str, Any]] = {"matching": {}, "mcq": {}, "fill": {}, "scramble": {}, "reading": {}}
    total, correct = 0, 0

    sub_match = sub.get("matching") or {}
    for pair in ws.matching_section:
        qid, expected = str(pair.id), (pair.correct_match_letter or "").strip().upper()
        given = (sub_match.get(qid) or "").strip().upper()
        ok = bool(given and given == expected)
        total += 1
        correct += int(ok)
        details["matching"][qid] = {"prompt": pair.left_column_word, "is_correct": ok, "expected": expected, "given": given}

    sub_mcq = sub.get("mcq") or {}
    for q in ws.mcq_section:
        qid = str(q.id)
        expected = _LETTERS[max(0, min(len(_LETTERS) - 1, int(q.correct_option_index)))]
        given = (sub_mcq.get(qid) or "").strip().upper()
        ok = bool(given and given == expected)
        total += 1
        correct += int(ok)
        details["mcq"][qid] = {"prompt": q.question_stem, "is_correct": ok, "expected": expected, "given": given, "explanation_vi": q.explanation_vi}

    sub_fill = sub.get("fill") or {}
    for item in ws.fill_blank_section.questions:
        qid, expected = str(item.id), item.correct_word.strip()
        given = (sub_fill.get(qid) or "").strip()
        ok = bool(given and _norm_ans(given) == _norm_ans(expected))
        total += 1
        correct += int(ok)
        details["fill"][qid] = {"prompt": item.sentence_with_blank, "is_correct": ok, "expected": expected, "given": given}

    sub_scram = sub.get("scramble") or {}
    for item in ws.scramble_section:
        qid, expected = str(item.id), item.correct_sentence.strip()
        given = (sub_scram.get(qid) or "").strip()
        ok = bool(given and _norm_ans(given) == _norm_ans(expected))
        total += 1
        correct += int(ok)
        details["scramble"][qid] = {"prompt": item.scrambled_text, "is_correct": ok, "expected": expected, "given": given}

    if ws.reading_section:
        sub_read = sub.get("reading") or {}
        for rq in ws.reading_section.questions:
            qid, expected = str(rq.id), rq.answer.strip()
            given = (sub_read.get(qid) or "").strip()
            ok = bool(given and (_norm_ans(given) == _norm_ans(expected) or (len(_norm_ans(given)) >= 4 and _norm_ans(given) in _norm_ans(expected))))
            total += 1
            correct += int(ok)
            details["reading"][qid] = {"prompt": rq.question, "is_correct": ok, "expected": expected, "given": given}

    return total, correct, details


def grade_and_save_exam_submission(
    room_code: str,
    student_name: str,
    student_class: str,
    student_code: str,
    answers: Dict[str, Dict[str, str]],
    duration_seconds: int = 0,
    auto_submitted: bool = False,
) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    ensure_exam_room_tables()
    clean_code = (room_code or "").strip().upper()[:24]
    clean_name = (student_name or "").strip()[:150]
    clean_class = (student_class or "").strip()[:80]
    clean_scode = (student_code or "").strip()[:60]

    if len(clean_name) < 2:
        return None, "Vui lòng nhập đầy đủ Họ và tên học sinh trước khi nộp bài."
    if not clean_class:
        return None, "Vui lòng nhập tên Lớp của em (ví dụ: 6A1, 3B...)."

    db = UserSessionLocal()
    try:
        room = db.query(ExamRoom).filter(ExamRoom.room_code == clean_code).first()
        if not room:
            return None, "Không tìm thấy phòng thi này. Vui lòng kiểm tra lại đường link từ Giáo viên."
        if not room.is_open:
            return None, "Phòng thi này hiện đã được Giáo viên tạm khóa hoặc kết thúc nhận bài."

        ws = parse_room_worksheet(room)
        total, correct, details = _grade_worksheet_answers(ws, answers or {})
        score_10 = round((correct / total) * 10.0, 2) if total > 0 else 0.0
        dur = max(0, min(86400, int(duration_seconds or 0)))

        rec = ExamSubmission(
            room_id=room.id, room_code=room.room_code, teacher_id=room.teacher_id,
            student_name=clean_name, student_class=clean_class, student_code=clean_scode or None,
            score_10=score_10, correct_count=correct, total_questions=total, duration_seconds=dur,
            auto_submitted=bool(auto_submitted),
            answers_json=json.dumps(answers or {}, ensure_ascii=False),
            details_json=json.dumps(details, ensure_ascii=False),
        )
        db.add(rec)
        room.submission_count = int(room.submission_count or 0) + 1
        db.commit()
        db.refresh(rec)

        return {
            "ok": True, "submission_id": rec.id, "room_code": room.room_code,
            "student_name": rec.student_name, "student_class": rec.student_class,
            "student_code": rec.student_code or "", "score_10": score_10,
            "correct": correct, "total": total, "duration_seconds": dur,
            "auto_submitted": bool(auto_submitted),
            "allow_review_answers": bool(room.allow_review_answers),
            "details": details if room.allow_review_answers else {},
        }, None
    finally:
        db.close()


def list_teacher_exam_rooms(teacher_id: int) -> List[Dict[str, Any]]:
    ensure_exam_room_tables()
    db = UserSessionLocal()
    try:
        rooms = db.query(ExamRoom).filter(ExamRoom.teacher_id == teacher_id).order_by(ExamRoom.created_at.desc(), ExamRoom.id.desc()).all()
        out = []
        for r in rooms:
            subs = db.query(ExamSubmission).filter(ExamSubmission.room_id == r.id).all()
            avg_score = round(sum(s.score_10 for s in subs) / len(subs), 2) if subs else None
            max_score = round(max(s.score_10 for s in subs), 2) if subs else None
            db.expunge(r)
            out.append({"room": r, "total_submissions": len(subs), "avg_score": avg_score, "max_score": max_score})
        return out
    finally:
        db.close()


def get_teacher_room_detail(teacher_id: int, room_code: str) -> Tuple[Optional[ExamRoom], List[ExamSubmission]]:
    ensure_exam_room_tables()
    clean_code = (room_code or "").strip().upper()[:24]
    db = UserSessionLocal()
    try:
        room = db.query(ExamRoom).filter(ExamRoom.room_code == clean_code, ExamRoom.teacher_id == teacher_id).first()
        if not room:
            return None, []
        subs = db.query(ExamSubmission).filter(ExamSubmission.room_id == room.id).order_by(ExamSubmission.submitted_at.desc(), ExamSubmission.id.desc()).all()
        db.expunge(room)
        for s in subs:
            db.expunge(s)
        return room, subs
    finally:
        db.close()
