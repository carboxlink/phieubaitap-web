/* =============================================================================
   TEACHER ASSISTANT ENGINE — TRỢ LÝ GIÁO VIÊN THÔNG MINH (CLIENT-SIDE 0% CPU SERVER)
   -----------------------------------------------------------------------------
   1. Hoán vị 4 Mã đề chuẩn VN (101, 102, 103, 104): Đảo cả thứ tự câu hỏi LẪN
      thứ tự phương án A-B-C-D và tự động dựng lại Tờ Đáp Án khớp 100%.
   2. Chế độ Sửa chữ trực tiếp trên giấy A4 (`setLivePaperEditable`).
   3. Nút chọn nhanh Đề mẫu 1-Click (`quickApplyTemplate`).
   4. Lưu đề vào "Tủ Đề Của Tôi" (`saveToTeacherCabinet` -> `core_users.db`).
   ============================================================================= */

const VALID_EXAM_CODES = ["101", "102", "103", "104", "105", "106", "107", "108", "109", "110"];
const _LEGACY_CODE_MAP = { A: "101", B: "102", C: "103", D: "104" };

function _hashSeed(str) {
    let h = 2166136261 >>> 0;
    for (let i = 0; i < str.length; i++) {
        h ^= str.charCodeAt(i);
        h = Math.imul(h, 16777619);
    }
    return h >>> 0;
}

function _makeSeededRng(seedStr) {
    let a = _hashSeed(seedStr) || 123456789;
    return function () {
        a |= 0; a = (a + 0x6D2B79F5) | 0;
        let t = Math.imul(a ^ (a >>> 15), 1 | a);
        t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
}

function _seededShuffle(arr, rng) {
    const out = [...arr];
    for (let i = out.length - 1; i > 0; i--) {
        const j = Math.floor(rng() * (i + 1));
        [out[i], out[j]] = [out[j], out[i]];
    }
    return out;
}

function _parseOptionPrefixAndBody(rawHtml, rawText, idx) {
    const txt = (rawText || "").trim();
    const m = txt.match(/^(\([A-D1-4]\)|[A-D1-4][.)]|[①②③④])\s*(.*)$/s);
    if (m) return { prefix: m[1], body: m[2].trim() };
    return { prefix: `${"ABCD"[idx] || "A"}.`, body: txt };
}

function _snapshotOriginalPaperItems(mainSheet) {
    if (!mainSheet || mainSheet.dataset.taSnapDone === "1") return;
    const containers = mainSheet.querySelectorAll(
        '.ws-section:not([data-sec="reading"]) > .ex-mcq-list, .ex-fill-grid, #scramble-container, .exam-tf-grid, .ex-trace-grid'
    );
    containers.forEach(cont => {
        Array.from(cont.children).forEach((el, idx) => {
            if (!el.dataset.taOrigOrder) el.dataset.taOrigOrder = String(idx);
        });
    });

    mainSheet.querySelectorAll(".ex-mcq-item, [data-choice]").forEach(item => {
        if (item.tagName === "TR") return;
        const optWrap = item.querySelector(".ex-mcq-options, .mcq-options");
        if (!optWrap || item.dataset.taOrigOpts) return;
        const optEls = Array.from(optWrap.children);
        if (optEls.length < 2) return;
        const parsed = optEls.map((c, idx) => _parseOptionPrefixAndBody(c.innerHTML, c.innerText, idx));
        item.dataset.taOrigPrefixes = JSON.stringify(parsed.map(p => p.prefix));
        item.dataset.taOrigOpts = JSON.stringify(parsed.map(p => p.body));
        item.dataset.taOrigAns = (item.getAttribute("data-ans") || "A").trim();
    });
    mainSheet.dataset.taSnapDone = "1";
}

function _escapeOptionHtml(s) {
    return String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}

