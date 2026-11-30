/* =============================================================================
   EXAM ANSWER KEY — TỜ ĐÁP ÁN & PHIẾU TÔ DỰNG TRỰC TIẾP TỪ TỜ ĐỀ
   -----------------------------------------------------------------------------
   Mọi câu chấm được trên tờ đề đều mang data-ans + data-num -> đáp án luôn khớp
   100% với tờ đề ở cả Mã A, Mã B và Mã C.
   ============================================================================= */
const _AK_CIRCLED = { A: "①", B: "②", C: "③", D: "④" };

function _akEsc(s) {
    return String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}

function _akOptionLabel(ans, style, hasMatchTable) {
    if (!/^[A-D]$/.test(ans) || hasMatchTable) return ans;
    if (/topik/.test(style)) return _AK_CIRCLED[ans];
    if (/toeic|toefl/.test(style)) return `(${ans})`;
    return ans;
}

function _akExplanations() {
    if (!window.__akExplain) {
        window.__akExplain = {};
        document.querySelectorAll("#answer-key-sheet [data-explain-id]").forEach(li => {
            window.__akExplain[li.dataset.explainId] = li.dataset.explain || "";
        });
    }
    return window.__akExplain;
}

function _akShortTitle(sec, pairs, comma) {
    const t = (sec.querySelector(".read-title-text") || sec.querySelector(".ws-section-title"))?.innerText || "";
    const clean = t.replace(/\s+/g, " ").trim();
    const m = clean.match(/^(I\. TRẮC NGHIỆM|II\. TỰ LUẬN|Question \d+|Câu \d+|Bài \d+|Section \d+|Phần \d+|Part \d+|PART \d+[^–—:-]*|もんだい\d+|セクション\d+[^–—]*|第.部分|※ \[[^\]]+\])/);
    if (m) return m[1].trim();
    const isVi = comma || /tiếng việt|tiền tiểu học|hành trang|toán|khoa học tự nhiên|khtn/i.test(typeof CURRENT_BOOK === "string" ? CURRENT_BOOK : "");
    const first = pairs[0]?.num || "1", last = pairs[pairs.length - 1]?.num || String(pairs.length);
    const range = first === last ? first : `${first}–${last}`;
    return `${isVi ? "Câu" : "Questions"} ${range}`;
}

function rebuildAnswerKey(style, bp, sections, points) {
    const ak = document.querySelector("#answer-key-sheet .a4-body");
    if (!ak) return;
    const explain = _akExplanations();
    ak.querySelectorAll(":scope > .ws-section, :scope > .ak-generated").forEach(e => e.remove());

    const comma = !!(bp && bp.decimalComma);
    if (points) {
        const note = document.createElement("div");
        note.className = "ak-generated ak-guide";
        const isStem = /toán|khoa học tự nhiên|khtn/i.test(typeof CURRENT_BOOK === "string" ? CURRENT_BOOK : "");
        note.textContent = comma
            ? (isStem
                ? "Hướng dẫn chấm: Tổng 10,0 điểm. Điểm từng câu ghi trong ngoặc. Chấm theo từng bước giải / lập luận khoa học; học sinh làm cách khác đúng vẫn cho điểm tối đa."
                : "Hướng dẫn chấm: Tổng 10,0 điểm. Điểm từng câu ghi trong ngoặc. Câu tự luận chấm theo ý đúng, sai chính tả trừ không quá 1/2 số điểm của câu.")
            : "Marking guide: Total 10.0 points. Points per question are shown in brackets.";
        ak.appendChild(note);
    }

    sections.forEach(sec => {
        const items = Array.from(sec.querySelectorAll("[data-ans]"));
        if (!items.length) return;
        const type = sec.dataset.sec || "";
        const hasMatchTable = !!sec.querySelector(".ex-match-table");
        const p = points && points.get(sec);
        const box = document.createElement("div");
        box.className = "ws-section ak-generated";
        const ptsTxt = p && p.each ? ` — ${fmtExamPts(p.each, comma)} ${comma ? "điểm/câu" : "pt each"}` : "";
        const pairs = items.map((it, idx) => ({
            num: it.dataset.num || (it.querySelector(".q-num")?.textContent || "").replace(/[.\s]+$/, "") || String(idx + 1),
            ans: _akOptionLabel(it.dataset.ans, style, hasMatchTable),
            orig: it.dataset.origId,
        }));
        let html = `<div class="ws-section-title section-title">${_akEsc(_akShortTitle(sec, pairs, comma))}${_akEsc(ptsTxt)}</div>`;
        const longForm = pairs.some(x => x.ans.length > 20);
        if (longForm) {
            html += `<ol class="ak-list">${pairs.map(x =>
                `<li><b>${_akEsc(x.num)}</b> ${_akEsc(x.ans)}</li>`).join("")}</ol>`;
        } else {
            html += `<p class="ak-inline">${pairs.map(x =>
                `<span><b>${_akEsc(x.num)}</b>&nbsp;${_akEsc(x.ans)}</span>`).join("")}</p>`;
        }
        if (type === "mcq") {
            const notes = pairs.filter(x => explain[x.orig]);
            if (notes.length) {
                html += `<ul class="ak-explain">${notes.map(x =>
                    `<li><b>${_akEsc(x.num)}:</b> ${_akEsc(explain[x.orig])}</li>`).join("")}</ul>`;
            }
        }
        box.innerHTML = html;
        ak.appendChild(box);
    });

    const codeLabel = document.getElementById("exam-code-label");
    const akCode = document.getElementById("ak-code-label");
    if (codeLabel && akCode) {
        const token = (codeLabel.textContent.match(/(\d{3}|[A-D])\s*$/i) || ["101"])[0].trim();
        akCode.textContent = codeLabel.textContent.includes("MÃ ĐỀ") ? codeLabel.textContent : `MÃ ĐỀ: ${token}`;
    }
}

/** Phiếu tô TOEIC: Part 2 chỉ in (A)(B)(C), các Part khác in (A)(B)(C)(D) đúng chuẩn ETS. */
function renderToeicAnswerSheet(sections) {
    const grid = document.getElementById("toeic-answer-grid");
    if (!grid) return;
    const cells = [];
    sections.forEach(sec => {
        sec.querySelectorAll("[data-choice]").forEach(it => {
            if (!it.hasAttribute("data-ans") && !it.hasAttribute("data-q-item")) return;
            const bubbles = it.dataset.choice.split("").map(c => `(${c})`).join(" ");
            cells.push(`<div><b>${_akEsc(it.dataset.num)}.</b> ${bubbles}</div>`);
        });
    });
    grid.innerHTML = cells.join("") || "<div>(No items)</div>";
}
