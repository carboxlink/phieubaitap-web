/* =============================================================================
   EXAM STYLES — ÁP DỤNG DẠNG BÀI CHO 17 MẪU ĐỀ THI & 4 MẪU PHIẾU BÀI TẬP
   -----------------------------------------------------------------------------
   Phụ thuộc: exam_blueprints.js, exam_format.js, exam_transform.js.
   ============================================================================= */

function localizeVietnameseHeaders(sheet) {
    if (typeof localizeMathAndPrePrimaryHeaders === "function" && localizeMathAndPrePrimaryHeaders(sheet, CURRENT_BOOK, CURRENT_GRADE)) return;
    const brandLine = document.getElementById("ws-brand-line");
    if (brandLine && brandLine.innerText.includes("TỔ TIẾNG ANH")) {
        brandLine.innerText = "TRƯỜNG TIỂU HỌC ............................ - KHỐI TIỂU HỌC";
    }
    const studentLine = document.getElementById("ws-student-line");
    if (studentLine) {
        studentLine.innerText = "Họ và tên học sinh: ........................................................... Lớp: ............. Thời gian: 35 phút";
    }
    const wbLabel = document.getElementById("wordbank-label");
    if (wbLabel) wbLabel.innerText = "Từ ngữ gợi ý:";
    const akMap = { "ak-main-title": "ĐÁP ÁN & HƯỚNG DẪN CHẤM MÔN TIẾNG VIỆT", "ak-sec2-title": "Câu 2 - Nối vế câu",
        "ak-sec3-title": "Câu 3 - Trắc nghiệm", "ak-sec4-title": "Câu 4 - Điền từ vào chỗ trống",
        "ak-sec5-title": "Câu 5 - Sắp xếp câu", "ak-sec6-title": "Câu 6 - Đọc hiểu văn bản" };
    Object.entries(akMap).forEach(([id, txt]) => { const el = document.getElementById(id); if (el) el.innerText = txt; });
    const s = n => sheet.querySelector(`.ws-section[data-sec="${n}"]`);
    setSectionTitle(s("tracing"), "Câu 1. Luyện viết từ ngữ và ghi nhớ nghĩa (Tập viết chữ đẹp)");
    setSectionTitle(s("matching"), "Câu 2. Nối ô chữ ở cột A với ô chữ phù hợp ở cột B");
    setSectionTitle(s("mcq"), "Câu 3. Khoanh tròn vào chữ cái A, B, C hoặc D trước ý trả lời đúng");
    setSectionTitle(s("fill"), "Câu 4. Chọn từ ngữ thích hợp trong khung để điền vào chỗ trống");
    setSectionTitle(s("scramble"), "Câu 5. Sắp xếp các từ ngữ sau thành câu văn hoàn chỉnh");
    setSectionTitle(s("reading"), "Câu 6. Đọc đoạn văn sau và trả lời các câu hỏi bên dưới");
}

function _renderPictureTickCross(sec, vocabItems, showSentence) {
    if (!sec || vocabItems.length < 2) return;
    const flags = examBalancedFlags(vocabItems.length);
    const rows = vocabItems.map((it, idx) => {
        const ok = flags[idx], wIdx = (idx + 1) % vocabItems.length;
        const emo = ok ? getVisualEmoji(it.imageKeyword, it.word) : getVisualEmoji(vocabItems[wIdx].imageKeyword, vocabItems[wIdx].word);
        const label = showSentence
            ? `<span style="font-size:20px;">${emo}</span> ➔ <b>This is "${_txEsc(it.word)}".</b>`
            : `<span style="font-size:22px;">${emo}</span> <b style="font-size:15px;">${_txEsc(it.word)}</b> <span style="color:#2563eb;">${_txEsc(it.phonetic)}</span>`;
        return `<div data-ans="${ok ? "✓" : "✗"}" style="border:1px solid #94a3b8; border-radius:6px; padding:6px 10px; display:flex; align-items:center; justify-content:space-between; font-size:12.5px;">
            <span><b class="q-num">${idx + 1}.</b> ${label}</span><span class="exam-choice-box"></span></div>`;
    }).join("");
    sec.innerHTML = `<div class="ws-section-title section-title">Part 1</div><div class="ex-trace-grid" style="display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-top:6px;">${rows}</div>`;
}

