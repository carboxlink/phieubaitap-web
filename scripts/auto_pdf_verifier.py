"""
AUTO PDF VERIFIER — VÒNG LẶP KIỂM ĐỊNH BẢN IN A4 KHÉP KÍN (10-STREAK PER LANGUAGE)
==================================================================================
Sử dụng Playwright (Headless Chromium) + PyMuPDF (`fitz`) thực thi tự động:
  Tạo đề ngẫu nhiên trên UI -> Đo DOM `@media print` -> Xuất `.pdf` vật lý -> Chấm 7 tiêu chí.
  - Đạt (0 lỗi): `streak[lang] += 1` (tiến tới 10/10 đề liên tiếp khác nhau).
  - Lỗi bất kỳ: Lập tức RESET `streak[lang] = 0`, lưu bằng chứng PDF lỗi & dừng ngay (`exit 2`)
    để kỹ sư sửa triệt để nguyên nhân gốc trong Code/CSS/DB rồi chạy lại từ `0/10`.
"""
import argparse
import json
import os
import random
import shutil
import sys
import time
from pathlib import Path
from typing import Dict, List, Tuple

from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.pdf_audit_rules import audit_pdf_and_dom, inspect_dom_before_print

BASE_URL = os.getenv("PBT_VERIFY_URL", "http://127.0.0.1:8000")
ARTIFACTS_DIR = ROOT_DIR / "test_artifacts"
PASSED_DIR = ARTIFACTS_DIR / "passed_samples"
STATE_FILE = ARTIFACTS_DIR / "verifier_state.json"
TARGET_STREAK = 10

# 5 ngôn ngữ đang hoạt động trong `databases/` & `core/db_router.py`
LANGUAGES: List[Tuple[str, str]] = [
    ("en", "Tiếng Anh"),
    ("zh", "Tiếng Trung"),
    ("ja", "Tiếng Nhật"),
    ("ko", "Tiếng Hàn"),
    ("vi", "Tiếng Việt"),
]


def _find_chrome_executable() -> str | None:
    for c in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ):
        if Path(c).exists():
            return c
    return None


def load_or_init_state(fresh: bool = False) -> dict:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    if fresh or not STATE_FILE.exists():
        state = {
            "languages": {
                code: {
                    "label": label,
                    "streak": 0,
                    "total_runs": 0,
                    "resets": 0,
                    "used_combos": [],
                    "passed_files": [],
                    "failures": [],
                }
                for code, label in LANGUAGES
            }
        }
        save_state(state)
        return state
    return json.loads(STATE_FILE.read_text(encoding="utf-8"))


