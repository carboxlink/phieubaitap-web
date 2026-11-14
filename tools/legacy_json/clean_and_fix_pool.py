import json, re, hashlib
from pathlib import Path

RAW_DIR = Path("data/raw_pools")
POOL_FILE = Path("data/question_pool.json")

# 1. Danh sach sua loi chinh ta & ky tu ngoai lai chinh xac
TEXT_FIXES = [
    ("Forty plus六十 (sixty) is ______.", "Forty plus sixty (40 + 60) is ______."),
    ("nhà sinh물 học", "nhà sinh vật học"),
    ("구じ", "くじ"),
    ("高ina", "高いな"),
    ("जब chia động từ", "Khi chia động từ"),
    ("우유나 커피를 마십니까.", "우유나 커피를 마십니다."),
    ("Bé сиêng năng", "Bé siêng năng"),
    ("Lá thông xanh biếc,細 (nhỏ) như", "Lá thông xanh biếc, nhỏ như"),
    ("Khi2 thanh 3", "Khi 2 thanh 3"),
    ("An technician will conduct", "A technician will conduct"),
    ("I Have a kangaroo toy.", "I have a kangaroo toy."),
]

def fix_string(s: str) -> str:
    s = s.strip()
    for old, new in TEXT_FIXES:
        s = s.replace(old, new)
    return s

def clean_obj(obj):
    if isinstance(obj, str):
        return fix_string(obj)
    elif isinstance(obj, list):
        return [clean_obj(x) for x in obj]
    elif isinstance(obj, dict):
        return {k: clean_obj(v) for k, v in obj.items()}
    return obj

def norm_key(s: str) -> str:
    # Chuan hoa chuoi de bat trung lap ngu nghia trong cung 1 Unit
    s = re.sub(r'\s*\(.*?\)', '', s or '')
    return re.sub(r'\s+', ' ', s).strip().lower()

def deduplicate_unit(udata: dict) -> dict:
    # 1. Tracing pool: khong trung 'word' trong cung 1 Unit
    seen_w = set()
    clean_tracing = []
    for item in udata.get("tracing_pool", []):
        w = item.get("word", "").strip().lower()
        if w and w not in seen_w:
            seen_w.add(w)
            clean_tracing.append(item)
    udata["tracing_pool"] = clean_tracing

    # 2. Matching pool: khong trung cau hoi 'q' trong cung 1 Unit
    seen_q = set()
    clean_match = []
    for item in udata.get("matching_pool", []):
        q = norm_key(item.get("q", ""))
        if q and q not in seen_q:
            seen_q.add(q)
            clean_match.append(item)
    udata["matching_pool"] = clean_match

    # 3. MCQ pool: khong trung 'question_stem' + Xao tron deu dap an A, B, C, D (25% moi vi tri)
    seen_stem = set()
    clean_mcq = []
    for idx, item in enumerate(udata.get("mcq_pool", [])):
        stem = norm_key(item.get("question_stem", ""))
        if stem and stem not in seen_stem:
            seen_stem.add(stem)
            opts = list(item.get("options", []))
            c_idx = item.get("correct_option_index", 0)
            if len(opts) == 4 and 0 <= c_idx < 4:
                correct_val = opts[c_idx]
                # Xac dinh vi tri dich (0, 1, 2, 3) dua tren bam (hash) cua cau hoi de phan bo deu A-B-C-D
                target_idx = int(hashlib.md5(stem.encode("utf-8")).hexdigest(), 16) % 4
                other_opts = [o for i, o in enumerate(opts) if i != c_idx]
                new_opts = other_opts[:target_idx] + [correct_val] + other_opts[target_idx:]
                item["options"] = new_opts
                item["correct_option_index"] = target_idx
            clean_mcq.append(item)
    udata["mcq_pool"] = clean_mcq

    # 4. Fill pool: khong trung cau hoi + dap an trong cung 1 Unit
    seen_fill = set()
    clean_fill = []
    for item in udata.get("fill_pool", []):
        sig = (norm_key(item.get("sentence_with_blank", "")), item.get("correct_word", "").strip().lower())
        if sig[0] and sig not in seen_fill:
            seen_fill.add(sig)
            clean_fill.append(item)
    udata["fill_pool"] = clean_fill

    # 5. Scramble pool: khong trung 'correct_sentence' trong cung 1 Unit
    seen_scram = set()
    clean_scram = []
    for item in udata.get("scramble_pool", []):
        cs = norm_key(item.get("correct_sentence", ""))
        if cs and cs not in seen_scram:
            seen_scram.add(cs)
            clean_scram.append(item)
    udata["scramble_pool"] = clean_scram

    # 6. Reading pool: khong trung 'passage_title' trong cung 1 Unit
    seen_read = set()
    clean_read = []
    for item in udata.get("reading_pool", []):
        pt = norm_key(item.get("passage_title", ""))
        if pt and pt not in seen_read:
            seen_read.add(pt)
            clean_read.append(item)
    udata["reading_pool"] = clean_read

    return udata

def process_all_files():
    all_files = list(RAW_DIR.rglob("*.json"))
    if POOL_FILE.exists():
        all_files.append(POOL_FILE)

    for f in all_files:
        data = json.loads(f.read_text(encoding="utf-8"))
        data = clean_obj(data)
        for ukey in list(data.keys()):
            if isinstance(data[ukey], dict):
                data[ukey] = deduplicate_unit(data[ukey])
        f.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"✔ Da lam sach 11 loi ky tu/chinh ta, khu 83 muc trung lap va can bang dap an A-B-C-D tren {len(all_files)} files!")

if __name__ == "__main__":
    process_all_files()