function _renderCv7991TrueFalse(sec, vocabItems) {
    const valid = vocabItems.filter(v => v.word).map(v => ({ ...v, phonetic: v.phonetic || `/${v.word}/` })).slice(0, 4);
    if (!sec || valid.length < 4) { sec?.remove(); return; }
    const flags = examBalancedFlags(4);
    const rows = valid.map((it, idx) => {
        const ok = flags[idx];
        const alt = valid.find((v, k) => k !== idx && v.phonetic !== it.phonetic);
        const shownPh = ok ? it.phonetic : (alt ? alt.phonetic : "/əˈnʌðər/");
        return `<div class="exam-tf-item" data-ans="${ok ? "True" : "False"}" contenteditable="true">
            <span><strong class="q-num">${idx + 1}. </strong><b>(${"abcd"[idx]})</b> The word "<b>${_txEsc(it.word)}</b>" has the phonetic transcription <span style="color:#1e3a8a;">${_txEsc(shownPh)}</span>.</span>
            <span class="exam-tf-choices" contenteditable="false">[ True ] &nbsp; [ False ]</span></div>`;
    }).join("");
    sec.innerHTML = `<div class="ws-section-title section-title">True / False</div><div class="exam-tf-grid">${rows}</div>`;
}

function applyWorksheetStyle(style) {
    if (typeof unpaginateExamSheets === "function") unpaginateExamSheets();
    const sheet = document.querySelector(".sheet:not(#answer-key-sheet)");
    if (!sheet) return;
    const vocabItems = collectTracingVocab();
    const matchData = collectMatchingData(sheet);
    const isVi = CURRENT_LANG.includes("Tiếng Việt") || /tiếng việt|tiền tiểu học|hành trang|toán|khoa học tự nhiên/i.test(CURRENT_BOOK);
    const bp = getExamBlueprint(style, isVi);
    const g = parseInt(CURRENT_GRADE || "3", 10);
    const sec = n => sheet.querySelector(`.ws-section[data-sec="${n}"]`);

    if (isVi) localizeVietnameseHeaders(sheet);
    const customPack = { pre_primary_fun: window.renderPrePrimaryFunSheet, math_vertical: window.renderMathVerticalSheet, math_clock: window.renderMathClockSheet, math_review: window.renderMathReviewSheet }[style]; if (typeof customPack === "function") return customPack(sheet);
    if (style === "visual") {
        if (sec("matching") && vocabItems.length >= 4) {
            const sh = examShuffle(vocabItems);
            sec("matching").innerHTML = `<div class="ws-section-title section-title">Part 2. Look at the pictures and write the words (Nhìn tranh viết từ đúng)</div>
                <div style="display:grid; grid-template-columns:repeat(4,1fr); gap:10px; margin-top:8px;">${sh.map((it, idx) => `
                    <div data-ans="${_txEsc(it.word)}" style="border:1.5px solid #94a3b8; border-radius:8px; padding:10px 6px; text-align:center; background:#f8fafc;">
                        <div style="font-size:11px; font-weight:bold; text-align:left;" class="q-num">${idx + 1}.</div>
                        <div style="font-size:30px; margin-bottom:4px;">${getVisualEmoji(it.imageKeyword, it.word)}</div>
                        <div style="font-size:11px; color:#475569; margin-bottom:6px;">(${_txEsc(it.meaning)})</div>
                        <div style="border-bottom:1.5px dotted #0f172a; height:18px; width:85%; margin:0 auto;"></div>
                    </div>`).join("")}</div>`;
        }
    } else if (style === "vocab_games") {
        if (!vocabItems.length || !sec("matching") || !sec("mcq")) return;
        sec("matching").innerHTML = `<div class="ws-section-title section-title">Part 2. Fill in the missing letters (Điền chữ cái còn thiếu)</div>
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-top:6px;">${vocabItems.map((it, i) => `
                <div data-ans="${_txEsc(it.word)}" style="border:1px dashed #cbd5e1; padding:8px 12px; border-radius:6px; display:flex; justify-content:space-between; align-items:center;">
                    <span><b class="q-num">${i + 1}.</b> ${getVisualEmoji(it.imageKeyword, it.word)} <b style="letter-spacing:2px; font-size:15px; color:#1e40af;">${_txEsc(maskWord(it.word))}</b></span>
                    <span style="font-size:12px; color:#475569;">${_txEsc(it.meaning)}</span></div>`).join("")}</div>`;
        const wsData = buildWordSearchGrid(vocabItems.map(v => v.word), 9);
        const gridHtml = wsData.grid.map(r => `<tr>${r.map(c => `<td style="width:22px;height:22px;text-align:center;border:1px solid #94a3b8;font-weight:bold;font-size:12px;font-family:monospace;">${c}</td>`).join("")}</tr>`).join("");
        sec("mcq").innerHTML = `<div class="ws-section-title section-title">Part 3. Unscramble & Word Search (Xáo chữ & Tìm từ)</div>
            <div style="display:grid; grid-template-columns:1.15fr 0.85fr; gap:14px; align-items:start; margin-top:6px;">
                <div>${vocabItems.map((it, i) => `<div data-ans="${_txEsc(it.word)}" style="margin-bottom:9px; font-size:13px;"><b class="q-num">${i + 1}.</b>
                    <span style="background:#f1f5f9; padding:2px 6px; border-radius:4px; font-weight:bold;">${_txEsc(scrambleWordLetters(it.word))}</span>
                    <span style="color:#64748b; font-size:11px;">(${_txEsc(it.meaning)})</span> ➔ ___________________</div>`).join("")}</div>
                <div style="text-align:center;"><div style="font-size:11px; font-weight:bold; margin-bottom:4px;">🔍 Khoanh các từ: ${wsData.cleanWords.join(", ")}</div>
                    <table style="border-collapse:collapse; margin:0 auto;">${gridHtml}</table></div></div>`;
    } else if (style === "zh_tianzi") {
        insertExamSpecBanner({ officialTitle: "PHIẾU TẬP VIẾT CHỮ HÁN Ô ĐIỀN TỰ (田) & PINYIN", officialSpec: "Luyện nét bút Hán tự chuẩn theo bài học" });
        if (sec("tracing") && vocabItems.length) _renderTianziSection(sec("tracing"), vocabItems, false);
    } else if (style === "exam_15m") {
        removeExamSections(sheet, ["tracing", "reading"]);
        if (!isVi) convertMatchingToMcq(sec("matching"), matchData, 4, "dot");
        reorderExamSections(sheet, ["matching", "mcq", "fill", "scramble"]);
    } else if (style === "exam_term") {
        if (isVi) {
            if (g >= 2 || /toán|khoa học tự nhiên/i.test(CURRENT_BOOK)) removeExamSections(sheet, ["tracing"]);
            else sec("tracing")?.querySelectorAll(".ex-trace-item").forEach(r => {
                const w = r.querySelector(".trace-word-sample")?.innerText.trim();
                if (w && !r.dataset.ans) { r.dataset.ans = w; r.firstElementChild?.insertAdjacentHTML("afterbegin", '<b class="q-num"></b>'); }
            });
            reorderExamSections(sheet, ["matching", "mcq", "fill", "reading", "tracing", "scramble"]);
        } else if (g >= 6) {
            _renderCv7991TrueFalse(sec("tracing"), vocabItems);
            restyleExistingMcq(sheet, 4, "dot");
            convertMatchingToMcq(sec("matching"), matchData, 4, "dot");
            convertReadingToMcq(sec("reading"), matchData, 4, "dot", "en");
            reorderExamSections(sheet, ["mcq", "matching", "tracing", "fill", "reading", "scramble"]);
        } else if (sec("tracing") && vocabItems.length) {
            const sh = examShuffle(vocabItems.map((it, origIdx) => ({ ...it, origIdx })));
            sec("tracing").innerHTML = `<div class="ws-section-title section-title">Listen and number</div>
                <div class="ex-trace-grid" style="display:grid; grid-template-columns:repeat(2,1fr); gap:8px; margin-top:6px;">${sh.map((it, i) => `
                    <div data-ans="${it.origIdx + 1}" data-fixed-num="${"abcdefgh"[i]}" style="border:1px solid #cbd5e1; border-radius:6px; padding:6px 10px; display:flex; align-items:center; justify-content:space-between; font-size:12.5px;">
                        <span><b>${"abcdefgh"[i]}.</b> <span style="font-size:20px; margin-right:6px;">${getVisualEmoji(it.imageKeyword, it.word)}</span> <b>${_txEsc(it.word)}</b></span>
                        <span class="exam-choice-box"></span></div>`).join("")}</div>`;
        }
    } else if (style === "exam_lop10" || style === "exam_thpt") {
        removeExamSections(sheet, ["tracing"]);
        restyleExistingMcq(sheet, 4, "dot");
        convertMatchingToMcq(sec("matching"), matchData, 4, "dot");
        convertFillToMcq(sec("fill"), 4, "dot");
        convertScrambleToMcq(sec("scramble"), "dot");
        convertReadingToMcq(sec("reading"), matchData, 4, "dot", "en");
        reorderExamSections(sheet, style === "exam_lop10"
            ? ["mcq", "matching", "fill", "reading", "scramble"]
            : ["mcq", "matching", "fill", "scramble", "reading"]);
    } else if (style === "exam_ioe") {
        insertExamSpecBanner(bp);
        document.body.classList.add("hide-wordbank");
        const chkWb = document.getElementById("chk-wordbank");
        if (chkWb) chkWb.checked = false;
        if (sec("tracing") && vocabItems.length) {
            sec("tracing").innerHTML = `<div class="ws-section-title section-title">Section 1</div>
                <div class="ex-trace-grid" style="display:grid; grid-template-columns:repeat(2,1fr); gap:8px; margin-top:6px;">${vocabItems.map((it, i) => `
                    <div data-ans="${_txEsc(it.word)}" style="border:1px solid #cbd5e1; background:#f8fafc; padding:6px 10px; border-radius:6px; font-size:12.5px;">
                        <b class="q-num">${i + 1}.</b> ${getVisualEmoji(it.imageKeyword, it.word)} <span style="letter-spacing:1.5px; font-weight:bold; color:#b91c1c;">${_txEsc(maskWord(it.word).toUpperCase())}</span></div>`).join("")}</div>`;
        }
        convertMatchingToMcq(sec("matching"), matchData, 4, "dot");
        convertReadingToMcq(sec("reading"), matchData, 4, "dot", "en");
    } else if (style === "exam_trangnguyen") {
        insertExamSpecBanner(bp);
        removeExamSections(sheet, ["tracing"]);
        convertReadingToMcq(sec("reading"), matchData, 4, "dot", null);
    } else if (style === "exam_cambridge") {
        insertExamSpecBanner(bp);
        removeExamSections(sheet, ["scramble"]);
        _renderPictureTickCross(sec("tracing"), vocabItems, true);
        const tier = getCambridgeTier();
        if (tier.key === "starters" && sec("matching") && vocabItems.length >= 4) {
            sec("matching").innerHTML = `<div class="ws-section-title section-title">Part 2</div>
                <div class="ex-trace-grid" style="display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-top:6px;">${examShuffle(vocabItems).map((it, i) => `
                    <div data-ans="${_txEsc(it.word)}" style="border:1px dashed #cbd5e1; border-radius:6px; padding:6px 10px; font-size:12.5px; display:flex; justify-content:space-between; align-items:center;">
                        <span><b class="q-num">${i + 1}.</b> ${getVisualEmoji(it.imageKeyword, it.word)} <b style="background:#eff6ff; padding:2px 6px; border-radius:4px;">${_txEsc(scrambleWordLetters(it.word))}</b></span>
                        <span style="letter-spacing:3px; font-weight:bold;">${"_".repeat(Math.min(it.word.length, 10))}</span></div>`).join("")}</div>`;
        } else {
            convertMatchingToMcq(sec("matching"), matchData, 3, "dot");
        }
        restyleExistingMcq(sheet, 3, "dot");
    } else if (style === "exam_toefl") {
        insertExamSpecBanner(bp);
        if (isToeflJuniorMode()) {
            removeExamSections(sheet, ["tracing", "scramble"]);
            restyleExistingMcq(sheet, 4, "paren");
            convertFillToMcq(sec("fill"), 4, "paren");
            convertMatchingToMcq(sec("matching"), matchData, 4, "paren");
            convertReadingToMcq(sec("reading"), matchData, 4, "paren", "en");
            reorderExamSections(sheet, ["mcq", "fill", "matching", "reading"]);
        } else {
            removeExamSections(sheet, ["scramble"]);
            _renderPictureMcq(sec("tracing"), vocabItems, 3, "paren");
            convertMatchingToMcq(sec("matching"), matchData, 3, "paren");
            restyleExistingMcq(sheet, 3, "paren");
            convertFillToMcq(sec("fill"), 3, "paren");
            convertReadingToMcq(sec("reading"), matchData, 3, "paren", "en");
        }
    } else if (style === "exam_toeic") {
        _insertToeicHeaderBox(bp);
        removeExamSections(sheet, ["scramble"]);
        _renderPictureMcq(sec("tracing"), vocabItems, 4, "paren");
        convertMatchingToMcq(sec("matching"), matchData, 3, "paren");
        restyleExistingMcq(sheet, 4, "paren");
        convertFillToMcq(sec("fill"), 4, "paren");
        convertReadingToMcq(sec("reading"), matchData, 4, "paren", "en");
    } else if (style === "exam_hsk12") {
        insertExamSpecBanner(bp);
        removeExamSections(sheet, ["scramble", "reading"]);
        _renderPictureTickCross(sec("tracing"), vocabItems, false);
        _renderHskPictureLetterMatch(sec("mcq"), vocabItems);
        convertFillToLetterBank(sec("fill"));
        reorderExamSections(sheet, ["tracing", "mcq", "matching", "fill"]);
    } else if (style === "exam_hsk34") {
        insertExamSpecBanner(bp);
        convertFillToLetterBank(sec("fill"));
        convertReadingToMcq(sec("reading"), matchData, 4, "dot", "zh");
        if (sec("tracing") && vocabItems.length) _renderTianziSection(sec("tracing"), vocabItems, true);
        reorderExamSections(sheet, ["matching", "fill", "mcq", "reading", "scramble", "tracing"]);
    } else if (style === "exam_jlpt") {
        insertExamSpecBanner(bp);
        removeExamSections(sheet, ["tracing"]);
        restyleExistingMcq(sheet, 4, "num");
        convertFillToMcq(sec("fill"), 4, "num");
        convertScrambleToJlptStar(sec("scramble"));
        convertMatchingToMcq(sec("matching"), matchData, 4, "num");
        convertReadingToMcq(sec("reading"), matchData, 4, "num", "ja");
        reorderExamSections(sheet, ["mcq", "fill", "scramble", "matching", "reading"]);
    } else if (style === "exam_jft") {
        insertExamSpecBanner(bp);
        removeExamSections(sheet, ["tracing", "scramble"]);
        restyleExistingMcq(sheet, 4, "num");
        convertFillToMcq(sec("fill"), 4, "num");
        convertMatchingToMcq(sec("matching"), matchData, 4, "num");
        convertReadingToMcq(sec("reading"), matchData, 4, "num", "ja");
        reorderExamSections(sheet, ["mcq", "fill", "matching", "reading"]);
    } else if (style === "exam_topik" || style === "exam_epstopik") {
        insertExamSpecBanner(bp);
        removeExamSections(sheet, style === "exam_topik" ? ["tracing", "scramble"] : ["scramble"]);
        if (style === "exam_epstopik") _renderPictureMcq(sec("tracing"), vocabItems, 4, "circle");
        convertMatchingToMcq(sec("matching"), matchData, 4, "circle");
        restyleExistingMcq(sheet, 4, "circle");
        convertFillToMcq(sec("fill"), 4, "circle");
        convertReadingToMcq(sec("reading"), matchData, 4, "circle", "ko");
    }

    if (typeof applySmartMcqColumns === "function") applySmartMcqColumns(sheet);
    const readPass = sheet.querySelector(".ex-read-passage");
    if (readPass && (readPass.textContent || "").includes("||")) {
        readPass.innerHTML = readPass.textContent.split(/\s*\|\|\s*/).map(p => `<div style="margin-bottom:5px;">${_txEsc(p.trim())}</div>`).join("");
    }
}

