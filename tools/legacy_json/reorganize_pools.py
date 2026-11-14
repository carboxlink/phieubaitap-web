import json, shutil
from pathlib import Path

RAW_DIR = Path("data/raw_pools")
POOL_FILE = Path("data/question_pool.json")
POOL_KEYS = ["tracing_pool", "matching_pool", "mcq_pool", "fill_pool", "scramble_pool", "reading_pool"]

BOOK_META = {
    "Global Success": ("en", "🇬🇧 Tiếng Anh", "global_success"),
    "i-Learn Smart Start": ("en", "🇬🇧 Tiếng Anh", "ilearn_smart_start"),
    "Family and Friends": ("en", "��🇧 Tiếng Anh", "family_and_friends"),
    "Tiếng Trung HSK & Hán Ngữ": ("zh", "🇨🇳 Tiếng Trung", "hsk_han_ngu"),
    "Tiếng Nhật Minna no Nihongo": ("ja", "🇯🇵 Tiếng Nhật", "minna_no_nihongo"),
    "Tiếng Hàn Tổng Hợp & TOPIK": ("ko", "🇰🇷 Tiếng Hàn", "topik_so_cap"),
    "Tiếng Việt Tiểu Học (Kết Nối Tri Thức)": ("vi", "🇻🇳 Tiếng Việt", "ket_noi_tri_thuc"),
}

def unique_merge(existing_list: list, new_list: list) -> list:
    seen = {json.dumps(item, sort_keys=True, ensure_ascii=False) for item in existing_list}
    merged = list(existing_list)
    for item in new_list:
        sig = json.dumps(item, sort_keys=True, ensure_ascii=False)
        if sig not in seen:
            seen.add(sig)
            merged.append(item)
    return merged

def reorganize():
    # B1: Đọc toàn bộ các file JSON hiện có để không sót dữ liệu nào
    master = {}
    all_json_files = list(RAW_DIR.rglob("*.json"))
    if POOL_FILE.exists():
        all_json_files.append(POOL_FILE)

    for f in all_json_files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            for unit_key, unit_val in data.items():
                if "|" not in unit_key or not isinstance(unit_val, dict):
                    continue
                if unit_key not in master:
                    master[unit_key] = {k: [] for k in POOL_KEYS}
                for pk in POOL_KEYS:
                    if pk in unit_val and isinstance(unit_val[pk], list):
                        master[unit_key][pk] = unique_merge(master[unit_key][pk], unit_val[pk])
        except Exception as e:
            print(f"Bỏ qua {f}: {e}")

    # B2: Phân nhóm theo (lang_code, book_slug, grade)
    grouped = {}
    for unit_key, unit_val in master.items():
        parts = unit_key.split("|")
        if len(parts) != 3:
            continue
        book, grade, unit_name = parts[0], str(parts[1]), parts[2]
        lang_code, lang_label, book_slug = BOOK_META.get(book, ("other", "🌐 Ngôn ngữ khác", "custom"))
        grouped.setdefault((lang_code, book_slug, grade), {})[unit_key] = unit_val

    # B3: Xóa các file lẻ nằm phẳng trong data/raw_pools
    for old_file in RAW_DIR.glob("*.json"):
        old_file.unlink()

    # B4: Ghi ra cấu trúc thư mục mới: data/raw_pools/<lang>/<book_slug>/grade_<X>.json
    for (lang_code, book_slug, grade), content in sorted(grouped.items()):
        target_dir = RAW_DIR / lang_code / book_slug
        target_dir.mkdir(parents=True, exist_ok=True)
        out_path = target_dir / f"grade_{grade}.json"
        out_path.write_text(json.dumps(content, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"✔ Đã tạo chuẩn: {out_path} ({len(content)} Unit)")

if __name__ == "__main__":
    reorganize()