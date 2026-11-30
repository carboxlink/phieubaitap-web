/* =============================================================================
   EXAM TRANSFORM — CHUYỂN ĐỔI DẠNG BÀI ĐÚNG CHUẨN ĐỀ THI THỰC TẾ
   ============================================================================= */
const _txEsc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
function removeExamSections(sheet, names) { names.forEach(n => sheet.querySelector(`.ws-section[data-sec="${n}"]`)?.remove()); }
function reorderExamSections(sheet, orderedNames) {
    const body = sheet.querySelector(".a4-body");
    if (body) orderedNames.forEach(n => { const el = body.querySelector(`.ws-section[data-sec="${n}"]`); if (el) body.appendChild(el); });
}

function collectMatchingData(sheet) {
    const rows = Array.from(sheet.querySelectorAll('.ws-section[data-sec="matching"] tr[data-ans]'));
    const letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
    const rightMap = {};
    rows.forEach((tr, i) => {
        const raw = (tr.children[2]?.textContent || "").trim().replace(/^[A-Z]\.\s*/, "");
        rightMap[letters[i] || String(i)] = raw;
    });
    const pairs = rows.map((tr, i) => {
        const td0 = tr.children[0]?.cloneNode(true);
        td0?.querySelectorAll(".q-num, button").forEach(e => e.remove());
        const qText = (td0?.textContent || "").trim();
        const ans = rightMap[tr.dataset.ans] || rightMap.A || "";
        const spk = tr.querySelector(".btn-speak-inline")?.dataset.text || qText;
        return { id: i + 1, qText, correctText: ans, speakText: spk };
    });
    return { pairs, allAnswers: Object.values(rightMap).filter(Boolean) };
}

const _FALLBACK_DIST = {
    zh: ["以上都不是", "文中未提及", "无法确定", "其他选项"],
    ja: ["どれでもない", "本文にない", "わかりません", "その他"],
    ko: ["본문에 없음", "모두 아님", "알 수 없음", "기타"],
    vi: ["Không nêu trong bài", "Tất cả đều sai", "Chưa đủ thông tin", "Phương án khác"],
    en: ["Not mentioned", "None of the above", "Cannot be determined", "Other"],
};

function _txPickOptions(correct, pool, count, langHint) {
    const norm = s => String(s || "").trim().toLowerCase();
    const cNorm = norm(correct);
    const seen = new Set([cNorm]);
    const dist = [];
    for (const cand of examShuffle(pool)) {
        const k = norm(cand);
        if (k && !seen.has(k)) { seen.add(k); dist.push(String(cand).trim()); }
        if (dist.length >= count - 1) break;
    }
    const fb = _FALLBACK_DIST[(langHint || "en").slice(0, 2)] || _FALLBACK_DIST.en;
    for (const f of fb) {
        if (dist.length >= count - 1) break;
        if (!seen.has(norm(f))) { seen.add(norm(f)); dist.push(f); }
    }
    return examShuffle([String(correct).trim(), ...dist.slice(0, count - 1)]);
}

function _txOptionColClass(opts, singleCol) {
    if (singleCol) return "cols-1";
    const maxLen = Math.max(0, ...opts.map(o => String(o || "").trim().length));
    if (opts.length === 4 && maxLen <= 14) return "cols-4";
    if (maxLen <= 34) return "cols-2";
    return "cols-1";
}

function _txFormatOptions(opts, correct, fmt, singleCol) {
    const idx = Math.max(0, opts.findIndex(o => o.trim().toLowerCase() === String(correct).trim().toLowerCase()));
    const ans = fmt === "num" ? String(idx + 1) : "ABCD"[idx];
    const choice = (fmt === "num" ? "1234" : "ABCD").slice(0, opts.length);
    const pref = i => fmt === "num" ? `${i + 1}　` : fmt === "circle" ? `${"①②③④"[i]} `
        : fmt === "paren" ? `(${"ABCD"[i]}) ` : `<strong>${"ABCD"[i]}.</strong> `;
    const colCls = _txOptionColClass(opts, singleCol);
    const html = `<div class="ex-mcq-options mcq-options ${colCls}">${opts.map((o, i) =>
        `<div><span>${pref(i)}${_txEsc(o)}</span></div>`).join("")}</div>`;
    return { ans, choice, html };
}