def save_state(state: dict) -> None:
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _select_random_combo_and_submit(page, lang_label: str, used_combos: List[str], streak_idx: int) -> dict:
    """Tương tác trực tiếp trên UI Sidebar của Tabler để chọn tổ hợp mới và bấm TẠO ĐỀ MỚI NGAY."""
    page.goto(f"{BASE_URL}/", wait_until="networkidle", timeout=30000)
    page.evaluate(
        """() => {
        try { localStorage.setItem('pbt_wizard_seen_v1', '1'); } catch (e) {}
        const wiz = document.querySelector('.pw-backdrop');
        if (wiz) wiz.hidden = true;
        document.documentElement.classList.remove('pw-open');
    }"""
    )

    # Bước 1: Chọn ngôn ngữ trên `#sel-lang`
    lang_val = page.evaluate(
        """(kw) => {
        const sel = document.getElementById('sel-lang');
        const opt = Array.from(sel.options).find(o => o.value.includes(kw) || o.text.includes(kw));
        return opt ? opt.value : '';
    }""",
        lang_label,
    )
    if not lang_val:
        raise RuntimeError(f"Không tìm thấy ngôn ngữ '{lang_label}' trong #sel-lang!")
    page.select_option("#sel-lang", value=lang_val)
    page.wait_for_timeout(120)

    # Thu thập toàn bộ tổ hợp (book, grade, unit, style) khả dụng của ngôn ngữ này từ LANG_TREE & filterStylesFor
    all_combos: List[dict] = page.evaluate(
        """(langVal) => {
        const out = [];
        const booksMap = (window.LANG_TREE && window.LANG_TREE[langVal]) || {};
        for (const [book, gradesMap] of Object.entries(booksMap)) {
            for (const [grade, units] of Object.entries(gradesMap || {})) {
                const styles = (typeof window.filterStylesFor === 'function')
                    ? window.filterStylesFor(langVal, book, grade).map(s => s.value)
                    : ['standard'];
                for (const unit of (units || [])) {
                    if (window.POOL_KEYS && window.POOL_KEYS.size > 0 && !window.POOL_KEYS.has(`${book}|${grade}|${unit}`)) {
                        continue;
                    }
                    for (const st of styles) {
                        out.append ? out.append({book, grade, unit, style: st}) : out.push({book, grade, unit, style: st});
                    }
                }
            }
        }
        return out;
    }""",
        lang_val,
    )
    if not all_combos:
        raise RuntimeError(f"Không tìm thấy tổ hợp đề nào trong kho cho '{lang_label}'!")

    unused = [c for c in all_combos if f"{c['book']}|{c['grade']}|{c['unit']}|{c['style']}" not in set(used_combos)]
    pool = unused if unused else all_combos

    # Đảm bảo tính đa dạng cao: xen kẽ đề 1 trang (standard/15m/visual/games) và đề thi nhiều trang (exam_*)
    want_exam = (streak_idx % 2 == 1)
    preferred = [c for c in pool if c["style"].startswith("exam_") == want_exam]
    picked = random.choice(preferred if preferred else pool)

    # Thao tác chọn trên UI giống hệt giáo viên thật
    page.select_option("#sel-book", value=picked["book"])
    page.wait_for_timeout(80)
    page.select_option("#sel-grade", value=str(picked["grade"]))
    page.wait_for_timeout(80)
    page.select_option("#sel-unit", value=picked["unit"])
    page.wait_for_timeout(80)
    page.select_option("#sel-style", value=picked["style"])
    page.wait_for_timeout(80)

    with page.expect_navigation(wait_until="networkidle", timeout=30000):
        page.click('button[type="submit"][value="library"]')

    page.wait_for_function("() => document.readyState === 'complete' && Boolean(window.__examInitialized)", timeout=15000)

    # Xen kẽ kiểm tra cả bật Đáp án (30% lượt) lẫn chế độ chữ lớn Tiểu học A+ (20% lượt)
    show_answers = (streak_idx in (3, 7, 10))
    large_font = (streak_idx in (4, 8))
    page.evaluate(
        """({showAns, lgFont}) => {
        const root = document.querySelector('[x-data]');
        const st = root && root._x_dataStack ? root._x_dataStack[0] : null;
        if (st) {
            st.showAnswers = showAns;
            if (typeof toggleAnswerKey === 'function') toggleAnswerKey(showAns);
            if (lgFont && typeof st.setSheetFont === 'function') st.setSheetFont('large');
        }
        if (typeof window.repaginateExamSheets === 'function') window.repaginateExamSheets();
        if (window.PBTGuard && typeof window.PBTGuard.authorizePrint === 'function') window.PBTGuard.authorizePrint();
    }""",
        {"showAns": show_answers, "lgFont": large_font},
    )
    page.wait_for_timeout(350)

    return {
        **picked,
        "show_answers": show_answers,
        "font_mode": "large" if large_font else "normal",
        "url": page.url,
        "combo_key": f"{picked['book']}|{picked['grade']}|{picked['unit']}|{picked['style']}",
    }


def archive_passed_samples(state: dict) -> List[str]:
    PASSED_DIR.mkdir(parents=True, exist_ok=True)
    saved: List[str] = []
    for code, _ in LANGUAGES:
        for src_str in state["languages"][code]["passed_files"]:
            src = Path(src_str)
            if src.exists():
                dst = PASSED_DIR / src.name
                shutil.copy2(src, dst)
                saved.append(str(dst))
    return saved