function shuffleExamVariant(rawCode) {
    const code = _LEGACY_CODE_MAP[rawCode] || (VALID_EXAM_CODES.includes(String(rawCode)) ? String(rawCode) : "101");
    if (typeof unpaginateExamSheets === "function") unpaginateExamSheets();

    const mainSheet = document.querySelector(".sheet:not(#answer-key-sheet):not(.a4-cont-sheet):not(.ak-cont-sheet)");
    if (!mainSheet) return code;
    const curStyle = typeof CURRENT_STYLE === "string" ? CURRENT_STYLE : "standard";
    if (["pre_primary_fun", "math_vertical", "math_clock", "math_review"].includes(curStyle)) {
        window.__activeExamCode = code;
        if (typeof applyWorksheetStyle === "function") applyWorksheetStyle(curStyle);
        if (typeof finalizeExamLayout === "function") finalizeExamLayout(curStyle);
        ["exam-code-label", "ak-code-label"].forEach(id => { const el = document.getElementById(id); if (el) el.textContent = `MÃ ĐỀ: ${code}`; });
        return code;
    }
    _snapshotOriginalPaperItems(mainSheet);

    const widSeed = (typeof SHORT_ID === "string" && SHORT_ID) ? SHORT_ID : "pbt";
    const rng = _makeSeededRng(`${widSeed}|variant|${code}`);

    // 1. Đảo thứ tự câu hỏi trong từng phần (giữ thứ tự đoạn đọc hiểu Part 7)
    const containers = mainSheet.querySelectorAll(
        '.ws-section:not([data-sec="reading"]) > .ex-mcq-list, .ex-fill-grid, #scramble-container, .exam-tf-grid, .ex-trace-grid'
    );
    containers.forEach((cont, cIdx) => {
        const items = Array.from(cont.children);
        if (items.length < 2) return;
        if (cont.classList.contains("ex-trace-grid") && !items[0].hasAttribute("data-choice")) return;
        const baseSorted = [...items].sort(
            (a, b) => parseInt(a.dataset.taOrigOrder || "0", 10) - parseInt(b.dataset.taOrigOrder || "0", 10)
        );
        const nextOrder = (code === "101")
            ? baseSorted
            : _seededShuffle(baseSorted, _makeSeededRng(`${widSeed}|sec${cIdx}|${code}`));
        nextOrder.forEach((el, idx) => {
            cont.appendChild(el);
            const qn = el.querySelector(".q-num");
            if (qn) qn.textContent = `${idx + 1}. `;
        });
    });

    // 2. Đảo thứ tự phương án A-B-C-D / 1-2-3-4 & tự động tính lại đáp án đúng (`data-ans`)
    mainSheet.querySelectorAll(".ex-mcq-item, [data-choice]").forEach((item, qIdx) => {
        if (item.tagName === "TR" || !item.dataset.taOrigOpts) return;
        const optWrap = item.querySelector(".ex-mcq-options, .mcq-options");
        if (!optWrap) return;
        const origBodies = JSON.parse(item.dataset.taOrigOpts);
        const prefixes = JSON.parse(item.dataset.taOrigPrefixes || '["A.","B.","C.","D."]');
        const origAns = item.dataset.taOrigAns || "A";
        const letters = /^[1-4]$/.test(origAns) ? ["1", "2", "3", "4"] : ["A", "B", "C", "D"];
        const origAnsIdx = Math.max(0, letters.indexOf(origAns));
        const indices = origBodies.map((_, i) => i);

        const perm = (code === "101")
            ? indices
            : _seededShuffle(indices, _makeSeededRng(`${widSeed}|opt${qIdx}|${code}`));

        const newAnsPos = Math.max(0, perm.indexOf(origAnsIdx));
        item.setAttribute("data-ans", letters[newAnsPos] || "A");

        const children = Array.from(optWrap.children);
        perm.forEach((origI, slotI) => {
            if (!children[slotI]) return;
            const pref = prefixes[slotI] || `${letters[slotI]}.`;
            const body = origBodies[origI] ?? "";
            children[slotI].innerHTML = `<span><strong>${_escapeOptionHtml(pref)}</strong> ${_escapeOptionHtml(body)}</span>`;
        });
    });

    // 3. Cập nhật nhãn Mã đề trên cả Tờ Đề và Tờ Đáp Án + Dựng lại toàn bộ bố cục & bảng đáp án
    const isIntl = mainSheet.classList.contains("exam-intl-paper");
    const examBadge = document.getElementById("exam-code-label");
    const akBadge = document.getElementById("ak-code-label");
    if (examBadge) examBadge.textContent = isIntl ? code : `MÃ ĐỀ: ${code}`;
    if (akBadge) akBadge.textContent = `MÃ ĐỀ: ${code}`;

    if (typeof finalizeExamLayout === "function") {
        finalizeExamLayout(typeof CURRENT_STYLE === "string" ? CURRENT_STYLE : "standard");
    }
    if (examBadge) examBadge.textContent = isIntl ? code : `MÃ ĐỀ: ${code}`;
    if (akBadge) akBadge.textContent = `MÃ ĐỀ: ${code}`;
    if (typeof stampExamPageNumbers === "function") stampExamPageNumbers();
    if (typeof scaleA4ForMobile === "function") setTimeout(scaleA4ForMobile, 40);

    window.__activeExamCode = code;
    return code;
}