function _renderPictureMcq(sec, vocabItems, count, fmt) {
    if (!sec || vocabItems.length < 2) return;
    const fillWords = Array.from(document.querySelectorAll('#fill-container > [data-ans]')).map(e => e.dataset.ans).filter(Boolean);
    const allWords = [...vocabItems.map(v => v.word), ...fillWords];
    const cols = (vocabItems.length % 3 === 0 && count === 4 && fmt === "paren") ? "repeat(3,1fr)" : (count === 4 && fmt === "paren" ? "repeat(4,1fr)" : "1fr 1fr");
    const cards = vocabItems.map((it, idx) => {
        const opts = _txPickOptions(it.word, allWords, count);
        const f = _txFormatOptions(opts, it.word, fmt, true);
        return `<div data-ans="${f.ans}" data-choice="${f.choice}" style="border:1px solid #94a3b8; border-radius:6px; padding:6px 8px; background:#fff; font-size:12px;">
            <div style="display:flex; align-items:center; gap:8px; margin-bottom:4px;"><b class="q-num">${idx + 1}. </b><span style="font-size:26px;">${getVisualEmoji(it.imageKeyword, it.word)}</span></div>
            ${f.html}</div>`;
    }).join("");
    sec.innerHTML = `<div class="ws-section-title section-title">Part 1</div><div class="ex-trace-grid" style="display:grid; grid-template-columns:${cols}; gap:8px; margin-top:6px;">${cards}</div>`;
}

