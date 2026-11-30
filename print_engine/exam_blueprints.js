/* =============================================================================
   EXAM BLUEPRINTS — CẤU TRÚC CHUẨN ĐỐI CHIẾU ĐỀ THI THỰC TẾ (BỘ GD&ĐT & QUỐC TẾ)
   ============================================================================= */

function isToeflJuniorMode() {
    const g = parseInt((typeof CURRENT_GRADE !== "undefined" ? CURRENT_GRADE : "1") || "1", 10);
    const b = (typeof CURRENT_BOOK !== "undefined" ? CURRENT_BOOK : "") || "";
    return /ETS|TOEIC|TOEFL/i.test(b) ? g >= 2 : g >= 6;
}

function getCambridgeTier() {
    const g = parseInt((typeof CURRENT_GRADE !== "undefined" ? CURRENT_GRADE : "3") || "3", 10);
    if (g <= 2) return { name: "Pre A1 Starters", parts: 5, qs: 25, mins: 20, key: "starters" };
    if (g <= 4) return { name: "A1 Movers", parts: 6, qs: 35, mins: 30, key: "movers" };
    return { name: "A2 Flyers", parts: 7, qs: 44, mins: 40, key: "flyers" };
}

const EXAM_BLUEPRINTS = {
    exam_15m_en: {
        kind: "vn", numbering: "continuous", qPrefix: "Question ", total: 10, end: "HẾT", singlePage: true,
        header: { title: "KIỂM TRA THƯỜNG XUYÊN (15 PHÚT)", subject: "TIẾNG ANH", minutes: 15, specNote: "Đề kiểm tra ngắn gọn trên 01 trang A4 · Thang điểm 10" },
        sections: {
            matching: { w: 2.5, t: "Part 1. Mark A, B, C, or D to indicate the suitable response. (Questions {range}) {pts}" },
            mcq: { w: 3.5, t: "Part 2. Mark A, B, C, or D to indicate the correct answer. (Questions {range}) {pts}" },
            fill: { w: 2.5, t: "Part 3. Complete each sentence with a suitable word from the box. (Questions {range}) {pts}" },
            scramble: { w: 1.5, t: "Part 4. Reorder the words to make complete sentences. (Questions {range}) {pts}" },
        },
    },
    exam_15m_vi: {
        kind: "vn", numbering: "alpha", total: 10, end: "HẾT", decimalComma: true, singlePage: true,
        header: { title: "KIỂM TRA THƯỜNG XUYÊN (15 PHÚT)", subject: "TIẾNG VIỆT", minutes: 15, specNote: "Đề kiểm tra ngắn gọn trên 01 trang A4 · Thang điểm 10" },
        sections: {
            matching: { w: 2.5, t: "Câu {sidx}. Nối mỗi ô ở cột A với ô phù hợp ở cột B. {pts}" },
            mcq: { w: 3.5, t: "Câu {sidx}. Khoanh vào chữ cái đặt trước câu trả lời đúng. {pts}" },
            fill: { w: 2.5, t: "Câu {sidx}. Chọn từ ngữ trong khung điền vào chỗ trống. {pts}" },
            scramble: { w: 1.5, t: "Câu {sidx}. Sắp xếp các từ ngữ thành câu hoàn chỉnh. {pts}" },
        },
    },
    exam_term_en: {
        kind: "vn", numbering: "per_part", total: 10, end: "THE END",
        header: { title: "KIỂM TRA ĐỊNH KỲ", subject: "TIẾNG ANH", minutes: 35 },
        groups: [{ label: "PART I. LISTENING", secs: ["tracing"] }, { label: "PART II. READING AND WRITING", secs: ["matching", "mcq", "fill", "scramble", "reading"] }],
        sections: {
            tracing: { w: 2.0, t: "Question {sidx}. Listen and number. Open audio at phieubaitap.net. {pts}" },
            matching: { w: 1.5, t: "Question {sidx}. Read and match. {pts}" },
            mcq: { w: 2.0, t: "Question {sidx}. Read and circle the correct answer A, B, C or D. {pts}" },
            fill: { w: 2.0, t: "Question {sidx}. Read and complete. Use the words in the box. {pts}" },
            scramble: { w: 1.5, t: "Question {sidx}. Reorder the words to make correct sentences. {pts}" },
            reading: { w: 1.0, t: "Question {sidx}. Read the passage and answer the questions. {pts}" },
        },
    },
    exam_term_en_thcs: {
        kind: "vn", numbering: "continuous", qPrefix: "Question ", total: 10, end: "HẾT", strict: true,
        header: { title: "KIỂM TRA ĐỊNH KỲ", subject: "TIẾNG ANH", minutes: 45, specNote: "Chuẩn Công văn 7991/BGDĐT-GDTrH: Phần I Trắc nghiệm 3 dạng thức (7,0đ) & Phần II Tự luận (3,0đ)" },
        groups: [{ label: "PART I. OBJECTIVE & MULTIPLE CHOICE", secs: ["mcq", "matching", "tracing", "fill"] }, { label: "PART II. READING & WRITING", secs: ["reading", "scramble"] }],
        sections: {
            mcq: { w: 2.5, t: "Part 1 – Multiple Choice: Mark A, B, C, or D to indicate the correct answer. (Questions {range}) {pts}" },
            matching: { w: 1.5, t: "Part 2 – Communication: Mark A, B, C, or D to indicate the suitable response. (Questions {range}) {pts}" },
            tracing: { w: 1.0, t: "Part 3 – True / False: Read the phonetic & lexical notes and mark True or False for a, b, c, d. (Questions {range}) {pts}" },
            fill: { w: 2.0, t: "Part 4 – Short Answer: Write ONE suitable word from the box in each blank. (Questions {range}) {pts}" },
            reading: { w: 1.0, t: "Part 5 – Reading Comprehension: Read the passage and mark A, B, C, or D to answer each question. (Questions {range}) {pts}" },
            scramble: { w: 2.0, t: "Part 6 – Sentence Writing: Reorder the words/phrases to write complete sentences. (Questions {range}) {pts}" },
        },
    },
    exam_term_vi: {
        kind: "vn", numbering: "alpha", total: 10, end: "HẾT", decimalComma: true,
        header: { title: "KIỂM TRA ĐỊNH KỲ", subject: "TIẾNG VIỆT", minutes: 35 },
        groups: [{ label: "I. ĐỌC HIỂU – LUYỆN TỪ VÀ CÂU", secs: ["matching", "mcq", "fill", "reading"] }, { label: "II. KIỂM TRA VIẾT", secs: ["tracing", "scramble"] }],
        sections: {
            matching: { w: 1.5, t: "Câu {sidx}. Nối mỗi ô ở cột A với ô phù hợp ở cột B. {pts}" },
            mcq: { w: 2.5, t: "Câu {sidx}. Khoanh vào chữ cái đặt trước câu trả lời đúng. {pts}" },
            fill: { w: 2.0, t: "Câu {sidx}. Chọn từ ngữ trong khung điền vào chỗ trống. {pts}" },
            reading: { w: 2.0, t: "Câu {sidx}. Đọc đoạn văn và trả lời câu hỏi. {pts}" },
            tracing: { w: 1.0, t: "Câu {sidx}. Tập chép / Viết đúng, đẹp các từ ngữ sau. {pts}" },
            scramble: { w: 1.0, t: "Câu {sidx}. Sắp xếp các từ ngữ thành câu hoàn chỉnh. {pts}" },
        },
    },
    exam_lop10: {
        kind: "vn", numbering: "continuous", qPrefix: "Question ", total: 10, end: "HẾT", strict: true,
        header: { title: "KỲ THI TUYỂN SINH VÀO LỚP 10 THPT", subject: "TIẾNG ANH", minutes: 60, specNote: "Cấu trúc chuẩn Sở GD&ĐT: 40 câu hỏi · Thời gian 60 phút · Thang điểm 10" },
        groups: [{ label: "PART I. PHONETICS, LEXICO-GRAMMAR & COMMUNICATION", secs: ["mcq", "matching", "fill"] }, { label: "PART II. READING COMPREHENSION & WRITING", secs: ["reading", "scramble"] }],
        sections: {
            mcq: { w: 4.5, t: "Mark the letter A, B, C, or D to indicate the correct answer to each question. (Questions {range}) {pts}" },
            matching: { w: 1.5, t: "Mark the letter A, B, C, or D to indicate the most suitable response to complete each exchange. (Questions {range}) {pts}" },
            fill: { w: 1.5, t: "Mark the letter A, B, C, or D to indicate the correct word for each blank. (Questions {range}) {pts}" },
            reading: { w: 1.25, t: "Read the following passage and mark A, B, C, or D to indicate the correct answer. (Questions {range}) {pts}" },
            scramble: { w: 1.25, t: "Mark the letter A, B, C, or D to indicate the correct sentence built from the given cues. (Questions {range}) {pts}" },
        },
    },
    exam_thpt: {
        kind: "vn", numbering: "continuous", qPrefix: "Question ", total: 10, end: "HẾT", strict: true,
        header: { title: "KỲ THI TỐT NGHIỆP THPT — ĐỀ THAM KHẢO CHUẨN MỚI", subject: "TIẾNG ANH", minutes: 50, specNote: "Cấu trúc chuẩn Bộ GD&ĐT (GDPT 2018): 40 câu trắc nghiệm khách quan (A, B, C, D) · 50 phút · Thang điểm 10" },
        sections: {
            mcq: { w: 4.5, t: "Read the texts/announcements and mark A, B, C, or D to indicate the correct option. (Questions {range}) {pts}" },
            matching: { w: 1.5, t: "Mark the letter A, B, C, or D to indicate the best arrangement / suitable exchange. (Questions {range}) {pts}" },
            fill: { w: 1.5, t: "Read the sentences and mark A, B, C, or D to indicate the correct word for each blank. (Questions {range}) {pts}" },
            scramble: { w: 1.25, t: "Mark the letter A, B, C, or D to indicate the sentence that best combines/builds the given cues. (Questions {range}) {pts}" },
            reading: { w: 1.25, t: "Read the following passage and mark A, B, C, or D to indicate the correct answer to each question. (Questions {range}) {pts}" },
        },
    },
    exam_ioe: {
        kind: "intl", numbering: "continuous", lang: "en",
        officialTitle: "INTERNET OLYMPIAD OF ENGLISH (IOE) — OFFICIAL SELF-PRACTICE TEST",
        officialSpec: "Standardized Self-Practice Paper: 40 Auto-Graded Questions (Questions 1–40) · 30 Minutes · Max Score: 400 Points (10 pts/Q)",
        sections: {
            tracing: { t: "Section 1 – Fill in the missing letters to complete the words. (Questions {range})" },
            matching: { t: "Section 2 – Choose the most suitable response A, B, C, or D. (Questions {range})" },
            mcq: { t: "Section 3 – Choose the best answer A, B, C, or D to complete each sentence. (Questions {range})" },
            fill: { t: "Section 4 – Write ONE suitable word in each blank (No Word Bank). (Questions {range})" },
            scramble: { t: "Section 5 – Rearrange the words/phrases to make a correct sentence. (Questions {range})" },
            reading: { t: "Section 6 – Read the passage and choose the correct answer A, B, C, or D. (Questions {range})" },
        },
    },
    exam_trangnguyen: {
        kind: "vn_contest", numbering: "continuous", decimalComma: true,
        officialTitle: "ĐỀ ÔN LUYỆN TRẠNG NGUYÊN TIẾNG VIỆT",
        officialSpec: "Cấu trúc vòng thi chính thức: 30 câu hỏi chấm máy tự động · Thời gian: 30 phút · Thang điểm: 300 điểm (10 điểm/câu)",
        sections: {
            matching: { t: "Phần 1 (Chuột vàng tài ba – Câu {range}): Ghép mỗi vế ở cột A với vế phù hợp ở cột B." },
            mcq: { t: "Phần 2 (Trắc nghiệm Luyện từ & câu – Câu {range}): Khoanh tròn chữ cái A, B, C hoặc D trước đáp án đúng." },
            fill: { t: "Phần 3 (Trâu vàng uyên bác – Câu {range}): Chọn từ ngữ thích hợp điền vào chỗ trống." },
            scramble: { t: "Phần 4 (Sắp xếp câu – Câu {range}): Sắp xếp các từ ngữ sau thành câu hoàn chỉnh." },
            reading: { t: "Phần 5 (Đọc hiểu văn bản – Câu {range}): Đọc đoạn văn và khoanh tròn câu trả lời đúng A, B, C hoặc D." },
        },
    },
    exam_cambridge: {
        kind: "intl", numbering: "per_part", lang: "en",
        officialTitle: "CAMBRIDGE ENGLISH QUALIFICATIONS — YOUNG LEARNERS (R&W)",
        officialSpec: "Pre A1 Starters (5 Parts · 25 Qs · 20') | A1 Movers (6 Parts · 35 Qs · 30') | A2 Flyers (7 Parts · 44 Qs · 40') · Max Award: 5 Shields",
        sections: {
            tracing: { t: "Part 1 – Look and read. Put a tick (✓) or a cross (✗) in the box." },
            matching: { t: "Part 2 – Read the question and choose the best answer. Circle A, B or C." },
            mcq: { t: "Part 3 – Read and choose the right words. Circle A, B or C." },
            fill: { t: "Part 4 – Read this. Choose a word from the box. Write the correct word next to numbers 1–{n}." },
            reading: { t: "Part 5 – Look at the text. Read and write short answers to the questions." },
        },
    },
    exam_toefl_primary: {
        kind: "intl", numbering: "continuous", lang: "en",
        officialTitle: "ETS TOEFL PRIMARY® READING — FULL PRACTICE TEST (36 QUESTIONS)",
        officialSpec: "Official Format: 36 Multiple-Choice Questions (3 options A, B, C) · Time: 30 Minutes · Scale Score: 101–115 (1–4 Badges)",
        sections: {
            tracing: { t: "Part 1 – Look at the picture. Read the words and choose (A), (B), or (C). (Questions {range})" },
            matching: { t: "Part 2 – Read the question and choose the best response (A), (B), or (C). (Questions {range})" },
            mcq: { t: "Part 3 – Choose the word or phrase (A), (B), or (C) that best completes each sentence. (Questions {range})" },
            fill: { t: "Part 4 – Read and choose the word (A), (B), or (C) that best fits each blank. (Questions {range})" },
            reading: { t: "Part 5 – Read the passage and answer Questions {range}. Choose (A), (B), or (C)." },
        },
    },
    exam_toefl_junior: {
        kind: "intl", numbering: "continuous", lang: "en",
        officialTitle: "ETS TOEFL JUNIOR® STANDARD — FULL SECTION TEST (42 QUESTIONS)",
        officialSpec: "Official Section Format: 42 Multiple-Choice Questions (Questions 1–42 · A, B, C, D) · 50 Minutes · Score Scale: 200–300",
        groups: [{ label: "SECTION I: LANGUAGE FORM AND MEANING", secs: ["mcq", "fill"] }, { label: "SECTION II: READING COMPREHENSION", secs: ["matching", "reading"] }],
        sections: {
            mcq: { t: "Questions {range}: Choose the word or phrase (A), (B), (C), or (D) that best completes each sentence." },
            fill: { t: "Questions {range}: Choose the word (A), (B), (C), or (D) that best completes each blank." },
            matching: { t: "Questions {range}: Read each exchange and choose the most appropriate response (A), (B), (C), or (D)." },
            reading: { t: "Questions {range} refer to the following passage(s). Choose the best answer (A), (B), (C), or (D)." },
        },
    },
    exam_toeic: {
        kind: "intl", numbering: "continuous", answerSheet: true, lang: "en",
        officialTitle: "ETS TOEIC® LISTENING & READING — COMPACT FULL TEST (50 QUESTIONS)",
        officialSpec: "Standardized 50-Question Paper (Questions 1–50 · 45 Minutes) · Modeled on Official ETS TOEIC® L&R Structure",
        groups: [
            { label: "SECTION I: LISTENING COMPREHENSION — PARTS 1 & 2 (Questions 1–16)", secs: ["tracing", "matching"] },
            { label: "SECTION II: READING COMPREHENSION — PARTS 5, 6 & 7 (Questions 17–50)", secs: ["mcq", "fill", "reading"] },
        ],
        sections: {
            tracing: { t: "PART 1 – Photographs (Questions {range}): Select the option (A), (B), (C), or (D) that best describes the picture." },
            matching: { t: "PART 2 – Question-Response (Questions {range}): Select the best response (A), (B), or (C) to each question." },
            mcq: { t: "PART 5 – Incomplete Sentences (Questions {range}): Select the word or phrase (A), (B), (C), or (D) that best completes the sentence." },
            fill: { t: "PART 6 – Text Completion (Questions {range}): Select the best word (A), (B), (C), or (D) for each blank." },
            reading: { t: "PART 7 – Reading Comprehension (Questions {range} refer to the following texts): Select the best answer (A), (B), (C), or (D)." },
        },
    },
    exam_hsk12: {
        kind: "intl", numbering: "continuous", lang: "zh",
        officialTitle: "汉语水平考试 HSK（一级 / 二级）标准阅读卷（共20题）",
        officialSpec: "官方阅读卷结构：共 4 部分 · 20 题（第 1–20 题 · 客观题含拼音）· 满分 100 分",
        groups: [{ label: "阅读理解（客观题 · 含拼音）", secs: ["tracing", "mcq", "matching", "fill"] }],
        sections: {
            tracing: { t: "第一部分　第{range}题：看图判断对（✓）错（✗）" },
            mcq: { t: "第二部分　第{range}题：看图选择对应的词语" },
            matching: { t: "第三部分　第{range}题：选择相对应的句子" },
            fill: { t: "第四部分　第{range}题：选词填空（将字母填在括号里）" },
        },
    },
    exam_hsk34: {
        kind: "intl", numbering: "continuous", lang: "zh",
        officialTitle: "汉语水平考试 HSK（三级 / 四级）阅读与书写标准卷（共40题）",
        officialSpec: "官方阅读与书写结构：共 6 部分 · 40 题（第 1–40 题 · 阅读＋书写）· 60 分钟",
        groups: [{ label: "一、阅 读", secs: ["matching", "fill", "mcq", "reading"] }, { label: "二、书 写", secs: ["scramble", "tracing"] }],
        sections: {
            matching: { t: "第一部分　第{range}题：给下面的句子选择对应的回答" },
            fill: { t: "第二部分　第{range}题：选词填空" },
            mcq: { t: "第三部分　第{range}题：选择正确答案" },
            reading: { t: "第四部分　第{range}题：阅读短文，选择正确答案" },
            scramble: { t: "第一部分　第{range}题：完成句子（连词成句）" },
            tracing: { t: "第二部分　第{range}题：看拼音写汉字" },
        },
    },
    exam_jlpt: {
        kind: "intl", numbering: "continuous", lang: "ja",
        officialTitle: "日本語能力試験（JLPT N5・N4）言語知識・読解 模擬試験（全35問）",
        officialSpec: "公式試験準拠：全 35 問（問1〜35 · マークシート4肢選択式 · 50分）",
        sections: {
            mcq: { t: "もんだい1　（　　）に なにを いれますか。1・2・3・4から いちばん いい ものを ひとつ えらんで ください。" },
            fill: { t: "もんだい2　ぶんの（　　）に 入る ことばを 1・2・3・4から ひとつ えらんで ください。" },
            scramble: { t: "もんだい3　つぎの ぶんの ＿＿★＿＿ に 入る ものは どれですか。1・2・3・4から いちばん いい ものを ひとつ えらんで ください。" },
            matching: { t: "もんだい4　つぎの ぶんを よんで、いちばん いい こたえを 1・2・3・4から ひとつ えらんで ください。" },
            reading: { t: "もんだい5　つぎの ぶんを よんで、しつもんに こたえて ください。1・2・3・4から いちばん いい ものを ひとつ えらんで ください。" },
        },
    },
    exam_jft: {
        kind: "intl", numbering: "continuous", lang: "ja",
        officialTitle: "国際交流基金日本語基礎テスト（JFT-Basic）模擬試験（全36問）",
        officialSpec: "公式試験構成準拠：全 36 問（問1〜36 · 全4肢選択方式 · 45分）",
        sections: {
            mcq: { t: "セクション1：文字と語彙（問{range}）—（　　）に 入る もっとも よい ものを 1・2・3・4から えらんで ください。" },
            fill: { t: "セクション2：語彙・表現（問{range}）— 空欄に 入る ことばを 1・2・3・4から えらんで ください。" },
            matching: { t: "セクション3：会話と表現（問{range}）— 会話の 返事として もっとも よい ものを 1・2・3・4から えらんで ください。" },
            reading: { t: "セクション4：読解（問{range}）— つぎの 文章を 読んで、質問の 答えを 1・2・3・4から えらんで ください。" },
        },
    },
    exam_topik: {
        kind: "intl", numbering: "continuous", lang: "ko",
        officialTitle: "한국어능력시험 (TOPIK I) 읽기 실전 모의고사 (총 40문항)",
        officialSpec: "공식 읽기 시험 구성: 총 40문항 (1~40번 · 읽기 60분 · 4지선다 객관식 · 만점 100점)",
        sections: {
            matching: { t: "※ [{range}] 다음 물음에 가장 알맞은 대답을 고르십시오." },
            mcq: { t: "※ [{range}] (   )에 들어갈 가장 알맞은 것을 고르십시오." },
            fill: { t: "※ [{range}] 다음 빈칸에 들어갈 가장 알맞은 단어를 고르십시오." },
            reading: { t: "※ [{range}] 다음을 읽고 물음에 답하십시오." },
        },
    },
    exam_epstopik: {
        kind: "intl", numbering: "continuous", lang: "ko",
        officialTitle: "고용허가제 한국어능력시험 (EPS-TOPIK) 실전 모의고사 (총 40문항)",
        officialSpec: "공식 시험 구성: 총 40문항 (1~40번 · 50분 · 4지선다 객관식 · 만점 200점 · 문항당 5점)",
        sections: {
            tracing: { t: "※ [{range}] 다음 그림을 보고 맞는 단어나 문장을 고르십시오." },
            matching: { t: "※ [{range}] 다음 질문에 알맞은 대답을 고르십시오." },
            mcq: { t: "※ [{range}] 빈칸에 들어갈 가장 알맞은 것을 고르십시오." },
            fill: { t: "※ [{range}] 다음 문장의 빈칸에 알맞은 단어를 고르십시오." },
            reading: { t: "※ [{range}] 다음 글을 읽고 물음에 답하십시오." },
        },
    },
};

