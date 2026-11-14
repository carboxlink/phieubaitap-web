import json
from pathlib import Path

RAW_DIR = Path("data/raw_pools")
OUT_FILE = Path("data/question_pool.json")
POOL_KEYS = ["tracing_pool", "matching_pool", "mcq_pool", "fill_pool", "scramble_pool", "reading_pool"]

def unique_merge(existing_list: list, new_list: list) -> list:
    seen = {json.dumps(item, sort_keys=True, ensure_ascii=False) for item in existing_list}
    merged = list(existing_list)
    for item in new_list:
        sig = json.dumps(item, sort_keys=True, ensure_ascii=False)
        if sig not in seen:
            seen.add(sig)
            merged.append(item)
    return merged

def build_pool():
    master = {}
    files = sorted(RAW_DIR.rglob("*.json"))
    for f in files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            for unit_key, unit_val in data.items():
                if unit_key not in master:
                    master[unit_key] = {k: [] for k in POOL_KEYS}
                for pk in POOL_KEYS:
                    if pk in unit_val and isinstance(unit_val[pk], list):
                        master[unit_key][pk] = unique_merge(master[unit_key][pk], unit_val[pk])
        except Exception as e:
            print(f"[LOI FILE] {f}: {e}")

    OUT_FILE.write_text(json.dumps(master, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✔ Đã tổng hợp {len(master)} Unit từ {len(files)} file phân cấp ngôn ngữ vào {OUT_FILE}!")

if __name__ == "__main__":
    build_pool()