function _insertToeicHeaderBox(bp) {
    const headerEl = document.querySelector(".ws-header");
    if (!headerEl || document.getElementById("vn-exam-box")) return;
    const box = document.createElement("div");
    box.id = "vn-exam-box";
    box.style.cssText = "display:grid; grid-template-columns: 0.95fr 1.05fr; border:2px solid #0f172a; border-radius:6px; margin-bottom:8px; font-size:11px; background:#fff;";
    box.innerHTML = `<div style="padding:7px 10px; border-right:1.5px solid #0f172a;">
            <div style="font-weight:800; font-size:12.5px; color:#0f172a;">${_txEsc(bp.officialTitle)}</div>
            <div style="color:#1e293b; font-weight:600; margin-top:2px;">${_txEsc(bp.officialSpec)}</div>
            <div style="color:#475569; margin-top:2px;">Directions: Mark your answers on the Answer Sheet. Do not write in the test book.</div>
            <div style="margin-top:4px; font-weight:bold;" id="toeic-score-line">Test Result: ________ / 50 correct</div></div>
        <div style="padding:6px 8px; background:#f8fafc;">
            <div style="font-weight:bold; text-align:center; border-bottom:1px solid #cbd5e1; padding-bottom:2px; margin-bottom:4px;">ANSWER SHEET (1–50)</div>
            <div id="toeic-answer-grid" style="display:grid; grid-template-columns:repeat(3,1fr); gap:1.5px 6px; font-family:monospace; font-size:9.5px;"></div></div>`;
    headerEl.insertAdjacentElement("afterend", box);
}

