"""
PDF & DOM AUDIT RULES — BỘ 7 TIÊU CHÍ CHẤM ĐIỂM BẢN IN A4 VẬT LÝ (PyMuPDF + Playwright)
Kiểm định kích thước A4, chống trang trắng, chống tràn/cắt chữ, đủ câu đa trang, đủ A-D, sạch UI web & Font đa ngữ.
"""
import re
from pathlib import Path
from typing import Dict, List, Tuple

import pymupdf as fitz

A4_WIDTH_PT = 595.28
A4_HEIGHT_PT = 841.89
A4_TOLERANCE_PT = 2.0
MIN_EDGE_MARGIN_PT = 15.0

FORBIDDEN_DATA_RE = re.compile(
    r"(\[object Object\]|\bundefined\b|\bnull\b|\bNaN\b|(?:^|[\s:(\[])None(?:$|[\s).,;:\]]))",
    re.MULTILINE,
)
RAW_HTML_LEAK_RE = re.compile(
    r"(<\s*/?\s*(?:p|br|div|span|strong|em|b|i|u|table|tr|td|ul|ol|li|script|style)\b[^>]*>|&nbsp;|&quot;|&#39;|&lt;|&gt;|&amp;)",
    re.IGNORECASE,
)
WEB_UI_LEAK_PHRASES = (
    "TẠO ĐỀ MỚI NGAY",
    "Chọn Môn học",
    "Chọn Bộ sách / Giáo trình",
    "In Phiếu / Xuất PDF",
    "Quay lại đề trước",
    "Xem bản Markdown cho AI",
    "Tóm tắt học liệu",
    "Học liệu & Phiếu bài tập cùng chuyên đề",
    "Quảng cáo tài trợ",
    "Đóng dấu bản quyền",
    "Chuyển đổi thử nghiệm:",
)
HEADER_NAME_TOKENS = ("Họ và tên", "Full name", "Name:", "姓名:", "氏名", "성명")
HEADER_CLASS_TOKENS = (
    "Lớp:",
    "Class:",
    "Candidate No.",
    "Registration No.",
    "Centre / Candidate No.",
    "准考证号:",
    "考号:",
    "受験番号:",
    "수험번호:",
)
SCRIPT_VALIDATORS = {
    "en": re.compile(r"[A-Za-z]{3,}"),
    "zh": re.compile(r"[\u4e00-\u9fff]"),
    "ja": re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]"),
    "ko": re.compile(r"[\uac00-\ud7af]"),
    "vi": re.compile(r"[ăâđêôơưáàảãạấầẩẫậắằẳẵặếềểễệốồổỗộớờởỡợứừửữự]", re.IGNORECASE),
}
TOFU_CHARS = ("\ufffd", "\u25a1", "\u25af", "\ufffe", "\x00")
WATERMARK_SNIPPETS = ("phieubaitap.net", "hệ thống tạo phiếu bài tập")


