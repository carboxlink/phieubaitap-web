/* =============================================================================
   NGÔN NGỮ TỜ ĐỀ — chữ in trên thân đề thi phải đúng thứ tiếng của đề thật.
   - Loại bỏ câu có thân tiếng Việt khỏi đề thi ngoại ngữ (trước khi đánh số).
   - Gỡ chú nghĩa tiếng Việt trong ngoặc "(xe buýt)" khỏi TỜ ĐỀ (tờ đáp án giữ).
   - Đề zh/ja/ko: gỡ thêm phiên âm Latin trong ngoặc "(watashi)"; HSK 1–2 giữ Pinyin.
   - Đề quốc tế: nhãn thí sinh / ô đánh giá (Khiên Cambridge, Điểm trích đoạn...)
     theo đúng thứ tiếng và quy chế của từng kỳ thi.
   ============================================================================= */

const VI_LETTER_RE = /[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]/i;
// Không chứa á/à/é/è/ó/ò/ú/ù/í/ì để KHÔNG khớp nhầm dấu thanh Pinyin (nǐ hǎo, xièxie) hay từ mượn "café"
const VI_STRICT_RE = /[ăằắẳẵặâầấẩẫậđêềếểễệôồốổỗộơờớởỡợưừứửữựảãạẻẽẹỉĩịỏõọủũụỳỷỹỵ]/i;
const PAREN_RE = /\s*[（(]([^()（）]*)[)）]/g;
const CJK_RE = /[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af\u1100-\u11ff]/;
const LATIN_RE = /[A-Za-z\u00c0-\u024f]/;

const VI_PLAIN_SYL = new Set(("con anh em trai gai voi cao nhanh bao xa tham gia qua ngon lon quay xem ti vi " +
    "doanh thu xin ga po ma lai xi a ba yo chi me bo ong").split(" "));
const EN_LOOKALIKE = new Set(["a", "ti", "ma", "yo", "me", "em", "con", "po"]);
function _isPlainVietnamese(inner) {
    const toks = inner.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
    const words = toks.filter(t => !/^\d+$/.test(t));
    return words.length > 0 && words.every(t => VI_PLAIN_SYL.has(t)) && words.some(t => !EN_LOOKALIKE.has(t));
}

function stripVietnameseGloss(text, paperLang) {
    if (!text || !/[()（）]/.test(text)) return text;
    const cjkPaper = paperLang === "zh" || paperLang === "ja" || paperLang === "ko";
    const MARK = "\u0000";
    const out = text.replace(PAREN_RE, (m, inner) => {
        if (VI_LETTER_RE.test(inner) || _isPlainVietnamese(inner)) return MARK;
        if (cjkPaper && LATIN_RE.test(inner) && !CJK_RE.test(inner) && !/^\s*[A-Da-d]\s*$/.test(inner)) return MARK;
        return m;
    });
    return out.replace(/([.!?。！？…])\u0000\s*[.。]/g, "$1").replace(/\u0000/g, "");
}

function examPaperLang(style, isViSubject) {
    if (style === "exam_hsk12") return "zh-py";
    if (EXAM_PAPER_LANG[style]) return EXAM_PAPER_LANG[style];
    if ((style === "exam_term" || style === "exam_thpt") && !isViSubject) return "en";
    return null;
}

/** Bỏ hẳn các câu có lời dẫn/phương án viết bằng tiếng Việt khỏi đề thi ngoại ngữ. */
function pruneVietnameseExamItems(sheet, style, isViSubject) {
    const lang = examPaperLang(style, isViSubject);
    if (!lang || !sheet) return;
    Array.from(sheet.querySelectorAll(".ws-section")).forEach(sec => {
        const passage = sec.querySelector(".ex-read-passage");
        if (passage && VI_STRICT_RE.test((passage.textContent || "").replace(PAREN_RE, " "))) {
            sec.remove();
            return;
        }
        Array.from(sec.querySelectorAll("[data-ans]")).forEach(item => {
            const clone = item.cloneNode(true);
            clone.querySelectorAll(".first-letter-hint, .trace-meaning-wrap, button").forEach(e => e.remove());
            const withoutParens = (clone.textContent || "").replace(PAREN_RE, " ");
            if (VI_STRICT_RE.test(withoutParens)) item.remove();
        });
        if (sec.querySelectorAll("[data-ans]").length === 0) sec.remove();
    });
}