function _renderHskPictureLetterMatch(sec, vocabItems) {
    if (!sec || vocabItems.length < 4) return;
    const n = Math.min(6, vocabItems.length);
    const pictured = vocabItems.filter(v => !/[\u{1F1E6}-\u{1F1FF}]/u.test(getVisualEmoji(v.imageKeyword, v.word)));
    const bank = (pictured.length >= n ? pictured : vocabItems).slice(0, n);
    const letters = "ABCDEF";
    const prompts = examShuffle(bank.map((v, i) => ({ emoji: getVisualEmoji(v.imageKeyword, v.word), ans: letters[i] })));
    sec.innerHTML = `<div class="ws-section-title section-title">第二部分</div>
        <div id="wordbank-box" style="background:#f8fafc; border:1px solid #94a3b8; border-radius:6px; padding:6px; text-align:center; margin:5px 0; font-size:12.5px;">
            ${bank.map((v, i) => `<span style="margin:0 8px;"><b>[${letters[i]}]</b> ${_txEsc(v.word)} (${_txEsc(v.phonetic)})</span>`).join("")}</div>
        <div class="ex-trace-grid" style="display:grid; grid-template-columns:repeat(${Math.min(5, n)},1fr); gap:6px; font-size:12.5px; text-align:center;">
            ${prompts.map((p, i) => `<div data-ans="${p.ans}"><b class="q-num">${i + 1}. </b><span style="font-size:24px; vertical-align:middle;">${p.emoji}</span> <b>（　　）</b></div>`).join("")}</div>`;
}