function applySmartMcqColumns(sheet) {
    if (!sheet) return;
    sheet.querySelectorAll(".ex-mcq-item").forEach(item => {
        const stemText = (item.querySelector(".mcq-stem")?.textContent || "").trim();
        const isArrangement = /\ba\.\s+.+\bb\.\s+/i.test(stemText);
        if (isArrangement || stemText.length > 92) {
            item.classList.add("mcq-item-wide");
        }
        const optBox = item.querySelector(".ex-mcq-options, .mcq-options");
        if (!optBox) return;
        const rawOpts = Array.from(optBox.querySelectorAll("span")).map(s =>
            s.textContent.trim().replace(/^(?:[A-D]\.|\([A-D]\)|[①②③④]|[1-4]　)\s*/, "")
        );
        if (!rawOpts.length) return;
        const maxLen = Math.max(...rawOpts.map(o => o.length));
        const wide = item.classList.contains("mcq-item-wide");
        optBox.classList.remove("cols-1", "cols-2", "cols-4");
        if (rawOpts.length === 4 && maxLen <= (wide ? 20 : 12)) {
            optBox.classList.add("cols-4");
        } else if (maxLen <= (wide ? 48 : 30)) {
            optBox.classList.add("cols-2");
        } else {
            optBox.classList.add("cols-1");
        }
    });
}

function restyleExistingMcq(sheet, count, fmt) {
    sheet.querySelectorAll('.ws-section[data-sec="mcq"] .mcq-item').forEach(item => {
        const spans = Array.from(item.querySelectorAll(".ex-mcq-options span, .mcq-options span"));
        const rawOpts = spans.map(s => s.textContent.trim().replace(/^(?:[A-D]\.|\([A-D]\)|[①②③④]|[1-4]　)\s*/, ""));
        const curIdx = Math.max(0, "ABCD".indexOf(item.dataset.ans));
        const correct = rawOpts[curIdx] || rawOpts[0] || "";
        const finalOpts = count < rawOpts.length ? _txPickOptions(correct, rawOpts, count) : rawOpts;
        const f = _txFormatOptions(finalOpts, correct, fmt, false);
        item.dataset.ans = f.ans;
        item.dataset.choice = f.choice;
        item.querySelector(".ex-mcq-options, .mcq-options")?.replaceWith(
            Object.assign(document.createElement("div"), { innerHTML: f.html }).firstChild
        );
    });
}

function convertMatchingToMcq(sec, matchData, count, fmt) {
    if (!sec || !matchData.pairs.length) return;
    const listHtml = matchData.pairs.map(p => {
        const opts = _txPickOptions(p.correctText, matchData.allAnswers, count);
        const f = _txFormatOptions(opts, p.correctText, fmt, true);
        const isEn = typeof CURRENT_LANG === "undefined" || CURRENT_LANG === "🇬🇧 Tiếng Anh";
        const spkBtn = isEn ? `<button type="button" class="btn-speak-inline" contenteditable="false" data-text="${_txEsc(p.speakText)}" onclick="speakWord(this.dataset.text)">🔊</button>` : "";
        return `<div class="ex-mcq-item mcq-item" data-orig-id="${p.id}" data-ans="${_txEsc(f.ans)}" data-choice="${f.choice}" contenteditable="true">
            <div class="mcq-stem"><strong class="q-num">${p.id}. </strong><span>${_txEsc(p.qText)}</span> ${spkBtn}</div>
            ${f.html}</div>`;
    }).join("");
    sec.querySelector(".ex-match-table")?.outerHTML && (sec.querySelector(".ex-match-table").outerHTML =
        `<div class="ex-mcq-list" id="match-mcq-container">${listHtml}</div>`);
}

function convertFillToMcq(sec, count, fmt) {
    if (!sec) return;
    const wbBox = sec.querySelector("#wordbank-box");
    if (wbBox) wbBox.style.display = "none";
    const items = Array.from(sec.querySelectorAll("#fill-container > [data-ans]"));
    const pool = items.map(el => el.dataset.ans).filter(Boolean);
    const cont = sec.querySelector("#fill-container");
    if (cont) cont.className = "ex-mcq-list";
    items.forEach((el, i) => {
        const stem = (el.querySelector("span:not(.first-letter-hint)")?.textContent || "").trim();
        const correct = el.dataset.ans || "";
        const opts = _txPickOptions(correct, pool, count);
        const f = _txFormatOptions(opts, correct, fmt, false);
        el.className = "ex-mcq-item mcq-item";
        el.dataset.origId = el.dataset.origId || String(i + 1);
        el.dataset.ans = f.ans;
        el.dataset.choice = f.choice;
        el.innerHTML = `<div class="mcq-stem"><strong class="q-num">${i + 1}. </strong><span>${_txEsc(stem)}</span></div>${f.html}`;
    });
}

