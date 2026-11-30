/* =============================================================================
   EXAM FORMAT — DÀN TRANG ĐỀ THI THEO CHUẨN (chạy SAU applyWorksheetStyle)
   -----------------------------------------------------------------------------
   1. RNG có seed (theo mã đề + mẫu đề): xáo phương án ngẫu nhiên nhưng ổn định.
   2. Lọc bỏ câu thân tiếng Việt trên đề ngoại ngữ trước khi đánh số & tính điểm.
   3. Đánh số câu chuẩn từng kỳ thi (per_part / alpha / continuous / toeic).
   4. Chia điểm tự động chính xác tuyệt đối tổng = 10,0 điểm với mọi số lượng câu.
   5. Header hành chính chuẩn Bộ/Sở GD&ĐT (số trang động, SBD, Giám thị, chữ HẾT).
   ============================================================================= */

// ---------- 1. RNG CÓ SEED ----------
function _examSeed(str) {
    let h = 1779033703 ^ str.length;
    for (let i = 0; i < str.length; i++) {
        h = Math.imul(h ^ str.charCodeAt(i), 3432918353);
        h = (h << 13) | (h >>> 19);
    }
    return h >>> 0;
}
let _examRandState = null;
function examRandom() {
    if (_examRandState === null) {
        _examRandState = _examSeed(`${SHORT_ID || "phieu"}|${CURRENT_STYLE || ""}`);
    }
    _examRandState = (_examRandState + 0x6D2B79F5) | 0;
    let t = Math.imul(_examRandState ^ (_examRandState >>> 15), 1 | _examRandState);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}
