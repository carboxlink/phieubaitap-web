"""
DB ROUTER — ĐIỀU PHỐI KẾT NỐI TỚI DATABASE PHÂN CẤP (Sharded SQLite)
=====================================================================
databases/
├── core_system.db                 # users, worksheets (/q/...), transactions, site_settings
└── {lang}/{curriculum_slug}.db    # ngân hàng câu hỏi + cây Unit của 1 giáo trình

Module này là NGUỒN SỰ THẬT DUY NHẤT cho quy tắc "Sách nào -> file .db nào".
Dùng chung bởi:
  - ai_engine/generator.py      (đọc câu hỏi khi giáo viên chọn Ngôn ngữ + Giáo trình)
  - db_writer.py                (thêm / sửa câu hỏi — ghi thẳng vào database)
  - scripts/question_bank.py    (xuất / nhập / sao lưu kho đề)

DATABASE LÀ NGUỒN CHÍNH (từ 12/11/2026). data/question_pool.json đã được lưu trữ vào
data/archive/ và KHÔNG còn được đọc ở bất kỳ đâu. Muốn sửa câu hỏi: dùng db_writer.py
hoặc `python scripts/question_bank.py import <file.json>`.
"""
import json
import logging
import os
import sqlite3
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

log = logging.getLogger("db_router")

ROOT_DIR = Path(__file__).resolve().parent
# Cho phép trỏ sang thư mục khác (kiểm thử trên bản sao, không đụng dữ liệu thật)
DATABASES_DIR = Path(os.getenv("PBT_DATABASES_DIR", ROOT_DIR / "databases"))
SCHEMA_VERSION = "1"

# Tên section trong question_pool.json <-> tên section chuẩn trong bảng `questions`
SECTION_MAP = {
    "tracing_pool": "tracing",
    "matching_pool": "matching",
    "mcq_pool": "mcq",
    "fill_pool": "fill",
    "scramble_pool": "scramble",
    "reading_pool": "reading",
}
SECTION_MAP_REVERSE = {v: k for k, v in SECTION_MAP.items()}


@dataclass(frozen=True)
class ShardSpec:
    lang: str            # mã ISO: en, zh, ja, ko, vi
    slug: str            # tên file (không đuôi), vd: sgk_global_success
    display_name: str    # tên hiển thị trong báo cáo
    kind: str            # sgk | cert | book | grammar

    @property
    def path(self) -> Path:
        return DATABASES_DIR / self.lang / f"{self.slug}.db"

    @property
    def shard_id(self) -> str:
        return f"{self.lang}/{self.slug}"


# --------------------------------------------------------------------------
# DANH MỤC SHARD. Quy tắc đặt tên: {loại}_{tên_giáo_trình}
#   sgk_  = Sách giáo khoa Bộ GD&ĐT     cert_ = Chứng chỉ quốc tế
#   book_ = Giáo trình ngoài SGK         grammar_ = Chuyên đề chung / chưa phân loại
# --------------------------------------------------------------------------
SHARDS: Dict[str, ShardSpec] = {s.shard_id: s for s in [
    ShardSpec("en", "sgk_global_success", "Global Success", "sgk"),
    ShardSpec("en", "sgk_smart_start", "i-Learn Smart Start", "sgk"),
    ShardSpec("en", "sgk_family_and_friends", "Family and Friends", "sgk"),
    ShardSpec("en", "sgk_friends_global", "Friends Plus / Friends Global", "sgk"),
    ShardSpec("en", "cert_cambridge", "Cambridge (Starters, Movers, Flyers, KET, PET)", "cert"),
    ShardSpec("en", "cert_ielts", "IELTS", "cert"),
    ShardSpec("en", "cert_toeic", "TOEIC", "cert"),
    ShardSpec("en", "cert_toefl", "TOEFL (Primary / Junior)", "cert"),
    ShardSpec("en", "grammar_general", "Ngữ pháp / Chuyên đề chung (chưa phân loại)", "grammar"),
    ShardSpec("zh", "cert_hsk", "Tiếng Trung HSK & Hán Ngữ", "cert"),
    ShardSpec("ja", "book_minna_no_nihongo", "Tiếng Nhật Minna no Nihongo", "book"),
    ShardSpec("ko", "cert_topik", "Tiếng Hàn Tổng Hợp & TOPIK", "cert"),
    ShardSpec("vi", "sgk_ket_noi_tri_thuc", "Tiếng Việt Tiểu Học (Kết Nối Tri Thức)", "sgk"),
]}

FALLBACK_SHARD = SHARDS["en/grammar_general"]

# Tên sách CHÍNH XÁC trên giao diện -> shard. (Bộ ETS được tách theo tên unit, xem resolve_shard)
_BOOK_TO_SHARD = {
    "Global Success": "en/sgk_global_success",
    "i-Learn Smart Start": "en/sgk_smart_start",
    "Family and Friends": "en/sgk_family_and_friends",
    "Friends Plus": "en/sgk_friends_global",
    "Friends Global": "en/sgk_friends_global",
    "Tiếng Trung HSK & Hán Ngữ": "zh/cert_hsk",
    "Tiếng Nhật Minna no Nihongo": "ja/book_minna_no_nihongo",
    "Tiếng Hàn Tổng Hợp & TOPIK": "ko/cert_topik",
    "Tiếng Việt Tiểu Học (Kết Nối Tri Thức)": "vi/sgk_ket_noi_tri_thuc",
}