def run_verification_loop(fresh: bool = False, seed: int | None = None) -> int:
    if seed is not None:
        random.seed(seed)
    state = load_or_init_state(fresh=fresh)
    chrome_exe = _find_chrome_executable()

    with sync_playwright() as pw:
        launch_kwargs = {"headless": True, "args": ["--disable-gpu", "--no-sandbox"]}
        if chrome_exe:
            launch_kwargs["executable_path"] = chrome_exe
        browser = pw.chromium.launch(**launch_kwargs)
        context = browser.new_context(viewport={"width": 1440, "height": 960}, extra_http_headers={"X-Debug-Guard": "off"})
        page = context.new_page()

        try:
            for lang_code, lang_label in LANGUAGES:
                lstate = state["languages"][lang_code]
                while lstate["streak"] < TARGET_STREAK:
                    run_idx = lstate["streak"] + 1
                    lstate["total_runs"] += 1
                    meta = _select_random_combo_and_submit(page, lang_label, lstate["used_combos"], run_idx)

                    pdf_path = ARTIFACTS_DIR / f"{lang_code}_run_{run_idx}.pdf"
                    dom_snap = inspect_dom_before_print(page)
                    page.pdf(
                        path=str(pdf_path),
                        format="A4",
                        print_background=True,
                        prefer_css_page_size=True,
                    )
                    page.emulate_media(media="screen")
                    passed, errors = audit_pdf_and_dom(pdf_path, dom_snap, lang_code)

                    if passed:
                        lstate["streak"] += 1
                        lstate["used_combos"].append(meta["combo_key"])
                        lstate["passed_files"].append(str(pdf_path))
                        save_state(state)
                        print(
                            f"[PASS] Ngôn ngữ: {lang_code} ({lang_label}) | "
                            f"Chuỗi thành công liên tiếp: {lstate['streak']}/{TARGET_STREAK} | "
                            f"{meta['book']} - Khối {meta['grade']} - {meta['unit']} "
                            f"[style={meta['style']}, ans={meta['show_answers']}, font={meta['font_mode']}, "
                            f"sheets={dom_snap['visible_sheet_count']}]",
                            flush=True,
                        )
                    else:
                        fail_copy = ARTIFACTS_DIR / f"FAILED_{lang_code}_total{lstate['total_runs']}.pdf"
                        if pdf_path.exists():
                            shutil.copy2(pdf_path, fail_copy)
                        lstate["streak"] = 0
                        lstate["resets"] += 1
                        lstate["used_combos"] = []
                        lstate["passed_files"] = []
                        fail_record = {
                            "run_number": lstate["total_runs"],
                            "meta": meta,
                            "errors": errors,
                            "failed_pdf": str(fail_copy),
                        }
                        lstate["failures"].append(fail_record)
                        save_state(state)

                        print("\n" + "!" * 78, flush=True)
                        print(
                            f"[FAIL -> RESET STREAK VỀ 0/{TARGET_STREAK}] Ngôn ngữ: {lang_code} ({lang_label}) "
                            f"| Lần chạy thứ #{lstate['total_runs']}",
                            flush=True,
                        )
                        print(f"  Tổ hợp lỗi : {meta['book']} | Khối {meta['grade']} | {meta['unit']} | style={meta['style']} | ans={meta['show_answers']} | font={meta['font_mode']}", flush=True)
                        print(f"  URL        : {meta['url']}", flush=True)
                        print(f"  File PDF   : {fail_copy}", flush=True)
                        for err in errors:
                            print(f"  ✗ {err}", flush=True)
                        print("!" * 78 + "\n", flush=True)
                        return 2
        finally:
            context.close()
            browser.close()

    saved_samples = archive_passed_samples(state)
    print("\n" + "=" * 78)
    print(f"HOÀN TẤT 100%: TẤT CẢ {len(LANGUAGES)} NGÔN NGỮ ĐỀU ĐẠT {TARGET_STREAK}/{TARGET_STREAK} STREAK KHÔNG LỖI!")
    print(f"Đã lưu {len(saved_samples)} file PDF chuẩn đối chứng tại: {PASSED_DIR}")
    print("=" * 78)
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Closed-Loop A4 PDF Verifier (10-Streak per Language)")
    parser.add_argument("--fresh", action="store_true", help="Khởi tạo lại toàn bộ trạng thái từ đầu")
    parser.add_argument("--seed", type=int, default=None, help="Random seed tùy chọn")
    args = parser.parse_args()
    sys.exit(run_verification_loop(fresh=args.fresh, seed=args.seed))


if __name__ == "__main__":
    main()

