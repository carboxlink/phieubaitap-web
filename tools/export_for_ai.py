import csv, json, sqlite3, sys, zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import db_router  # noqa: E402  (kho đề: DATABASE là nguồn chính)

DB_FILE = Path("databases/core_system.db")
OUT_DIR = Path("exports_for_ai")
OUT_DIR.mkdir(exist_ok=True)

def export_all():
    pools = db_router.export_pool()

    # 1. Xuat file CSV bang phang (AI & Excel doc cuc nhanh)
    csv_path = OUT_DIR / "all_questions_audit.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Book_Series", "Grade", "Unit", "Pool_Type", "Item_No", "Question_or_Word", "Options_or_Phonetic", "Correct_Answer", "Explanation_or_Hint"])

        for key, udata in pools.items():
            parts = key.split("|")
            book, grade, unit = (parts + ["", "", ""])[:3]

            for idx, item in enumerate(udata.get("tracing_pool", []), 1):
                writer.writerow([book, grade, unit, "1_tracing", idx, item.get("word",""), item.get("phonetic",""), item.get("meaning_vi",""), item.get("image_keyword","")])

            for idx, item in enumerate(udata.get("matching_pool", []), 1):
                writer.writerow([book, grade, unit, "2_matching", idx, item.get("q",""), "", item.get("a",""), ""])

            for idx, item in enumerate(udata.get("mcq_pool", []), 1):
                opts = item.get("options", [])
                c_idx = item.get("correct_option_index", 0)
                ans = opts[c_idx] if 0 <= c_idx < len(opts) else "ERR_INDEX"
                writer.writerow([book, grade, unit, "3_mcq", idx, item.get("question_stem",""), " | ".join(opts), ans, item.get("explanation_vi","")])

            for idx, item in enumerate(udata.get("fill_pool", []), 1):
                writer.writerow([book, grade, unit, "4_fill", idx, item.get("sentence_with_blank",""), "", item.get("correct_word",""), f"Hint: {item.get('first_letter_hint','')}"])

            for idx, item in enumerate(udata.get("scramble_pool", []), 1):
                writer.writerow([book, grade, unit, "5_scramble", idx, item.get("scrambled_text",""), "", item.get("correct_sentence",""), ""])

            for idx, item in enumerate(udata.get("reading_pool", []), 1):
                qs = " // ".join([f"Q{q.get('id')}: {q.get('question')} -> A: {q.get('answer')}" for q in item.get("questions", [])])
                writer.writerow([book, grade, unit, "6_reading", idx, item.get("passage_title",""), item.get("passage_text",""), qs, ""])

    # 2. Xuat SQLite Database (worksheet_saas.db) + bang question_pool ra file .sql
    sql_path = OUT_DIR / "database_full_dump.sql"
    with sql_path.open("w", encoding="utf-8") as sf:
        sf.write("-- DUMP TU WORKSHEET_SAAS.DB\n")
        if DB_FILE.exists():
            conn = sqlite3.connect(str(DB_FILE))
            for line in conn.iterdump():
                sf.write(f"{line}\n")
            conn.close()

        # Tao them 1 DB tam chua toan bo question_pool de xuat SQL chuan
        mem_conn = sqlite3.connect(":memory:")
        cur = mem_conn.cursor()
        cur.execute("CREATE TABLE question_bank (unit_key TEXT, book TEXT, grade TEXT, unit TEXT, pool_type TEXT, content_json TEXT);")
        for key, udata in pools.items():
            parts = (key.split("|") + ["", "", ""])[:3]
            for ptype, items in udata.items():
                for it in items:
                    cur.execute("INSERT INTO question_bank VALUES (?, ?, ?, ?, ?, ?);", (key, parts[0], parts[1], parts[2], ptype, json.dumps(it, ensure_ascii=False)))
        mem_conn.commit()
        sf.write("\n-- DUMP TOAN BO KHO CAU HOI (QUESTION_BANK TABLE)\n")
        for line in mem_conn.iterdump():
            if "question_bank" in line:
                sf.write(f"{line}\n")
        mem_conn.close()

    # 3. Ghi bản sao kho đề (xuất từ database) ra JSON và đóng gói ZIP
    json_copy = OUT_DIR / "question_pool.json"
    json_copy.write_text(json.dumps(pools, ensure_ascii=False, indent=1), encoding="utf-8")

    zip_path = OUT_DIR / "phieubaitap_audit_bundle.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(csv_path, arcname="all_questions_audit.csv")
        zf.write(sql_path, arcname="database_full_dump.sql")
        if json_copy.exists():
            zf.write(json_copy, arcname="question_pool.json")
        for extra in ["data/curriculum_blueprint.json", "data/sgk_catalog.json", "data/audit_report.txt"]:
            ep = Path(extra)
            if ep.exists():
                zf.write(ep, arcname=ep.name)

    print(f"✔ Da xuat thanh cong:")
    print(f"  1. {csv_path} ({csv_path.stat().st_size // 1024} KB) -> Tot nhat de dinh kem cho AI hoac mo bang Excel")
    print(f"  2. {json_copy} ({json_copy.stat().st_size // 1024} KB) -> File JSON kho de goc")
    print(f"  3. {sql_path} ({sql_path.stat().st_size // 1024} KB) -> File SQL Database Dump")
    print(f"  4. {zip_path} ({zip_path.stat().st_size // 1024} KB) -> Goi nen tat ca trong 1")

if __name__ == "__main__":
    export_all()