function convertFillToLetterBank(sec) {
    if (!sec) return;
    const items = Array.from(sec.querySelectorAll("#fill-container > [data-ans]"));
    const bank = examShuffle(items.map(el => el.dataset.ans).filter(Boolean));
    const letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
    const wbBox = sec.querySelector("#wordbank-box");
    if (wbBox) {
        wbBox.style.display = "";
        wbBox.innerHTML = bank.map((w, i) => `<span style="margin:0 10px;"><b>[${letters[i]}]</b> ${_txEsc(w)}</span>`).join("");
    }
    items.forEach(el => {
        const idx = Math.max(0, bank.indexOf(el.dataset.ans));
        el.dataset.ans = letters[idx];
        const sp = el.querySelector("span:not(.first-letter-hint)");
        if (sp) sp.textContent = sp.textContent.replace(/_{2,}/g, "（　　）");
        el.querySelector(".first-letter-hint")?.remove();
    });
}

function convertReadingToMcq(sec, matchData, count, fmt, paperLang) {
    if (!sec) return;
    const boxes = Array.from(sec.querySelectorAll(".ex-read-box[data-ans]"));
    if (!boxes.length) return;
    const clean = s => (paperLang && typeof stripVietnameseGloss === "function") ? stripVietnameseGloss(s, paperLang).trim() : String(s || "").trim();
    const rAnswers = boxes.map(b => clean(b.dataset.ans)).filter(Boolean);
    const extra = matchData.allAnswers.map(clean).filter(s => s && !/^[a-e]\s*[–-]\s*[a-e]/i.test(s));
    const mcqSpans = Array.from(document.querySelectorAll('.ws-section[data-sec="mcq"] .ex-mcq-options span, .ws-section[data-sec="mcq"] .mcq-options span'))
        .map(s => clean(s.textContent.replace(/^(?:[A-D]\.|\([A-D]\)|[①②③④]|[1-4]　)\s*/, ""))).filter(s => s && s.length > 2);
    const distPool = new Set(rAnswers.map(s => s.toLowerCase())).size >= count ? rAnswers : [...rAnswers, ...extra, ...mcqSpans];
    const langKey = paperLang || ((typeof CURRENT_LANG === "string" && CURRENT_LANG.includes("Tiếng Việt")) ? "vi" : "en");
    const wrap = document.createElement("div");
    wrap.className = "ex-mcq-list";
    boxes.forEach((box, i) => {
        const qClone = box.querySelector("strong")?.cloneNode(true);
        qClone?.querySelector(".q-num")?.remove();
        const qText = (qClone?.textContent || "").trim();
        const correct = rAnswers[i];
        const opts = _txPickOptions(correct, distPool, count, langKey);
        const f = _txFormatOptions(opts, correct, fmt, true);
        const div = document.createElement("div");
        div.className = "ex-mcq-item mcq-item";
        div.dataset.origId = String(i + 1);
        div.dataset.ans = f.ans;
        div.dataset.choice = f.choice;
        div.setAttribute("contenteditable", "true");
        div.innerHTML = `<div class="mcq-stem"><strong class="q-num">${i + 1}. </strong><span>${_txEsc(qText)}</span></div>${f.html}`;
        wrap.appendChild(div);
        box.remove();
    });
    sec.appendChild(wrap);
}

