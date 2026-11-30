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
    if (/^\s*[（(]\s*không\s+(?:dùng|điền|có)\s+[^()（）]+[)）]\s*$/i.test(text)) {
        return paperLang === "ja" ? "×（なし）" : (paperLang === "zh" || paperLang === "zh-py") ? "×" : paperLang === "ko" ? "×" : "Ø (no article)";
    }
    const cjkPaper = paperLang === "zh" || paperLang === "zh-py" || paperLang === "ja" || paperLang === "ko";
    const MARK = "\u0000";
    const out = text.replace(PAREN_RE, (m, inner) => {
        if (VI_LETTER_RE.test(inner) || _isPlainVietnamese(inner)) return MARK;
        if (cjkPaper && LATIN_RE.test(inner) && !CJK_RE.test(inner) && !/^\s*[A-Da-d]\s*$/.test(inner)) return MARK;
        return m;
    });
    return out.replace(/([.!?。！？…])\u0000\s*[.。]/g, "$1").replace(/\u0000/g, "");
}

function examPaperLang(style, isViSubject) {
    if (isViSubject) return null;
    if (style === "exam_hsk12") return "zh-py";
    if (EXAM_PAPER_LANG[style]) return EXAM_PAPER_LANG[style];
    const lg = (typeof CURRENT_LANG === "string" ? CURRENT_LANG : "") + " " + (typeof CURRENT_BOOK === "string" ? CURRENT_BOOK : "");
    if (/Trung|HSK|Hán/i.test(lg)) return "zh";
    if (/Nhật|Minna|JLPT|JFT/i.test(lg)) return "ja";
    if (/Hàn|TOPIK/i.test(lg)) return "ko";
    return "en";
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
        if (sec.dataset.sec !== "tracing" && sec.querySelectorAll("[data-ans]").length === 0) sec.remove();
    });
}

function stripGlossOnPaper(sheet, paperLang) {
    const skip = ".ws-header, .exam-official-header, #vn-exam-box, .ws-section-title, .section-title, .trace-meaning-wrap, .a4-footer-bar, script, style, .no-strip";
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
            if ((rest.match(/\p{L}/gu) || []).length === 0) return;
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
            const letter = badge ? (badge.innerText.match(/(\d{3}|[A-D])\s*$/i) || ["101"])[0].trim() : "101";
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
    if (badge) badge.innerText = (badge.innerText.match(/(\d{3}|[A-D])\s*$/i) || ["101"])[0].trim();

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
    if (toeicLine) toeicLine.textContent = `Test Result: ________ / ${total} correct`;
}

const STANDARD_SEC_TITLES = {
    en: {
        tracing: "Part 1. Trace the words and read aloud",
        matching: "Part 2. Match Column A with Column B",
        mcq: "Part 3. Choose the best answer (A, B, C or D)",
        fill: "Part 4. Fill in the blanks with the words from the box",
        scramble: "Part 5. Reorder the words to make correct sentences",
        reading: "Part 6. Read the passage and answer the questions",
        wb: "Word Bank:",
    },
    zh: {
        tracing: "第一部分：词语认读与书写练习",
        matching: "第二部分：连线匹配（将左栏与右栏对应的句子连接起来）",
        mcq: "第三部分：单项选择（选择正确的答案 A、B、C 或 D）",
        fill: "第四部分：选词填空",
        scramble: "第五部分：连词成句",
        reading: "第六部分：阅读理解",
        wb: "备选词语：",
    },
    ja: {
        tracing: "問題1　言葉の読み方と書き取り練習",
        matching: "問題2　左の文と右の文を正しく結びなさい",
        mcq: "問題3　（　　）に入れるのに最もよいものを一つ選びなさい",
        fill: "問題4　枠の中の言葉を使って文を完成させなさい",
        scramble: "問題5　言葉を並べ替えて正しい文を作りなさい",
        reading: "問題6　次の文章を読んで質問に答えなさい",
        wb: "語群：",
    },
    ko: {
        tracing: "제1부: 어휘 발음 및 쓰기 연습",
        matching: "제2부: 왼쪽과 오른쪽의 알맞은 문장을 연결하십시오",
        mcq: "제3부: 빈칸에 들어갈 가장 알맞은 것을 고르십시오",
        fill: "제4부: 보기의 단어를 사용하여 문장을 완성하십시오",
        scramble: "제5부: 단어를 바르게 배열하여 문장을 만드십시오",
        reading: "제6부: 다음 글을 읽고 질문에 답하십시오",
        wb: "<보기>",
    },
};