function cycleNextExamVariant(currentCode) {
    const idx = VALID_EXAM_CODES.indexOf(String(currentCode));
    const next = VALID_EXAM_CODES[(idx + 1) % VALID_EXAM_CODES.length];
    return shuffleExamVariant(next);
}

function setLivePaperEditable(enabled) {
    const on = Boolean(enabled);
    document.body.classList.toggle("is-live-paper-edit", on);
    const sels = [".ws-teacher-brand", ".ws-title", "#ws-meta-line", "#ws-student-line", ".ws-section-title",
        ".ex-mcq-item", ".ex-scram-item", ".ex-read-passage", ".ex-read-box", ".ex-trace-item", ".ex-fill-grid > div", ".ex-match-table"];
    document.querySelectorAll(sels.map(s => `#a4-sheets-wrapper .sheet ${s}`).join(", ")).forEach(el => {
        el.setAttribute("data-paper-edit", "1");
        el.setAttribute("contenteditable", on ? "true" : "false");
    });
    if (on) document.querySelector("#a4-sheets-wrapper .sheet .ws-title")?.focus();
}

function quickApplyTemplate(targetStyle) {
    const styleSel = document.getElementById("sel-style");
    const bookSel = document.getElementById("sel-book");
    const gradeSel = document.getElementById("sel-grade");
    const langSel = document.getElementById("sel-lang");
    const form = document.getElementById("form-generate");
    if (!styleSel || !form) return;
    if (targetStyle === "exam_toeic" && langSel && bookSel && gradeSel) {
        const enOpt = Array.from(langSel.options).find(o => o.value.includes("Tiếng Anh"));
        if (enOpt && langSel.value !== enOpt.value) {
            langSel.value = enOpt.value;
            if (typeof onLanguageChange === "function") onLanguageChange(false);
        }
        const toeicOpt = Array.from(bookSel.options).find(o => o.value.includes("TOEIC") && !o.value.includes("TOEFL"));
        if (toeicOpt && bookSel.value !== toeicOpt.value) {
            bookSel.value = toeicOpt.value;
            if (typeof onBookOrGradeChange === "function") onBookOrGradeChange(false);
        }
    } else if ((targetStyle === "exam_thpt" || targetStyle === "exam_lop10") && langSel && bookSel && gradeSel) {
        const enOpt = Array.from(langSel.options).find(o => o.value.includes("Tiếng Anh"));
        if (enOpt && langSel.value !== enOpt.value) {
            langSel.value = enOpt.value;
            if (typeof onLanguageChange === "function") onLanguageChange(false);
        }
        const gsOpt = Array.from(bookSel.options).find(o => o.value === "Global Success");
        if (gsOpt && bookSel.value !== gsOpt.value) {
            bookSel.value = gsOpt.value;
            if (typeof onBookOrGradeChange === "function") onBookOrGradeChange(false);
        }
        const wantG = targetStyle === "exam_thpt" ? "12" : "9";
        if (Array.from(gradeSel.options).some(o => o.value === wantG) && gradeSel.value !== wantG) {
            gradeSel.value = wantG;
            if (typeof onBookOrGradeChange === "function") onBookOrGradeChange(false);
        }
    } else if (targetStyle === "visual" && langSel && bookSel && gradeSel && !Array.from(styleSel.options).some(o => o.value === "visual")) {
        const enOpt = Array.from(langSel.options).find(o => o.value.includes("Tiếng Anh"));
        if (enOpt && langSel.value !== enOpt.value) { langSel.value = enOpt.value; if (typeof onLanguageChange === "function") onLanguageChange(false); }
        const gsOpt = Array.from(bookSel.options).find(o => o.value === "Global Success");
        if (gsOpt && bookSel.value !== gsOpt.value) { bookSel.value = gsOpt.value; if (typeof onBookOrGradeChange === "function") onBookOrGradeChange(false); }
        if (parseInt(gradeSel.value || "3", 10) > 2) { gradeSel.value = "1"; if (typeof onBookOrGradeChange === "function") onBookOrGradeChange(false); }
    } else if ((targetStyle === "exam_term" || targetStyle === "exam_15m") && langSel && bookSel && gradeSel && !Array.from(styleSel.options).some(o => o.value === targetStyle)) {
        const enOpt = Array.from(langSel.options).find(o => o.value.includes("Tiếng Anh"));
        if (enOpt && langSel.value !== enOpt.value) { langSel.value = enOpt.value; if (typeof onLanguageChange === "function") onLanguageChange(false); }
        const gsOpt = Array.from(bookSel.options).find(o => o.value === "Global Success");
        if (gsOpt) { bookSel.value = gsOpt.value; if (typeof onBookOrGradeChange === "function") onBookOrGradeChange(false); }
        if (targetStyle === "exam_term" && Array.from(gradeSel.options).some(o => o.value === "6")) { gradeSel.value = "6"; if (typeof onBookOrGradeChange === "function") onBookOrGradeChange(false); }
    }
    let opt = Array.from(styleSel.options).find(o => o.value === targetStyle);
    if (!opt && targetStyle === "exam_thpt") {
        opt = Array.from(styleSel.options).find(o => o.value.startsWith("exam_"));
    }
    if (!opt) opt = styleSel.options[0];
    if (opt) {
        styleSel.value = opt.value;
        styleSel.dispatchEvent(new Event("change"));
    }
}