const EXAM_PAPER_LANG = { exam_cambridge: "en", exam_toefl: "en", exam_toeic: "en", exam_ioe: "en", exam_hsk12: "zh", exam_hsk34: "zh", exam_jlpt: "ja", exam_jft: "ja", exam_topik: "ko", exam_epstopik: "ko" };
const EXAM_PAPER_LABELS = { en: { name: "Candidate Name", cls: "Candidate No.", score: "Total Score" }, zh: { name: "姓名", cls: "准考证号", score: "本卷得分" }, ja: { name: "氏名（なまえ）", cls: "受験番号", score: "得点" }, ko: { name: "성명 (이름)", cls: "수험번호", score: "득점" } };

function getExamBlueprint(style, isVietnameseSubject) {
    const g = parseInt((typeof CURRENT_GRADE !== "undefined" ? CURRENT_GRADE : "3") ?? "3", 10);
    const b = (typeof CURRENT_BOOK !== "undefined" ? CURRENT_BOOK : "") || "";
    if (/toán/i.test(b)) {
        if (style === "exam_15m") return { kind: "vn", numbering: "continuous", qPrefix: "Câu ", total: 10, end: "HẾT", decimalComma: true, singlePage: true, header: { title: "KIỂM TRA THƯỜNG XUYÊN (15 PHÚT)", subject: "TOÁN", minutes: 15, specNote: "Đề kiểm tra ngắn gọn trên 01 trang A4 · Thang điểm 10" }, sections: { matching: { w: 2.5, t: "Phần I (Câu {range}). Nối mỗi phép tính / biểu thức ở cột A với kết quả đúng ở cột B. {pts}" }, mcq: { w: 3.5, t: "Phần II (Câu {range}). Khoanh tròn vào chữ cái A, B, C hoặc D trước kết quả đúng. {pts}" }, fill: { w: 2.5, t: "Phần III (Câu {range}). Điền số hoặc kết quả thích hợp vào chỗ chấm. {pts}" }, scramble: { w: 1.5, t: "Phần IV (Câu {range}). Sắp xếp theo thứ tự đúng hoặc hoàn thiện công thức Toán học. {pts}" } } };
        if (style === "exam_term") return { kind: "vn", numbering: "continuous", qPrefix: "Câu ", total: 10, end: "HẾT", decimalComma: true, strict: g >= 6, header: { title: "KIỂM TRA ĐỊNH KỲ", subject: "TOÁN", minutes: g >= 6 ? 45 : 35, specNote: g >= 6 ? "Chuẩn Công văn 7991/BGDĐT-GDTrH: Trắc nghiệm & Tự luận vận dụng" : "Chuẩn Thông tư 27/2020/TT-BGDĐT · Thang điểm 10" }, groups: [{ label: "PHẦN I. TRẮC NGHIỆM KHÁCH QUAN & ĐIỀN KẾT QUẢ", secs: ["matching", "mcq", "fill"] }, { label: "PHẦN II. TỰ LUẬN & GIẢI TOÁN CÓ LỜI VĂN", secs: ["reading", "tracing", "scramble"] }], sections: { matching: { w: 1.5, t: "Dạng {sidx} (Câu {range}). Nối mỗi biểu thức ở cột A với giá trị đúng ở cột B. {pts}" }, mcq: { w: 3.0, t: "Dạng {sidx} (Câu {range}). Khoanh tròn chữ cái A, B, C hoặc D trước đáp án đúng. {pts}" }, fill: { w: 2.5, t: "Dạng {sidx} (Câu {range}). Điền số hoặc thuật ngữ Toán học thích hợp vào chỗ trống. {pts}" }, reading: { w: 2.0, t: "Dạng {sidx} (Câu {range}). Giải bài toán thực tế có lời văn sau. {pts}" }, tracing: { w: 0.5, t: "Dạng {sidx} (Câu {range}). Ghi nhớ và viết lại công thức Toán học trọng tâm. {pts}" }, scramble: { w: 0.5, t: "Dạng {sidx} (Câu {range}). Sắp xếp các số / biểu thức theo thứ tự yêu cầu. {pts}" } } };
        if (style === "exam_lop10" || style === "exam_thpt") return { kind: "vn", numbering: "continuous", qPrefix: "Câu ", total: 10, end: "HẾT", decimalComma: true, strict: true, header: { title: style === "exam_thpt" ? "KỲ THI TỐT NGHIỆP THPT — ĐỀ THAM KHẢO CHUẨN MỚI" : "KỲ THI TUYỂN SINH VÀO LỚP 10 THPT", subject: "TOÁN", minutes: 90, specNote: "Cấu trúc chuẩn Bộ/Sở GD&ĐT (GDPT 2018): 40 câu hỏi · 90 phút · Thang điểm 10" }, sections: { mcq: { w: 4.5, t: "Phần I (Câu {range}). Trắc nghiệm nhiều phương án lựa chọn (Chọn phương án đúng A, B, C hoặc D). {pts}" }, matching: { w: 1.5, t: "Phần II (Câu {range}). Xác định giá trị của biểu thức / mệnh đề Toán học tương ứng. {pts}" }, fill: { w: 1.5, t: "Phần III (Câu {range}). Trắc nghiệm trả lời ngắn / Chọn kết quả đúng điền vào chỗ trống. {pts}" }, scramble: { w: 1.25, t: "Phần IV (Câu {range}). Biến đổi công thức và hệ thức Toán học tương đương. {pts}" }, reading: { w: 1.25, t: "Phần V (Câu {range}). Bài toán thực tế vận dụng cao. {pts}" } } };
        if (style === "exam_trangnguyen") return { ...EXAM_BLUEPRINTS.exam_trangnguyen, officialTitle: "ĐỀ ÔN LUYỆN VIOLYMPIC & ĐẤU TRƯỜNG TOÁN HỌC", officialSpec: "Cấu trúc vòng thi chính thức: 30 câu hỏi Toán tư duy · Thời gian: 30 phút · Thang điểm: 300 điểm (10 điểm/câu)" };
    }
    if (/khoa học tự nhiên|khtn/i.test(b)) {
        if (style === "exam_15m") return { kind: "vn", numbering: "continuous", qPrefix: "Câu ", total: 10, end: "HẾT", decimalComma: true, singlePage: true, header: { title: "KIỂM TRA THƯỜNG XUYÊN (15 PHÚT)", subject: "KHOA HỌC TỰ NHIÊN", minutes: 15, specNote: "Đề kiểm tra ngắn gọn trên 01 trang A4 · Thang điểm 10" }, sections: { matching: { w: 2.5, t: "Phần I (Câu {range}). Nối mỗi khái niệm / đại lượng ở cột A với nội dung đúng ở cột B. {pts}" }, mcq: { w: 3.5, t: "Phần II (Câu {range}). Khoanh tròn chữ cái A, B, C hoặc D trước phương án đúng. {pts}" }, fill: { w: 2.5, t: "Phần III (Câu {range}). Điền giá trị hoặc thuật ngữ khoa học thích hợp vào chỗ chấm. {pts}" }, scramble: { w: 1.5, t: "Phần IV (Câu {range}). Sắp xếp từ ngữ thành phát biểu khoa học hoàn chỉnh. {pts}" } } };
        if (style === "exam_term") return { kind: "vn", numbering: "continuous", qPrefix: "Câu ", total: 10, end: "HẾT", decimalComma: true, strict: g >= 6, header: { title: "KIỂM TRA ĐỊNH KỲ", subject: "KHOA HỌC TỰ NHIÊN", minutes: 45, specNote: "Chuẩn Công văn 7991/BGDĐT-GDTrH: Phần I Trắc nghiệm khách quan & Phần II Tự luận" }, groups: [{ label: "I. TRẮC NGHIỆM KHÁCH QUAN", secs: ["matching", "mcq", "fill"] }, { label: "II. TỰ LUẬN", secs: ["reading", "tracing", "scramble"] }], sections: { matching: { w: 1.5, t: "Dạng {sidx} (Câu {range}). Nối mỗi khái niệm / đại lượng ở cột A với nội dung đúng ở cột B. {pts}" }, mcq: { w: 3.0, t: "Dạng {sidx} (Câu {range}). Khoanh tròn chữ cái A, B, C hoặc D trước phương án đúng. {pts}" }, fill: { w: 2.5, t: "Dạng {sidx} (Câu {range}). Điền giá trị hoặc thuật ngữ khoa học thích hợp vào chỗ trống. {pts}" }, reading: { w: 2.0, t: "Dạng {sidx} (Câu {range}). Đọc tình huống khoa học tự nhiên và giải thích / trả lời câu hỏi. {pts}" }, tracing: { w: 0.5, t: "Dạng {sidx} (Câu {range}). Trình bày khái niệm, đơn vị & công thức KHTN trọng tâm. {pts}" }, scramble: { w: 0.5, t: "Dạng {sidx} (Câu {range}). Hoàn thiện phát biểu khoa học từ các từ ngữ gợi ý. {pts}" } } };
    }
    if ((g === 0 || /tiền tiểu học|hành trang/i.test(b)) && style === "exam_15m") return { ...EXAM_BLUEPRINTS.exam_15m_vi, header: { title: "BÀI KHẢO SÁT HÀNH TRANG VÀO LỚP 1", subject: "TIỀN TIỂU HỌC (5–6 TUỔI)", minutes: 15, specNote: "Khảo sát nhẹ nhàng trên 01 trang A4 · Thang điểm 10" } };
    if (style === "exam_15m") return isVietnameseSubject ? EXAM_BLUEPRINTS.exam_15m_vi : EXAM_BLUEPRINTS.exam_15m_en;
    if (style === "exam_term") return isVietnameseSubject ? EXAM_BLUEPRINTS.exam_term_vi : (g >= 6 ? EXAM_BLUEPRINTS.exam_term_en_thcs : EXAM_BLUEPRINTS.exam_term_en);
    if (style === "exam_toefl") return isToeflJuniorMode() ? EXAM_BLUEPRINTS.exam_toefl_junior : EXAM_BLUEPRINTS.exam_toefl_primary;
    if (style === "exam_cambridge") {
        const tier = getCambridgeTier(), base = EXAM_BLUEPRINTS.exam_cambridge;
        const mTitle = tier.key === "starters" ? "Part 2 – Look at the pictures. Look at the letters. Write the words." : "Part 2 – Read the question and choose the best answer. Circle A, B or C.";
        return { ...base, officialTitle: `CAMBRIDGE ENGLISH QUALIFICATIONS — ${tier.name.toUpperCase()} (READING & WRITING)`, officialSpec: `Official ${tier.name} R&W Format: ${tier.parts} Parts · ${tier.qs} Questions · Time: ${tier.mins} Minutes · Max Award: 5 Shields`, sections: { ...base.sections, matching: { t: mTitle } } };
    }
    return EXAM_BLUEPRINTS[style] || null;
}