function localizeStandardForeignSections(sheet, lang, style) {
    if (!sheet || !lang || String(style || "standard").startsWith("exam_")) return;
    const map = STANDARD_SEC_TITLES[lang.slice(0, 2)];
    if (!map || typeof setSectionTitle !== "function") return;
    ["tracing", "matching", "mcq", "fill", "scramble", "reading"].forEach(k => {
        if (map[k]) setSectionTitle(sheet.querySelector(`.ws-section[data-sec="${k}"]`), map[k]);
    });
    const wb = document.getElementById("wordbank-label");
    if (wb && map.wb) wb.innerText = map.wb;
}

function localizeMathAndPrePrimaryHeaders(sheet, bookName, gradeVal) {
    const b = String(bookName || "");
    const g = parseInt(gradeVal ?? "1", 10);
    const brand = document.getElementById("ws-brand-line");
    const student = document.getElementById("ws-student-line");
    const wb = document.getElementById("wordbank-label");
    const s = n => sheet.querySelector(`.ws-section[data-sec="${n}"]`);

    if (g === 0 || b.includes("Tiền Tiểu Học")) {
        if (brand && brand.innerText.includes("....")) {
            brand.innerText = "TRƯỜNG MẦM NON / CLB TIỀN TIỂU HỌC ............................";
        }
        if (student) {
            student.innerText = "Họ và tên bé: ........................................................... Lớp: Mẫu giáo lớn (5–6 tuổi)";
        }
        if (wb) wb.innerText = "Chữ / Số gợi ý cho bé:";
        const akMain = document.getElementById("ak-main-title");
        if (akMain) akMain.innerText = "ĐÁP ÁN & HƯỚNG DẪN DÀNH CHO GIÁO VIÊN / PHỤ HUYNH (TIỀN TIỂU HỌC)";
        setSectionTitle(s("tracing"), "Bài 1. Bé tập tô chữ cái, chữ số và đọc to cùng cô giáo / ba mẹ");
        setSectionTitle(s("matching"), "Bài 2. Bé nối câu hỏi ở cột A với đáp án đúng ở cột B");
        setSectionTitle(s("mcq"), "Bài 3. Bé khoanh tròn vào chữ cái A, B, C hoặc D trước đáp án đúng");
        setSectionTitle(s("fill"), "Bài 4. Bé chọn chữ hoặc số trong khung để điền vào chỗ trống");
        setSectionTitle(s("scramble"), "Bài 5. Bé sắp xếp các từ hoặc các số theo đúng thứ tự");
        setSectionTitle(s("reading"), "Bài 6. Đọc bài ngắn & Trả lời câu hỏi tư duy chuẩn bị vào Lớp 1");
        return true;
    }

    if (b.includes("Toán")) {
        if (brand && brand.innerText.includes("....")) {
            brand.innerText = g >= 10
                ? "TRƯỜNG THPT ............................ - TỔ TOÁN HỌC"
                : (g >= 6 ? "TRƯỜNG THCS ............................ - TỔ TOÁN – TIN" : "TRƯỜNG TIỂU HỌC ............................ - TỔ TOÁN – TIN");
        }
        if (student) {
            const mins = g >= 10 ? 50 : (g >= 6 ? 45 : 35);
            student.innerText = `Họ và tên học sinh: ........................................................... Lớp: ............. Thời gian: ${mins} phút`;
        }
        if (wb) wb.innerText = "Số / Thuật ngữ gợi ý:";
        const akMap = {
            "ak-main-title": "ĐÁP ÁN & HƯỚNG DẪN CHẤM MÔN TOÁN",
            "ak-sec2-title": "Câu 2 - Nối phép tính / biểu thức",
            "ak-sec3-title": "Câu 3 - Trắc nghiệm Toán học",
            "ak-sec4-title": "Câu 4 - Điền số / kết quả",
            "ak-sec5-title": "Câu 5 - Sắp xếp & Quy tắc",
            "ak-sec6-title": "Câu 6 - Bài toán có lời văn / Vận dụng",
        };
        Object.entries(akMap).forEach(([id, txt]) => { const el = document.getElementById(id); if (el) el.innerText = txt; });
        setSectionTitle(s("tracing"), "Câu 1. Khái niệm, công thức & thuật ngữ Toán học trọng tâm");
        setSectionTitle(s("matching"), "Câu 2. Nối phép tính / biểu thức ở cột A với kết quả đúng ở cột B");
        setSectionTitle(s("mcq"), "Câu 3. Khoanh tròn vào chữ cái A, B, C hoặc D trước kết quả đúng");
        setSectionTitle(s("fill"), "Câu 4. Điền số hoặc thuật ngữ Toán học thích hợp vào chỗ chấm");
        setSectionTitle(s("scramble"), "Câu 5. Sắp xếp theo thứ tự đúng hoặc hoàn thiện quy tắc Toán học");
        setSectionTitle(s("reading"), "Câu 6. Bài toán thực tế có lời văn & Vận dụng giải toán");
        return true;
    }

    if (b.includes("Khoa Học Tự Nhiên") || /khtn/i.test(b)) {
        if (brand && brand.innerText.includes("....")) {
            brand.innerText = "TRƯỜNG THCS ............................ - TỔ KHOA HỌC TỰ NHIÊN";
        }
        if (student) {
            student.innerText = "Họ và tên học sinh: ........................................................... Lớp: ............. Thời gian: 45 phút";
        }
        if (wb) wb.innerText = "Thuật ngữ / Công thức gợi ý:";
        const akMap = {
            "ak-main-title": "ĐÁP ÁN & HƯỚNG DẪN CHẤM MÔN KHOA HỌC TỰ NHIÊN",
            "ak-sec2-title": "Câu 2 - Nối khái niệm / đại lượng",
            "ak-sec3-title": "Câu 3 - Trắc nghiệm KHTN",
            "ak-sec4-title": "Câu 4 - Điền thuật ngữ / giá trị",
            "ak-sec5-title": "Câu 5 - Hoàn thiện phát biểu khoa học",
            "ak-sec6-title": "Câu 6 - Tình huống khoa học & Vận dụng",
        };
        Object.entries(akMap).forEach(([id, txt]) => { const el = document.getElementById(id); if (el) el.innerText = txt; });
        setSectionTitle(s("tracing"), "Câu 1. Ghi nhớ khái niệm, đơn vị & công thức KHTN trọng tâm");
        setSectionTitle(s("matching"), "Câu 2. Nối khái niệm / đại lượng ở cột A với nội dung đúng ở cột B");
        setSectionTitle(s("mcq"), "Câu 3. Khoanh tròn vào chữ cái A, B, C hoặc D trước phương án đúng");
        setSectionTitle(s("fill"), "Câu 4. Điền giá trị hoặc thuật ngữ khoa học thích hợp vào chỗ chấm");
        setSectionTitle(s("scramble"), "Câu 5. Sắp xếp từ ngữ thành phát biểu khoa học hoàn chỉnh");
        setSectionTitle(s("reading"), "Câu 6. Đọc hiểu tình huống khoa học tự nhiên & Vận dụng thực tế");
        return true;
    }
    return false;
}

function applyExamPaperLanguage(style, bp, isViSubject, total) {
    const sheet = document.querySelector(".sheet:not(#answer-key-sheet)");
    if (!sheet) return;
    const lang = examPaperLang(style, isViSubject);
    const intl = !!lang && (bp && bp.kind === "intl");
    localizeIntlPaperHeader(sheet, intl ? lang : null, total, style);
    localizeStandardForeignSections(sheet, lang, style);
    sheet.classList.toggle("exam-hide-gloss", !!lang);
    sheet.classList.toggle("exam-hide-romaji", lang === "zh" || lang === "ja" || lang === "ko");
    sheet.querySelectorAll(".visual-badge").forEach(b =>
        b.classList.toggle("exam-intl-hide", !!lang && /[\u{1F1E6}-\u{1F1FF}]/u.test(b.textContent)));
    if (lang) sheet.querySelectorAll(".first-letter-hint").forEach(h => {
        h.textContent = h.textContent.replace(/^\(\s*Gợi ý:\s*/, "(");
    });
    if (lang) stripGlossOnPaper(sheet, lang);
}