async function saveCurrentToTeacherCabinet(examCode, noteText) {
    const titleEl = document.querySelector("#a4-sheets-wrapper .sheet .ws-title");
    const brandEl = document.getElementById("ws-brand-line");
    const liveTitle = (titleEl?.innerText || (typeof CURRENT_TITLE === "string" ? CURRENT_TITLE : "") || "Phiếu bài tập A4").trim();
    const liveBrand = (brandEl?.innerText || "").trim();
    const wid = (typeof SHORT_ID === "string" && SHORT_ID) ? SHORT_ID : "8f2a9";
    const style = (typeof CURRENT_STYLE === "string" && CURRENT_STYLE) ? CURRENT_STYLE : "standard";
    const item = {
        id: `${style}-${wid}-${String(examCode || window.__activeExamCode || "101")}`,
        worksheet_id: wid, title: liveTitle, brand: liveBrand, style,
        exam_code: String(examCode || window.__activeExamCode || "101"),
        note: String(noteText || "").trim(), saved_at: new Date().toISOString(),
    };
    let items = [];
    try { items = JSON.parse(localStorage.getItem("pbt_local_cabinet") || "[]"); } catch (_) { items = []; }
    if (!Array.isArray(items)) items = [];
    items = items.filter(x => x.id !== item.id);
    items.unshift(item);
    localStorage.setItem("pbt_local_cabinet", JSON.stringify(items.slice(0, 100)));
    try {
        const hdrs = JSON.parse(localStorage.getItem("pbt_edited_headers") || "{}");
        hdrs[wid] = { brand: liveBrand, title: liveTitle };
        localStorage.setItem("pbt_edited_headers", JSON.stringify(hdrs));
    } catch (_) { }
    return { ok: true, total_saved: Math.min(items.length, 100), message: "Đã lưu đề trên máy này — không gửi dữ liệu ra server." };
}

function _restoreSavedHeaderForWid() {
    try {
        const wid = (typeof SHORT_ID === "string" && SHORT_ID) ? SHORT_ID : "";
        if (!wid) return;
        const saved = (JSON.parse(localStorage.getItem("pbt_edited_headers") || "{}"))[wid];
        if (!saved) return;
        const brandEl = document.getElementById("ws-brand-line");
        if (brandEl && saved.brand) brandEl.innerText = saved.brand;
        const titleEl = document.querySelector("#a4-sheets-wrapper .sheet .ws-title");
        if (titleEl && saved.title) titleEl.innerText = saved.title;
        const ohLeft = document.querySelector("#exam-official-header .exam-oh-left");
        if (ohLeft && saved.brand) {
            const pg = ohLeft.querySelector(".exam-oh-pagecount");
            ohLeft.innerHTML = `<b>${_escapeOptionHtml(saved.brand)}</b>`;
            if (pg) ohLeft.appendChild(pg);
        }
    } catch (_) { }
}

window.addEventListener("DOMContentLoaded", () => {
    if ((window.__PBT_SECURITY_CONFIG__ || {}).student_mode) return;
    setTimeout(() => {
        setLivePaperEditable(false);
        const urlCode = new URLSearchParams(window.location.search).get("code");
        const initCode = VALID_EXAM_CODES.includes(urlCode) ? urlCode : "101";
        shuffleExamVariant(initCode);
        _restoreSavedHeaderForWid();
        try {
            if (window.Alpine && typeof Alpine.$data === "function") Alpine.$data(document.body).examCode = initCode;
        } catch (e) { }
    }, 120);
});

