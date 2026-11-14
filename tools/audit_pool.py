import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ai_engine.generator import load_question_pool, mix_worksheet_from_library

EXPECTED = {
    "Global Success": {"1": 16, "2": 16, "3": 20, "4": 20, "5": 20},
    "i-Learn Smart Start": {"1": 10, "2": 10, "3": 8, "4": 8, "5": 8},
    "Family and Friends": {"1": 6, "2": 6, "3": 12, "4": 12, "5": 12},
}

REQUIRED_POOLS = ["tracing_pool", "matching_pool", "mcq_pool", "fill_pool", "scramble_pool", "reading_pool"]

def run_audit():
    pools = load_question_pool()
    report = []
    report.append("=== BAO CAO KIEM TOAN KHO DE (DOC TU DATABASE - NGUON CHINH) ===")
    report.append(f"Tong so Unit hien co trong kho: {len(pools)}")

    # 1. Thong ke theo Bo sach & Khoi lop
    tree = {}
    for k in pools.keys():
        parts = k.split("|")
        if len(parts) == 3:
            b, g, u = parts[0], str(parts[1]), parts[2]
            tree.setdefault(b, {}).setdefault(g, []).append(u)

    report.append("\n1. DO PHU CHUONG TRINH:")
    missing_curriculums = []
    for book, grades in EXPECTED.items():
        for g, exp_count in grades.items():
            actual_units = tree.get(book, {}).get(g, [])
            status = "DU" if len(actual_units) >= exp_count else f"THIEU ({len(actual_units)}/{exp_count})"
            report.append(f"  - {book} | Lop {g}: {len(actual_units)}/{exp_count} Unit [{status}]")
            if len(actual_units) < exp_count:
                missing_curriculums.append(f"{book} Lop {g}: moi co {len(actual_units)}/{exp_count} -> {actual_units}")

    # Cac bo sach khac (Da ngon ngu)
    for book, grades in tree.items():
        if book not in EXPECTED:
            for g, units in grades.items():
                report.append(f"  - [Mo rong] {book} | Cap/Lop {g}: {len(units)} Unit ({', '.join(units)})")

    # 2. Kiem tra chi tiet tung cau hoi & Chay thu tron de A4 (Dry-run)
    errors = []
    warnings = []
    total_questions = 0

    for key, udata in pools.items():
        # Kiem tra du 6 nhom bai tap
        for p in REQUIRED_POOLS:
            items = udata.get(p, [])
            total_questions += len(items)
            if len(items) == 0:
                errors.append(f"[{key}] Trong nhom '{p}' (0 cau)")
            elif p != "reading_pool" and len(items) < 4:
                warnings.append(f"[{key}] Nhom '{p}' hoi it ({len(items)} cau)")

        # Kiem tra MCQ
        for idx, m in enumerate(udata.get("mcq_pool", [])):
            opts = m.get("options", [])
            c_idx = m.get("correct_option_index", -1)
            if len(opts) != 4 or not (0 <= c_idx < 4):
                errors.append(f"[{key}] MCQ #{idx+1} loi options/index")

        # Kiem tra Fill in the blank co cho trong ___ khong
        for idx, f in enumerate(udata.get("fill_pool", [])):
            if "___" not in f.get("sentence_with_blank", ""):
                errors.append(f"[{key}] Fill #{idx+1} thieu dau gach ngang '___'")

        # Kiem tra Scramble co dau '/' khong
        for idx, s in enumerate(udata.get("scramble_pool", [])):
            if "/" not in s.get("scrambled_text", ""):
                errors.append(f"[{key}] Scramble #{idx+1} thieu dau phan cach '/'")

        # Chay thu tron de thuc te (Dry-run mix_worksheet_from_library)
        parts = key.split("|")
        if len(parts) == 3:
            try:
                res = mix_worksheet_from_library(parts[0], int(parts[1]), parts[2])
                ws = res["worksheet"]
                ws_dict = ws.model_dump()
                if not any(ws_dict.values()):
                    errors.append(f"[{key}] Tron de thanh cong nhung thieu du lieu tren trang A4")
            except Exception as e:
                errors.append(f"[{key}] LOI CRASH KHI TRON DE: {str(e)}")

    report.append(f"\n2. TONG SO DU LIEU CAU HOI GOC: {total_questions} muc")
    report.append(f"3. KET QUA CHAY THU TRON DE (DRY-RUN {len(pools)} UNIT): {'100% THANH CONG (0 LOI)' if not errors else f'CO {len(errors)} LOI'}")

    if missing_curriculums:
        report.append("\n[!] DANH SACH KHOI LOP CHUA DU UNIT:")
        for m in missing_curriculums:
            report.append("  * " + m)

    if errors:
        report.append("\n[X] CHI TIET CAC LOI CAN SUA NGAY:")
        for e in errors[:30]:
            report.append("  * " + e)

    if warnings:
        report.append(f"\n[!] CANH BAO SO LUONG IT ({len(warnings)} muc):")
        for w in warnings[:20]:
            report.append("  * " + w)

    # Kiem tra cac file trong raw_pools xem co file nao chua duoc gop vao question_pool.json khong
    raw_dir = Path("data/raw_pools")
    if raw_dir.exists():
        raw_files = sorted([f.name for f in raw_dir.glob("*.json")])
        report.append(f"\n4. DANH SACH FILE TRONG data/raw_pools ({len(raw_files)} files):")
        report.append("  " + ", ".join(raw_files))

    full_text = "\n".join(report)
    Path("data/audit_report.txt").write_text(full_text, encoding="utf-8")
    print(full_text)

if __name__ == "__main__":
    run_audit()