function examShuffle(arr) {
    const a = [...arr];
    for (let i = a.length - 1; i > 0; i--) {
        const j = Math.floor(examRandom() * (i + 1));
        [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
}
function examBalancedFlags(n) {
    const k = Math.ceil(n / 2);
    return examShuffle(Array.from({ length: n }, (_, i) => i < k));
}

// ---------- 2. ĐIỂM (giải chính xác tổng = 10,0 với mọi số lượng câu hỏi) ----------
function _solveStepPoints(entries, total, step) {
    const targetUnits = Math.round(total / step);
    const cands = entries.map(e => {
        const mult = e.n > 0 ? e.n : 1;
        const idealK = Math.max(1, Math.round(e.w / (mult * step)));
        const maxK = Math.min(Math.floor(targetUnits / mult), Math.max(8, idealK + 5));
        const ks = [];
        for (let k = Math.max(1, idealK - 4); k <= maxK; k++) ks.push(k);
        if (!ks.includes(1) && mult <= targetUnits) ks.unshift(1);
        return ks.map(k => ({
            each: e.n > 0 ? +(k * step).toFixed(4) : null,
            pts: +(k * mult * step).toFixed(4),
            units: k * mult,
            cost: Math.pow(k * mult * step - e.w, 2),
        }));
    });
    let bestPick = null, bestGap = 1e9, bestCost = 1e9;
    function dfs(idx, sumU, cost, acc) {
        if (sumU > targetUnits + (bestGap === 0 ? 0 : 2)) return;
        if (idx === cands.length) {
            const gap = Math.abs(targetUnits - sumU);
            if (gap < bestGap || (gap === bestGap && cost < bestCost)) {
                bestGap = gap; bestCost = cost; bestPick = [...acc];
            }
            return;
        }
        for (const c of cands[idx]) {
            acc.push(c);
            dfs(idx + 1, sumU + c.units, cost + c.cost, acc);
            acc.pop();
        }
    }
    dfs(0, 0, 0, []);
    return { bestPick, bestGap };
}

function allocateExamPoints(entries, total) {
    if (!entries.length) return [];
    for (const step of [0.25, 0.2, 0.1, 0.05]) {
        const { bestPick, bestGap } = _solveStepPoints(entries, total, step);
        if (bestPick && bestGap === 0) {
            return bestPick.map(c => ({ each: c.each, pts: +c.pts.toFixed(2) }));
        }
    }
    const wSum = entries.reduce((s, e) => s + (e.w || 1), 0) || 1;
    const out = entries.map(e => ({ each: null, pts: +((total * (e.w || 1)) / wSum).toFixed(1) }));
    const diff = +(total - out.reduce((s, x) => s + x.pts, 0)).toFixed(2);
    out[out.length - 1].pts = +(out[out.length - 1].pts + diff).toFixed(2);
    return out;
}

function fmtExamPts(x, comma) {
    const s = Number.isInteger(x) ? x.toFixed(1) : String(+x.toFixed(2));
    return comma ? s.replace(".", ",") : s;
}
function examPtsLabel(p, comma) {
    if (!p) return "";
    const tot = fmtExamPts(p.pts, comma);
    if (comma) return p.each ? `(${tot} điểm; ${fmtExamPts(p.each, true)} điểm/câu)` : `(${tot} điểm)`;
    const unit = v => (v === 1 ? "point" : "points");
    return p.each ? `(${tot} ${unit(p.pts)}; ${fmtExamPts(p.each, false)} ${unit(p.each)} each)` : `(${tot} ${unit(p.pts)})`;
}

// ---------- 3. ĐÁNH SỐ ----------
const _EXAM_ALPHA = "abcdefghijklmnopqrstuvwxyz";
function examGradableItems(sec) {
    return Array.from(sec.querySelectorAll("[data-ans], [data-q-item]"));
}
function numberExamSections(bp, sections) {
    const info = new Map();
    let counter = 0;
    const qPref = bp.qPrefix || (bp.kind === "vn_contest" ? "Câu " : "");
    sections.forEach(sec => {
        const type = sec.dataset.sec || "";
        const items = examGradableItems(sec);
        const labels = items.map((it, i) => {
            if (it.dataset.fixedNum) return it.dataset.fixedNum;
            if (bp.numbering === "alpha" && type !== "matching") return `${_EXAM_ALPHA[i] || i + 1})`;
            if (bp.numbering === "continuous") return String(++counter);
            if (bp.numbering === "toeic") {
                if (bp.start && bp.start[type] !== undefined) return String(bp.start[type] + i);
                return `S${i + 1}`;
            }
            return String(i + 1);
        });
        items.forEach((it, i) => {
            const lab = labels[i];
            it.dataset.num = lab;
            const sep = lab.endsWith(")") ? " " : ". ";
            const disp = (qPref && type !== "matching") ? `${qPref}${lab}${sep}` : `${lab}${sep}`;
            it.querySelectorAll(".q-num").forEach(q => { q.textContent = disp; });
            it.querySelectorAll(".q-num-mirror").forEach(q => { q.textContent = `${lab} - .....`; });
        });
        const range = labels.length ? (labels.length > 1 ? `${labels[0]}–${labels[labels.length - 1]}` : labels[0]) : "";
        info.set(sec, { n: items.length, range, labels });
    });
    return info;
}

// ---------- 4. TIÊU ĐỀ PHẦN / NHÓM KỸ NĂNG ----------
function stripExamEmoji(text) {
    return text.replace(/[\p{Extended_Pictographic}\uFE0F\u200D]/gu, "").replace(/\s{2,}/g, " ").trim();
}
function applyBlueprintTitles(bp, sections, info, points) {
    let sidx = 0;
    sections.forEach(sec => {
        const conf = bp.sections[sec.dataset.sec];
        if (!conf) return;
        sidx++;
        const meta = info.get(sec);
        const text = conf.t.replace("{sidx}", String(sidx)).replace("{range}", meta.range)
            .replace("{n}", String(meta.n)).replace("{pts}", examPtsLabel(points && points.get(sec), bp.decimalComma));
        setSectionTitle(sec, text.replace(/\s{2,}/g, " ").trim());
    });
}
function renderExamGroupHeadings(bp, sections, points) {
    document.querySelectorAll(".exam-group-heading").forEach(e => e.remove());
    (bp.groups || []).forEach(g => {
        const members = sections.filter(s => g.secs.includes(s.dataset.sec));
        if (!members.length) return;
        const sum = members.reduce((s, m) => s + ((points && points.get(m)) ? points.get(m).pts : 0), 0);
        const head = document.createElement("div");
        head.className = "exam-group-heading";
        const viLabel = bp.decimalComma || /PHẦN|ĐỌC|VIẾT/.test(g.label);
        const unit = viLabel ? "điểm" : (sum === 1 ? "point" : "points");
        head.textContent = sum ? `${g.label} (${fmtExamPts(sum, viLabel)} ${unit})` : g.label;
        members[0].before(head);
    });
}

// ---------- 5. HEADER HÀNH CHÍNH CHUẨN BỘ / SỞ GD&ĐT ----------
function _examSchoolTerm() {
    const d = new Date(), m = d.getMonth() + 1, y = d.getFullYear();
    const year = m >= 8 ? `${y} – ${y + 1}` : `${y - 1} – ${y}`;
    const term = m >= 9 && m <= 11 ? "GIỮA HỌC KÌ I" : (m === 12 || m === 1) ? "CUỐI HỌC KÌ I"
        : (m >= 2 && m <= 3) ? "GIỮA HỌC KÌ II" : "CUỐI HỌC KÌ II";
    return { year, term };
}
function _escHtml(s) {
    return String(s || "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}
function renderOfficialHeader(bp, style) {
    const sheet = document.querySelector(".sheet:not(#answer-key-sheet)");
    const wsHeader = sheet && sheet.querySelector(".ws-header");
    if (!wsHeader) return;
    document.getElementById("vn-exam-box")?.remove();
    if (document.getElementById("exam-official-header")) return;
    const { year, term } = _examSchoolTerm();
    const brandEl = document.getElementById("ws-brand-line");
    const brand = _escHtml((brandEl?.innerText || "").trim());
    const deptAttr = _escHtml((brandEl?.dataset?.dept || "").trim());
    const schoolAttr = _escHtml((brandEl?.dataset?.school || "").trim());
    const classAttr = _escHtml((brandEl?.dataset?.defaultClass || "").trim());
    const customSchool = (deptAttr || schoolAttr)
        ? [deptAttr, schoolAttr ? `<b>${schoolAttr}</b>` : ""].filter(Boolean).join("<br>")
        : (brand && !brand.includes("....") ? `<b>${brand}</b>` : "");
    const g = parseInt(CURRENT_GRADE || "3", 10);
    const defaultLeft = style === "exam_thpt"
        ? `BỘ GIÁO DỤC VÀ ĐÀO TẠO<br><b>ĐỀ THI THAM KHẢO</b>`
        : style === "exam_lop10"
            ? `SỞ GD&ĐT ............................<br><b>ĐỀ THI CHÍNH THỨC</b>`
            : g >= 6
                ? `PHÒNG GD&ĐT ............................<br><b>TRƯỜNG THCS ............................</b>`
                : `PHÒNG GD&ĐT ............................<br><b>TRƯỜNG TIỂU HỌC ............................</b>`;
    const isStdGrade = (style === "exam_term" || style === "exam_15m") && g >= 1 && !/TOEIC|TOEFL|IELTS|Cambridge|HSK|Minna|TOPIK/i.test(CURRENT_BOOK || "");
    const level = isStdGrade ? `LỚP ${g}` : formatGradeLabel(CURRENT_BOOK, CURRENT_GRADE).toUpperCase();
    const title = bp.header.title === "KIỂM TRA ĐỊNH KỲ" ? `${bp.header.title} ${term}` : bp.header.title;
    const specLine = bp.header.specNote ? `<div style="font-size:10px; color:#334155; margin-top:1px;">(${bp.header.specNote})</div>` : "";
    const supLine = bp.strict
        ? `<div class="exam-oh-supervisors" contenteditable="true">Chữ ký Giám thị 1: ......................................... &nbsp;&nbsp;&nbsp; Chữ ký Giám thị 2: .........................................</div>`
        : "";
    const box = document.createElement("div");
    box.id = "exam-official-header";
    box.className = "exam-official-header";
    box.innerHTML = `
        <div class="exam-oh-top">
            <div class="exam-oh-left" contenteditable="true">${customSchool || defaultLeft}<div class="exam-oh-pagecount"><i id="exam-page-count-note">(Đề thi gồm có 01 trang)</i></div></div>
            <div class="exam-oh-right" contenteditable="true">
                <b>${title}</b><br><b>NĂM HỌC ${year}</b><br><b>MÔN: ${bp.header.subject} – ${level}</b><br>
                <i>Thời gian làm bài: ${bp.header.minutes} phút (không kể thời gian phát đề)</i>${specLine}
            </div>
            <div class="exam-oh-code"></div>
        </div>
        <table class="exam-oh-score"><tr>
            <td class="exam-oh-mark"><b>ĐIỂM</b><div>Bằng số: ............</div><div>Bằng chữ: ..........................</div></td>
            <td class="exam-oh-comment"><b>LỜI NHẬN XÉT CỦA GIÁO VIÊN / GIÁM KHẢO</b>
                <div>......................................................................................................</div>
                <div>......................................................................................................</div></td>
        </tr></table>
        <div class="exam-oh-student" contenteditable="true">Họ và tên thí sinh: ..................................................................
            Lớp: ${classAttr || ".............."}${bp.strict ? " &nbsp; Số báo danh: ...................." : ""}</div>${supLine}`;
    const badge = document.getElementById("exam-code-label");
    if (badge) box.querySelector(".exam-oh-code").appendChild(badge);
    wsHeader.before(box);
    sheet.classList.add("exam-official");
}

function renderExamEndMark(bp) {
    const body = document.querySelector(".sheet:not(#answer-key-sheet):not(.a4-cont-sheet) .a4-body");
    if (!body || body.querySelector(".exam-end-mark")) return;
    const end = document.createElement("div");
    end.className = "exam-end-mark";
    end.innerHTML = `—————— ${bp.end} ——————` + (bp.strict
        ? `<div class="exam-end-note">(Thí sinh không được sử dụng tài liệu. Cán bộ coi thi không giải thích gì thêm.)</div>` : "");
    body.appendChild(end);
}

// ---------- 6. ĐIỀU PHỐI ----------
function finalizeExamLayout(style) {
    if (typeof unpaginateExamSheets === "function") unpaginateExamSheets();
    const sheet = document.querySelector(".sheet:not(#answer-key-sheet):not(.a4-cont-sheet)");
    if (!sheet) return;
    const isVi = CURRENT_LANG.includes("Tiếng Việt") || /tiếng việt|tiền tiểu học|hành trang|toán|khoa học tự nhiên/i.test(CURRENT_BOOK) || ["pre_primary_fun", "math_vertical", "math_clock", "math_review"].includes(style);
    if (isVi && !["pre_primary_fun", "math_vertical", "math_clock", "math_review"].includes(style) && typeof localizeVietnameseHeaders === "function") localizeVietnameseHeaders(sheet);
    const bp = getExamBlueprint(style, isVi);

    if (typeof pruneVietnameseExamItems === "function") pruneVietnameseExamItems(sheet, style, isVi);
    const sections = Array.from(sheet.querySelectorAll(".ws-section"));
    if (style.startsWith("exam_")) sections.forEach(sec => {
        const t = sec.querySelector(".read-title-text") || sec.querySelector(".ws-section-title");
        if (t && t.children.length === 0) t.textContent = stripExamEmoji(t.textContent);
    });
    let points = null, total = 0;
    if (bp) {
        const info = numberExamSections(bp, sections);
        if (bp.total) {
            const active = sections.filter(s => bp.sections[s.dataset.sec]);
            const alloc = allocateExamPoints(
                active.map(s => ({ w: bp.sections[s.dataset.sec].w || 0, n: info.get(s).n })), bp.total);
            points = new Map(active.map((s, i) => [s, alloc[i]]));
        }
        applyBlueprintTitles(bp, sections, info, points);
        renderExamGroupHeadings(bp, sections, points);
        if (bp.kind === "vn") {
            renderOfficialHeader(bp, style);
            renderExamEndMark(bp);
        }
        const endMark = sheet.querySelector(".exam-end-mark");
        if (endMark) sheet.querySelector(".a4-body")?.appendChild(endMark);
        total = sections.reduce((s, sec) => s + info.get(sec).n, 0);
        if (bp.kind === "vn_contest") {
            const cell = document.querySelector("#vn-exam-box .exam-score-cell");
            if (cell) cell.innerHTML = `ĐIỂM BÀI THI<div class="exam-raw-score">……… / ${total * 10}</div><div class="exam-raw-unit">(10 điểm/câu)</div>`;
        }
    }
    if (typeof rebuildAnswerKey === "function") rebuildAnswerKey(style, bp, sections, points);
    if (bp && bp.answerSheet && typeof renderToeicAnswerSheet === "function") renderToeicAnswerSheet(sections);
    if (typeof applyExamPaperLanguage === "function") applyExamPaperLanguage(style, bp, isVi, total || sheet.querySelectorAll("[data-ans]").length);
    const metricEl = document.getElementById("geo-metric-scale");
    if (metricEl) {
        const qCnt = total || sheet.querySelectorAll("[data-ans], [data-q-item]").length;
        const mins = (bp && bp.header && bp.header.minutes) || (metricEl.textContent.match(/(\d+)\s*phút/) || [])[1];
        if (qCnt && mins) metricEl.textContent = `${qCnt} câu · ${mins} phút`;
    }
    if (typeof applyFitMode === "function") applyFitMode();
    if (typeof scheduleFit === "function") scheduleFit(80);
}