function convertScrambleToMcq(sec, fmt) {
    const cont = sec?.querySelector("#scramble-container");
    if (!cont) return;
    cont.className = "ex-mcq-list";
    cont.style.gridTemplateColumns = "1fr";
    Array.from(cont.querySelectorAll(".ex-scram-item")).forEach((row, i) => {
        const ansSent = (row.dataset.ans || "").trim();
        const clone = row.cloneNode(true);
        clone.querySelectorAll(".q-num, div").forEach(e => e.remove());
        const prompt = clone.textContent.trim();
        const punct = (ansSent.match(/[.!?]$/) || ["."])[0];
        const words = ansSent.replace(/[.!?]+$/, "").trim().split(/\s+/);
        const mkSent = arr => { const s = arr.join(" "); return s.charAt(0).toUpperCase() + s.slice(1) + punct; };
        const variants = [];
        for (let t = 0; t < 18 && variants.length < 3; t++) {
            const w = examShuffle(words.map((x, k) => k === 0 ? x.toLowerCase() : x));
            const cand = mkSent(w);
            if (cand.toLowerCase() !== ansSent.toLowerCase() && !variants.includes(cand)) variants.push(cand);
        }
        for (const pad of ["very much", "right now", "every day"]) {
            if (variants.length >= 3) break;
            const cand = mkSent([...words, pad]);
            if (cand.toLowerCase() !== ansSent.toLowerCase() && !variants.includes(cand)) variants.push(cand);
        }
        const opts = examShuffle([ansSent, ...variants.slice(0, 3)]);
        const f = _txFormatOptions(opts, ansSent, fmt, true);
        row.className = "ex-mcq-item mcq-item mcq-item-wide";
        row.dataset.origId = row.dataset.origId || String(i + 1);
        row.dataset.ans = f.ans;
        row.dataset.choice = f.choice;
        row.innerHTML = `<div class="mcq-stem"><strong class="q-num">${i + 1}. </strong><span>${_txEsc(prompt)}</span></div>${f.html}`;
    });
}

function convertScrambleToJlptStar(sec) {
    const cont = sec?.querySelector("#scramble-container");
    if (!cont) return;
    Array.from(cont.querySelectorAll(".ex-scram-item")).forEach((row, i) => {
        const ansRaw = (row.dataset.ans || "").trim();
        const punct = (ansRaw.match(/[。！？.!?]$/) || ["。"])[0];
        const target = ansRaw.replace(/[\s。！？.!?]+/g, "");
        const clone = row.cloneNode(true);
        clone.querySelectorAll(".q-num, div").forEach(e => e.remove());
        const toks = clone.textContent.split("/").map(t => t.trim()).filter(t => t && !/^[。！？.!?]$/.test(t));
        const used = Array(toks.length).fill(false), ordered = [];
        let rem = target;
        for (let step = 0; step < toks.length; step++) {
            let pick = toks.findIndex((t, k) => !used[k] && rem.startsWith(t.replace(/\s+/g, "")));
            if (pick < 0) pick = toks.findIndex((_, k) => !used[k]);
            used[pick] = true;
            ordered.push(toks[pick]);
            rem = rem.slice(toks[pick].replace(/\s+/g, "").length);
        }
        while (ordered.length < 4) ordered.push(["は", "が", "を", "に"][ordered.length] || "です");
        const prefix = ordered.slice(0, ordered.length - 4).join(" ");
        const four = ordered.slice(ordered.length - 4);
        const starWord = four[2];
        const uniq = [starWord];
        for (const tok of [...four, "は", "が", "を", "に", "へ", "で"]) {
            if (uniq.length >= 4) break;
            if (!uniq.includes(tok)) uniq.push(tok);
        }
        const opts = examShuffle(uniq);
        const f = _txFormatOptions(opts, starWord, "num", false);
        row.className = "ex-mcq-item mcq-item";
        row.dataset.origId = row.dataset.origId || String(i + 1);
        row.dataset.ans = f.ans;
        row.dataset.choice = f.choice;
        row.innerHTML = `<div class="mcq-stem"><strong class="q-num">${i + 1}. </strong><span>${_txEsc(prefix ? prefix + "　" : "")}＿＿　＿＿　★　＿＿${punct}</span></div>${f.html}`;
    });
}

function insertExamSpecBanner(bp) {
    const headerEl = document.querySelector(".ws-header");
    if (!headerEl || !bp || document.getElementById("vn-exam-box")) return;
    const box = document.createElement("div");
    box.id = "vn-exam-box";
    box.style.cssText = "display:grid; grid-template-columns: 122px 1fr; border:1.5px solid #1e293b; border-radius:6px; margin-bottom:8px; font-size:11.5px; background:#fff;";
    box.innerHTML = `<div class="exam-score-cell" style="border-right:1.5px solid #1e293b; padding:6px; text-align:center; font-weight:bold;">SCORE<div class="exam-raw-score"></div></div>
        <div style="padding:6px 10px;"><div style="font-weight:800; font-size:12.5px; color:#0f172a;">${_txEsc(bp.officialTitle || "")}</div>
        <div style="color:#334155; margin-top:2px; font-weight:600;">${_txEsc(bp.officialSpec || "")}</div></div>`;
    headerEl.insertAdjacentElement("afterend", box);
}
