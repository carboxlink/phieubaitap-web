"""
MÔ HÌNH DỮ LIỆU PHÒNG THI & GIAO BÀI TRỰC TUYẾN (`databases/core_users.db`)
==========================================================================
1. `ExamRoom` (`exam_rooms`): Lưu cấu hình bài thi do Giáo viên tạo (mã phòng,
   bản chụp đề JSON ~3KB, đồng hồ đếm ngược, trạng thái Ẩn/Hiện `is_open`).
2. `ExamSubmission` (`exam_submissions`): Lưu thông tin thí sinh (Họ tên, Lớp,
   Số báo danh) và toàn bộ bài làm + điểm số gửi về tài khoản Giáo viên.
"""
from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text

from core.user_db import UserBase, user_engine


class ExamRoom(UserBase):
    __tablename__ = "exam_rooms"

    id = Column(Integer, primary_key=True, index=True)
    room_code = Column(String(24), unique=True, index=True, nullable=False)
    teacher_id = Column(Integer, index=True, nullable=False)
    teacher_email = Column(String(255), index=True, nullable=False)
    teacher_name = Column(String(255), nullable=False, default="Giáo viên")
    school_name = Column(String(255), nullable=True)

    worksheet_id = Column(String(36), index=True, nullable=False)
    title = Column(String(255), nullable=False)
    book_series = Column(String(100), nullable=True)
    grade = Column(Integer, default=3)
    unit_name = Column(String(150), nullable=True)
    style = Column(String(50), default="standard")
    exam_code = Column(String(20), default="101")
    class_name = Column(String(100), nullable=True)

    # Cấu hình phòng thi chính thức
    time_limit_minutes = Column(Integer, default=15, nullable=False)
    is_open = Column(Boolean, default=True, nullable=False, index=True)
    allow_review_answers = Column(Boolean, default=True, nullable=False)
    note = Column(String(500), nullable=True)

    # Bản lưu cố định đề bài (~3KB JSON)
    worksheet_json = Column(Text, nullable=False)
    submission_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)


class ExamSubmission(UserBase):
    __tablename__ = "exam_submissions"

    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, index=True, nullable=False)
    room_code = Column(String(24), index=True, nullable=False)
    teacher_id = Column(Integer, index=True, nullable=False)

    # Thông tin học sinh điền trước khi bắt đầu tính giờ thi
    student_name = Column(String(255), nullable=False, index=True)
    student_class = Column(String(100), nullable=False, index=True)
    student_code = Column(String(80), nullable=True)

    # Kết quả chấm tự động & thời gian làm bài
    score_10 = Column(Float, default=0.0, nullable=False)
    correct_count = Column(Integer, default=0, nullable=False)
    total_questions = Column(Integer, default=0, nullable=False)
    duration_seconds = Column(Integer, default=0, nullable=False)
    auto_submitted = Column(Boolean, default=False, nullable=False)

    answers_json = Column(Text, nullable=True)
    details_json = Column(Text, nullable=True)
    submitted_at = Column(DateTime, default=datetime.utcnow, index=True)


def ensure_exam_room_tables() -> None:
    UserBase.metadata.create_all(bind=user_engine)