function stripGlossOnPaper(sheet, paperLang) {
    const skip = ".ws-header, .exam-official-header, #vn-exam-box, .a4-footer-bar, script, style, .no-strip";
    const walker = document.createTreeWalker(sheet, NodeFilter.SHOW_TEXT, {
        acceptNode: n => (n.parentElement && n.parentElement.closest(skip)) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT,
    });
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    let changed = 0;
    nodes.forEach(n => {
        const v = stripVietnameseGloss(n.nodeValue, paperLang);
        if (v === n.nodeValue) return;
        if (!/\p{L}/u.test(v)) {
            const rest = (n.parentElement.textContent || "").replace(n.nodeValue, "");
            if ((rest.match(/\p{L}/gu) || []).length <= 2) return;
        }
        n.nodeValue = v; changed++;
    });
    return changed;
}

function _keepOriginal(el, prop) {
    if (!el) return null;
    const key = "orig" + prop;
    if (!(key in el.dataset)) el.dataset[key] = el[prop];
    return el.dataset[key];
}
function _restore(el, prop) {
    if (el && ("orig" + prop) in el.dataset) el[prop] = el.dataset["orig" + prop];
}

function localizeIntlPaperHeader(sheet, lang, total, style) {
    const student = document.getElementById("ws-student-line");
    const wb = document.getElementById("wordbank-label");
    const badge = document.getElementById("exam-code-label");
    const brand = document.getElementById("ws-brand-line");
    const L = lang && EXAM_PAPER_LABELS[lang.slice(0, 2)];
    const wasIntl = sheet.classList.contains("exam-intl-paper");
    if (L) [student, wb, badge].forEach(el => _keepOriginal(el, "innerText"));
    sheet.classList.toggle("exam-intl-paper", !!L);
    if (brand) brand.classList.toggle("exam-intl-hide", !!L && brand.innerText.includes("...."));
    window.examCodeLabel = L ? "" : "MÃ ĐỀ: ";
    if (!L) {
        if (wasIntl) {
            const letter = badge ? (badge.innerText.match(/[A-C]\s*$/) || ["A"])[0].trim() : "A";
            [student, wb, badge].forEach(el => _restore(el, "innerText"));
            if (badge) badge.innerText = "MÃ ĐỀ: " + letter;
        }
        return;
    }

    const dots = "..................................................";
    if (student) {
        const clsLab = style === "exam_toeic" ? "Registration No."
            : style === "exam_cambridge" ? "Centre / Candidate No." : L.cls;
        student.innerText = `${L.name}: ${dots}   ${clsLab}: ........................`;
    }
    if (wb) wb.innerText = lang === "en" ? (wb.dataset.originnerText || "Word Bank:").trim() : "";
    if (badge) badge.innerText = (badge.innerText.match(/[A-C]\s*$/) || ["A"])[0].trim();

    const box = document.getElementById("vn-exam-box");
    const cell = box && box.querySelector(".exam-score-cell");
    if (cell) {
        if (style === "exam_cambridge") {
            cell.innerHTML = `AWARD<div class="exam-raw-score" style="font-size:14px; letter-spacing:1px;">🛡 🛡 🛡 🛡 🛡</div><div class="exam-raw-unit">Max: 5 Shields</div>`;
        } else if (style === "exam_ioe") {
            cell.innerHTML = `${L.score}<div class="exam-raw-score">……… / ${total * 10}</div><div class="exam-raw-unit">(10 pts / Q)</div>`;
        } else {
            cell.innerHTML = `${L.score}<div class="exam-raw-score">……… / ${total}</div>`;
        }
    }
    box?.querySelector(".exam-teacher-comment")?.remove();
    const toeicLine = document.getElementById("toeic-score-line");
    if (toeicLine) toeicLine.textContent = `Practice Excerpt Result: ________ / ${total} correct`;
}

function applyExamPaperLanguage(style, bp, isViSubject, total) {
    const sheet = document.querySelector(".sheet:not(#answer-key-sheet)");
    if (!sheet) return;
    const lang = examPaperLang(style, isViSubject);
    const intl = !!lang && (bp && bp.kind === "intl");
    localizeIntlPaperHeader(sheet, intl ? lang : null, total, style);
    sheet.classList.toggle("exam-hide-gloss", !!lang);
    sheet.classList.toggle("exam-hide-romaji", lang === "zh" || lang === "ja" || lang === "ko");
    sheet.querySelectorAll(".visual-badge").forEach(b =>
        b.classList.toggle("exam-intl-hide", !!lang && /[\u{1F1E6}-\u{1F1FF}]/u.test(b.textContent)));
    if (lang) sheet.querySelectorAll(".first-letter-hint").forEach(h => {
        h.textContent = h.textContent.replace(/^\(\s*Gợi ý:\s*/, "(");
    });
    if (lang) stripGlossOnPaper(sheet, lang);
}