# Từ khóa nhận diện khi tên sách không khớp chính xác (thứ tự = ưu tiên)
_KEYWORD_RULES: List[Tuple[Tuple[str, ...], str]] = [
    (("toeic",), "en/cert_toeic"),
    (("toefl",), "en/cert_toefl"),
    (("ielts",), "en/cert_ielts"),
    (("cambridge", "starters", "movers", "flyers", "ket", "pet"), "en/cert_cambridge"),
    (("global success",), "en/sgk_global_success"),
    (("smart start",), "en/sgk_smart_start"),
    (("family and friends",), "en/sgk_family_and_friends"),
    (("friends plus", "friends global"), "en/sgk_friends_global"),
    (("hsk", "hán ngữ", "trung"), "zh/cert_hsk"),
    (("minna", "nhật", "jlpt"), "ja/book_minna_no_nihongo"),
    (("topik", "hàn"), "ko/cert_topik"),
    (("tiếng việt", "kết nối tri thức"), "vi/sgk_ket_noi_tri_thuc"),
]


def resolve_shard(book_series: str, unit_name: str = "") -> ShardSpec:
    """Sách (+ tên unit) -> shard. Không bao giờ trả None: chưa phân loại -> grammar_general."""
    book = (book_series or "").strip()
    if book in _BOOK_TO_SHARD:
        return SHARDS[_BOOK_TO_SHARD[book]]
    # Bộ sách gộp nhiều chứng chỉ (vd "Luyện Thi TOEIC & TOEFL"): tên UNIT quyết định.
    # Bỏ qua từ khóa <= 3 ký tự (ket/pet) ở tên unit để tránh khớp nhầm "basket", "pocket"...
    unit_l = (unit_name or "").lower()
    for kw, sid in _KEYWORD_RULES[:4]:
        if any(k in unit_l for k in kw if len(k) > 3):
            return SHARDS[sid]
    book_l = book.lower()
    for kw, sid in _KEYWORD_RULES:
        if any(k in book_l for k in kw):
            return SHARDS[sid]
    return FALLBACK_SHARD


# --------------------------------------------------------------------------
# KẾT NỐI
# --------------------------------------------------------------------------
def connect_shard(spec: ShardSpec, readonly: bool = True) -> sqlite3.Connection:
    """Mở kết nối tới 1 shard. Mặc định CHỈ ĐỌC để app không thể ghi nhầm vào kho đề."""
    if readonly:
        con = sqlite3.connect(f"file:{spec.path.as_posix()}?mode=ro", uri=True, check_same_thread=False)
    else:
        spec.path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(spec.path)
    con.row_factory = sqlite3.Row
    return con


def connect_for(book_series: str, unit_name: str = "") -> Optional[sqlite3.Connection]:
    """Giáo viên chọn Ngôn ngữ + Giáo trình -> trả về kết nối tới đúng file .db (hoặc None nếu chưa build)."""
    spec = resolve_shard(book_series, unit_name)
    return connect_shard(spec) if spec.path.exists() else None


def built_shards() -> List[ShardSpec]:
    return [s for s in SHARDS.values() if s.path.exists()]


# --------------------------------------------------------------------------
# CACHE CHỈ MỤC UNIT (nhẹ: ~239 dòng) — tự làm mới khi file .db thay đổi
# --------------------------------------------------------------------------
_lock = threading.Lock()
_index_cache: Dict[str, object] = {"sig": None, "keys": []}


def _shards_signature() -> tuple:
    return tuple((s.shard_id, s.path.stat().st_mtime_ns) for s in built_shards())


def shards_ready() -> bool:
    return bool(built_shards())


def list_pool_keys() -> List[str]:
    """Danh sách 'book|grade|unit' có câu hỏi, theo thứ tự pool_order trong database."""
    if not shards_ready():
        log.error("Không tìm thấy database câu hỏi trong %s — kho đề trống!", DATABASES_DIR)
        return []
    sig = _shards_signature()
    with _lock:
        if _index_cache["sig"] == sig:
            return list(_index_cache["keys"])  # type: ignore[arg-type]
    rows: List[Tuple[int, str]] = []
    for spec in built_shards():
        con = connect_shard(spec)
        try:
            for r in con.execute("SELECT pool_order, book_series, level, unit_name FROM units "
                                 "WHERE question_count > 0"):
                rows.append((r["pool_order"], f'{r["book_series"]}|{r["level"]}|{r["unit_name"]}'))
        finally:
            con.close()
    keys = [k for _, k in sorted(rows)]
    with _lock:
        _index_cache.update(sig=sig, keys=keys)
    return list(keys)


def load_unit_pool(book_series: str, grade, unit_name: str) -> Optional[dict]:
    """
    Lấy ngân hàng câu hỏi của 1 unit dưới dạng:
    {"tracing_pool": [...], "matching_pool": [...], ..., "reading_pool": [...]}
    -> generator.mix_worksheet_from_library() dùng lại nguyên vẹn, không cần sửa logic trộn đề.
    Trả về None nếu unit chưa có trong database.
    """
    level = str(grade)
    con = connect_for(book_series, unit_name)
    if con is None:
        return None
    try:
        unit = con.execute("SELECT id FROM units WHERE book_series=? AND level=? AND unit_name=?",
                           (book_series, level, unit_name)).fetchone()
        if unit is None:
            return None
        pool = {k: [] for k in SECTION_MAP}
        for r in con.execute("SELECT section, payload_json FROM questions WHERE unit_id=? "
                             "ORDER BY section, position", (unit["id"],)):
            pool[SECTION_MAP_REVERSE[r["section"]]].append(json.loads(r["payload_json"]))
        return pool
    finally:
        con.close()


def export_pool() -> Dict[str, dict]:
    """Toàn bộ kho đề {'book|grade|unit': pool} theo thứ tự pool_order (dùng để sao lưu / xuất file)."""
    return {k: load_unit_pool(*k.split("|", 2)) for k in list_pool_keys()}