def inspect_dom_before_print(page) -> dict:
    """Đo đạc DOM dưới chế độ `@media print` ngay trước khi gọi `page.pdf()`."""
    page.emulate_media(media="print")
    page.evaluate("window.dispatchEvent(new Event('beforeprint'));")
    page.wait_for_timeout(180)
    snap = page.evaluate(
        """() => {
        const visSheets = Array.from(document.querySelectorAll('#a4-sheets-wrapper > .sheet'))
            .filter(s => getComputedStyle(s).display !== 'none');
        const sheetMetrics = visSheets.map((sh, idx) => {
            const sr = sh.getBoundingClientRect();
            const body = sh.querySelector(':scope > .a4-body');
            const foot = sh.querySelector(':scope > .a4-footer-bar');
            const kids = body ? Array.from(body.children).filter(c => getComputedStyle(c).display !== 'none') : [];
            const bodyBottom = kids.length ? Math.max(...kids.map(c => c.getBoundingClientRect().bottom)) : sr.top;
            const footTop = (foot && getComputedStyle(foot).display !== 'none') ? foot.getBoundingClientRect().top : sr.bottom;
            return {
                pageIndex: idx + 1,
                clientW: Math.round(sh.clientWidth),
                scrollW: Math.round(sh.scrollWidth),
                clientH: Math.round(sh.clientHeight),
                scrollH: Math.round(sh.scrollHeight),
                footerOverlapPx: Math.max(0, Math.round(bodyBottom - footTop - 2)),
            };
        });

        const examSheets = visSheets.filter(s => s.id !== 'answer-key-sheet' && !s.classList.contains('ak-cont-sheet'));
        const splitViolations = [];
        const mcqViolations = [];
        const anchors = [];
        let totalQuestions = 0;

        examSheets.forEach((sh, sIdx) => {
            const sr = sh.getBoundingClientRect();
            const qItems = sh.querySelectorAll('.ex-mcq-item, .ex-scram-item, .ex-read-box, .ex-trace-item, .exam-tf-item, tr[data-ans], [data-ans]');
            const counted = new Set();
            qItems.forEach(it => {
                if (it.closest('[data-ans]') && it.closest('[data-ans]') !== it) return;
                counted.add(it);
                const r = it.getBoundingClientRect();
                if (r.height > 0 && (r.top < sr.top - 2 || r.bottom > sr.bottom + 2)) {
                    splitViolations.push(`Sheet ${sIdx + 1}: item tràn biên dọc (${Math.round(r.top)}..${Math.round(r.bottom)} vs ${Math.round(sr.top)}..${Math.round(sr.bottom)})`);
                }
            });
            totalQuestions += counted.size;

            sh.querySelectorAll('.ex-mcq-item, [data-choice]').forEach((m, mIdx) => {
                if (m.tagName === 'TR') return; // bảng nối cột A-B không phải MCQ 4 lựa chọn
                const choiceSpec = (m.getAttribute('data-choice') || 'ABCD').trim();
                const expectedLen = choiceSpec.length || 4;
                const optWrap = m.querySelector('.ex-mcq-options, .mcq-options');
                if (optWrap) {
                    const opts = Array.from(optWrap.children).map(c => (c.innerText || '').trim());
                    if (opts.length < expectedLen) {
                        mcqViolations.push(`Sheet ${sIdx + 1} MCQ #${mIdx + 1}: chỉ có ${opts.length}/${expectedLen} phương án`);
                    }
                    opts.forEach((ot, oi) => {
                        const stripped = ot.replace(/^(?:\\([A-D1-4]\\)|[A-D1-4][.)]|[①②③④])\\s*/i, '').trim();
                        if (!stripped) {
                            mcqViolations.push(`Sheet ${sIdx + 1} MCQ #${mIdx + 1}: phương án thứ ${oi + 1} bị trống nội dung ('${ot}')`);
                        }
                    });
                }
            });

            sh.querySelectorAll('.ws-section').forEach(sec => {
                const txtLines = (sec.innerText || '').split('\\n').map(x => x.trim()).filter(x => x.length >= 8);
                if (txtLines.length) {
                    anchors.push(txtLines[txtLines.length - 1].slice(0, 28).trim());
                }
            });
        });

        const chromeVisible = Array.from(document.querySelectorAll('header.navbar, aside.edtech-sidebar, .geo-top-wrap, .geo-topic-cluster'))
            .filter(el => getComputedStyle(el).display !== 'none')
            .map(el => el.tagName + '.' + el.className.split(' ')[0]);

        return {
            visible_sheet_count: visSheets.length,
            exam_sheet_count: examSheets.length,
            sheet_metrics: sheetMetrics,
            total_questions: totalQuestions,
            split_violations: splitViolations,
            mcq_violations: mcqViolations,
            anchors: anchors.slice(-6),
            chrome_visible_in_print: chromeVisible,
        };
    }"""
    )
    page.emulate_media(media=None)
    return snap


def _is_watermark_line(text: str) -> bool:
    low = text.strip().lower()
    return any(w in low for w in WATERMARK_SNIPPETS)


def _strip_boilerplate(page_text: str) -> str:
    lines = []
    for raw in page_text.splitlines():
        s = raw.strip()
        if not s or _is_watermark_line(s):
            continue
        if re.match(r"^(Trang|Page|Đáp án — Trang)\s+\d+\s*/\s*\d+$", s, re.IGNORECASE):
            continue
        if "Official Practice Test Paper" in s or "Quét QR nghe phát âm" in s:
            continue
        lines.append(s)
    return "\n".join(lines)