function _renderTianziSection(sec, vocabItems, isExamPaper) {
    sec.innerHTML = `<div class="ws-section-title section-title">${isExamPaper ? "看拼音写汉字" : "看拼音写汉字 (Nhìn Pinyin và nghĩa, viết chữ Hán vào ô 田)"}</div>
        <div class="ex-trace-grid" style="display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-top:6px;">${vocabItems.map((it, i) => `
            <div ${isExamPaper ? `data-ans="${_txEsc(it.word)}"` : ""} style="border:1px solid #cbd5e1; border-radius:6px; padding:6px 8px; display:flex; justify-content:space-between; align-items:center;">
                <div><b><span class="q-num">${i + 1}. </span><span style="color:#1d4ed8; font-size:13.5px;">${_txEsc(it.phonetic)}</span></b>
                    ${isExamPaper ? "" : `<div style="font-size:11px; color:#475569;">${_txEsc(it.meaning)} <span style="color:#cbd5e1;">(Mẫu: ${_txEsc(it.word)})</span></div>`}</div>
                <div style="display:flex; gap:4px;">${Array.from({ length: Math.max(2, it.word.length) }).map(() =>
                    `<span style="display:inline-block; width:28px; height:28px; border:1.5px solid #dc2626; background:linear-gradient(to right,transparent 49%,#fca5a5 49%,#fca5a5 51%,transparent 51%),linear-gradient(to bottom,transparent 49%,#fca5a5 49%,#fca5a5 51%,transparent 51%);"></span>`).join("")}</div></div>`).join("")}</div>`;
}