def audit_pdf_and_dom(pdf_path: Path, dom_snap: dict, lang_code: str) -> Tuple[bool, List[str]]:
    """Chạy đủ 7 bài kiểm tra chất lượng trên DOM + file PDF vật lý. Trả về `(passed, errors)`."""
    errors: List[str] = []

    if dom_snap.get("chrome_visible_in_print"):
        errors.append(f"[Tiêu chí 6 - Print CSS] Thành phần web không ẩn khi in: {dom_snap['chrome_visible_in_print']}")

    for sm in dom_snap.get("sheet_metrics", []):
        pno = sm["pageIndex"]
        if sm["scrollH"] > sm["clientH"] + 2:
            errors.append(f"[Tiêu chí 3 - DOM Overflow] Tờ .sheet #{pno} tràn dọc: scrollHeight={sm['scrollH']} > clientHeight={sm['clientH']}+2")
        if sm["scrollW"] > sm["clientW"] + 2:
            errors.append(f"[Tiêu chí 3 - DOM Overflow] Tờ .sheet #{pno} tràn ngang: scrollWidth={sm['scrollW']} > clientWidth={sm['clientW']}+2")
        if sm["footerOverlapPx"] > 2:
            errors.append(f"[Tiêu chí 3 - Footer Collision] Tờ .sheet #{pno} nội dung đè lên footer {sm['footerOverlapPx']}px")

    for sv in dom_snap.get("split_violations", []):
        errors.append(f"[Tiêu chí 5 - Split Item] {sv}")
    for mv in dom_snap.get("mcq_violations", []):
        errors.append(f"[Tiêu chí 5 - MCQ Options] {mv}")

    if dom_snap.get("total_questions", 0) < 4:
        errors.append(f"[Tiêu chí 4 - Question Count] Số câu trên DOM quá ít ({dom_snap.get('total_questions')})")

    doc = fitz.open(str(pdf_path))
    try:
        pdf_pages = len(doc)
        expected_pages = int(dom_snap.get("visible_sheet_count", 0))
        if pdf_pages == 0:
            return False, ["[Tiêu chí 1] File PDF rỗng (0 trang)!"]

        # Tiêu chí 2: Không dư trang trắng / trang rác so với số tờ .sheet
        if pdf_pages != expected_pages:
            errors.append(
                f"[Tiêu chí 2 - Extra/Orphan Page] Số trang PDF ({pdf_pages}) != số tờ .sheet hiển thị ({expected_pages})"
            )

        all_pages_text: List[str] = []
        for idx, p in enumerate(doc):
            pno = idx + 1
            w, h = p.rect.width, p.rect.height
            # Tiêu chí 1: Chuẩn khổ giấy A4
            if abs(w - A4_WIDTH_PT) >= A4_TOLERANCE_PT or abs(h - A4_HEIGHT_PT) >= A4_TOLERANCE_PT:
                errors.append(f"[Tiêu chí 1 - Khổ A4] Trang {pno} sai kích thước: {w:.2f}x{h:.2f}pt (chuẩn 595.28x841.89pt)")

            raw_txt = p.get_text("text")
            all_pages_text.append(raw_txt)
            substantive = _strip_boilerplate(raw_txt)
            if len(substantive) < 25:
                errors.append(f"[Tiêu chí 2 - Blank/Orphan Page] Trang {pno} gần như trống rỗng ({len(substantive)} ký tự nội dung)")

            # Tiêu chí 3: Kiểm tra Bounding Box sát mép giấy (< 15pt) & đè khối văn bản
            pdict = p.get_text("dict")
            line_boxes: List[Tuple[float, float, float, float, str, int]] = []
            for b_idx, blk in enumerate(pdict.get("blocks", [])):
                if blk.get("type") != 0:
                    continue
                for ln in blk.get("lines", []):
                    ltxt = "".join(sp.get("text", "") for sp in ln.get("spans", [])).strip()
                    if not ltxt or _is_watermark_line(ltxt):
                        continue
                    x0, y0, x1, y1 = ln["bbox"]
                    if x0 < MIN_EDGE_MARGIN_PT or y0 < MIN_EDGE_MARGIN_PT or x1 > (w - MIN_EDGE_MARGIN_PT) or y1 > (h - MIN_EDGE_MARGIN_PT):
                        errors.append(
                            f"[Tiêu chí 3 - PDF Margin Clip] Trang {pno} chữ tràn sát mép giấy (<{MIN_EDGE_MARGIN_PT}pt): "
                            f"bbox=({x0:.1f},{y0:.1f},{x1:.1f},{y1:.1f}) '{ltxt[:35]}'"
                        )
                    line_boxes.append((x0, y0, x1, y1, ltxt, b_idx))

            for i in range(len(line_boxes)):
                ax0, ay0, ax1, ay1, atxt, ablk = line_boxes[i]
                for j in range(i + 1, len(line_boxes)):
                    bx0, by0, bx1, by1, btxt, bblk = line_boxes[j]
                    if ablk == bblk:
                        continue
                    ix = min(ax1, bx1) - max(ax0, bx0)
                    iy = min(ay1, by1) - max(ay0, by0)
                    if ix > 10.0 and iy > 5.0:
                        min_h = max(1.0, min(ay1 - ay0, by1 - by0))
                        if iy / min_h > 0.48:
                            errors.append(
                                f"[Tiêu chí 3 - Overlapping Text] Trang {pno} hai khối chữ đè nhau: '{atxt[:25]}' vs '{btxt[:25]}'"
                            )
                            break

            # Tiêu chí 7: Không lỗi Font / ký tự Tofu
            for ch in TOFU_CHARS:
                if ch in raw_txt:
                    errors.append(f"[Tiêu chí 7 - Font/Tofu] Trang {pno} xuất hiện ký tự lỗi font U+{ord(ch):04X}")

        full_text = "\n".join(all_pages_text)
        norm_full = re.sub(r"\s+", " ", full_text)

        # Tiêu chí 4: Đối chiếu các câu cuối của từng phần trên DOM phải nằm đầy đủ trong PDF
        compact_full = re.sub(r"\s+", "", full_text)
        for anc in dom_snap.get("anchors", []):
            norm_anc = re.sub(r"\s+", " ", anc).strip()
            compact_anc = re.sub(r"\s+", "", norm_anc[:18])
            if len(norm_anc) >= 8 and norm_anc[:18] not in norm_full and compact_anc not in compact_full:
                errors.append(f"[Tiêu chí 4 - Truncated Content] Mất nội dung câu trong PDF: không thấy '{norm_anc[:28]}'")

        # Tiêu chí 5: Quét dữ liệu rác None/null/undefined/NaN/HTML thô
        m_bad = FORBIDDEN_DATA_RE.search(full_text)
        if m_bad:
            errors.append(f"[Tiêu chí 5 - Bad Data Token] Xuất hiện chuỗi lỗi dữ liệu '{m_bad.group(0).strip()}' trong PDF")
        m_html = RAW_HTML_LEAK_RE.search(full_text)
        if m_html:
            errors.append(f"[Tiêu chí 5 - Raw HTML Leak] Thẻ/entity HTML thô chưa parse trong PDF: '{m_html.group(0)}'")

        # Tiêu chí 6: Không rò rỉ giao diện Web & Trang 1 phải đủ Header
        for ui_tok in WEB_UI_LEAK_PHRASES:
            if ui_tok in norm_full:
                errors.append(f"[Tiêu chí 6 - Web UI Leak] Nút/khung web '{ui_tok}' lọt vào bản in PDF!")

        p1_norm = re.sub(r"\s+", " ", all_pages_text[0])
        if not any(t in p1_norm for t in HEADER_NAME_TOKENS) or not any(t in p1_norm for t in HEADER_CLASS_TOKENS):
            errors.append(f"[Tiêu chí 6 - Missing Print Header] Trang 1 thiếu dòng Họ tên / Lớp trên Header: '{p1_norm[:140]}'")

        # Tiêu chí 7: Đúng bảng chữ cái ngôn ngữ mục tiêu
        validator = SCRIPT_VALIDATORS.get(lang_code)
        if validator and not validator.search(full_text):
            errors.append(f"[Tiêu chí 7 - Encoding] Không tìm thấy ký tự ngôn ngữ '{lang_code}' trong văn bản PDF")
    finally:
        doc.close()

    return (len(errors) == 0), errors

