/* =============================================================================
   EXAM BLUEPRINTS — CẤU TRÚC CHUẨN ĐỐI CHIẾU ĐỀ THI THỰC TẾ (14 BIẾN THỂ)
   -----------------------------------------------------------------------------
   Mọi thông số (số câu, thời gian, thang điểm, dạng bài, lời dẫn) bám sát quy chế
   chính thức hiện hành:
   - Bộ GD&ĐT: TT 27/2020 (Tiểu học 35', thang 10), CV 7991/2024 (THCS 45', thang 10),
     Đề TN THPT từ 2025 (40 câu trắc nghiệm A–D · 50 phút · thang 10).
   - ETS TOEIC® L&R: 200 câu trắc nghiệm (Listening 100 câu/45' · Reading 100 câu/75',
     tổng 120 phút), thang điểm 10–990 (mỗi kỹ năng 5–495); Part 2 có 3 lựa chọn A–C.
   - ETS TOEFL Primary® Reading (36 câu A–C · 30' · 101–115) & TOEFL Junior® Standard
     (126 câu A–D · 115' · 600–900).
   - Cambridge YLE R&W: Pre A1 Starters (5 Parts · 25 câu · 20'), A1 Movers (6 Parts ·
     35 câu · 30'), A2 Flyers (7 Parts · 44 câu · 40') — tối đa 5 Khiên (Shields).
   - CTI HSK: HSK 1 (40 câu · 40' · 200đ), HSK 2 (60 câu · 55' · 200đ, không có Viết),
     HSK 3 (80 câu · 90' · 300đ, có Đọc + Viết), HSK 4 (100 câu · 105' · 300đ).
   - Japan Foundation: JLPT N5 (90' · 180đ) / N4 (105' · 180đ) 100% trắc nghiệm 1–4 + ★;
     JFT-Basic A2 (CBT ~50 câu · 60' · 250đ, đạt ≥ 200đ, không có câu ★).
   - NIIED TOPIK I (70 câu ①–④ · 100' · 200đ, không có Viết) & HRD EPS-TOPIK
     (40 câu ①–④ · 50' · 200đ).
   - IOE (200 câu · 30' · 2.000đ) & Trạng Nguyên Tiếng Việt (30 câu · 30' · 300đ).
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
    exam_term_en: {
        kind: "vn", numbering: "per_part", total: 10, end: "THE END",
        header: { title: "KIỂM TRA ĐỊNH KỲ", subject: "TIẾNG ANH", minutes: 35 },
        groups: [
            { label: "PART I. LISTENING", secs: ["tracing"] },
            { label: "PART II. READING AND WRITING", secs: ["matching", "mcq", "fill", "scramble", "reading"] },
        ],
        sections: {
            tracing: { w: 2.0, t: "Question {sidx}. Listen and number. Scan the QR code to listen. {pts}" },
            matching: { w: 1.5, t: "Question {sidx}. Read and match. {pts}" },
            mcq: { w: 2.0, t: "Question {sidx}. Read and circle the correct answer A, B, C or D. {pts}" },
            fill: { w: 2.0, t: "Question {sidx}. Read and complete. Use the words in the box. {pts}" },
            scramble: { w: 1.5, t: "Question {sidx}. Reorder the words to make correct sentences. {pts}" },
            reading: { w: 1.0, t: "Question {sidx}. Read the passage and answer the questions. {pts}" },
        },
    },
    exam_term_en_thcs: {
        kind: "vn", numbering: "continuous", qPrefix: "Question ", total: 10, end: "THE END", strict: true,
        header: { title: "KIỂM TRA ĐỊNH KỲ", subject: "TIẾNG ANH", minutes: 45 },
        groups: [
            { label: "PART I. MULTIPLE CHOICE", secs: ["matching", "mcq", "fill"] },
            { label: "PART II. READING & WRITING", secs: ["reading", "scramble"] },
        ],
        sections: {
            matching: { w: 2.0, t: "Mark the letter A, B, C, or D to indicate the most suitable response. (Questions {range}) {pts}" },
            mcq: { w: 2.5, t: "Mark the letter A, B, C, or D to indicate the correct answer to each question. (Questions {range}) {pts}" },
            fill: { w: 2.5, t: "Read and choose the correct word A, B, C, or D for each blank. (Questions {range}) {pts}" },
            reading: { w: 1.5, t: "Read the passage and mark the letter A, B, C, or D to answer each question. (Questions {range}) {pts}" },
            scramble: { w: 1.5, t: "Reorder the words/phrases to make complete sentences. (Questions {range}) {pts}" },
        },
    },
    exam_term_vi: {
        kind: "vn", numbering: "alpha", total: 10, end: "HẾT", decimalComma: true,
        header: { title: "KIỂM TRA ĐỊNH KỲ", subject: "TIẾNG VIỆT", minutes: 35 },
        groups: [
            { label: "I. ĐỌC HIỂU – LUYỆN TỪ VÀ CÂU", secs: ["matching", "mcq", "fill", "reading"] },
            { label: "II. KIỂM TRA VIẾT", secs: ["tracing", "scramble"] },
        ],
        sections: {
            matching: { w: 1.5, t: "Câu {sidx}. Nối mỗi ô ở cột A với ô phù hợp ở cột B. {pts}" },
            mcq: { w: 2.5, t: "Câu {sidx}. Khoanh vào chữ cái đặt trước câu trả lời đúng. {pts}" },
            fill: { w: 2.0, t: "Câu {sidx}. Chọn từ ngữ trong khung điền vào chỗ trống. {pts}" },
            reading: { w: 2.0, t: "Câu {sidx}. Đọc đoạn văn và trả lời câu hỏi. {pts}" },
            tracing: { w: 1.0, t: "Câu {sidx}. Tập chép / Viết đúng, đẹp các từ ngữ sau. {pts}" },
            scramble: { w: 1.0, t: "Câu {sidx}. Sắp xếp các từ ngữ thành câu hoàn chỉnh. {pts}" },
        },
    },
    exam_thpt: {
        kind: "vn", numbering: "continuous", qPrefix: "Question ", total: 10, end: "THE END", strict: true,
        header: {
            title: "KỲ THI TỐT NGHIỆP THPT — ĐỀ LUYỆN TẬP",
            subject: "TIẾNG ANH",
            minutes: 50,
            specNote: "Cấu trúc chuẩn Bộ GD&ĐT: 40 câu trắc nghiệm khách quan (A, B, C, D) · 50 phút · Thang điểm 10",
        },
        sections: {
            mcq: { w: 2.5, t: "Mark the letter A, B, C, or D to indicate the correct answer to each of the following questions. (Questions {range}) {pts}" },
            matching: { w: 2.0, t: "Mark the letter A, B, C, or D to indicate the most suitable response to complete each exchange. (Questions {range}) {pts}" },
            fill: { w: 2.5, t: "Read the sentences and mark the letter A, B, C, or D to indicate the correct word for each blank. (Questions {range}) {pts}" },
            scramble: { w: 1.5, t: "Mark the letter A, B, C, or D to indicate the correct sentence built from the given words/phrases. (Questions {range}) {pts}" },
            reading: { w: 1.5, t: "Read the following passage and mark the letter A, B, C, or D to indicate the correct answer to each question. (Questions {range}) {pts}" },
        },
    },
    exam_ioe: {
        kind: "intl", numbering: "continuous", lang: "en",
        officialTitle: "INTERNET OLYMPIAD OF ENGLISH (IOE) — PRACTICE TEST",
        officialSpec: "Official Contest Format: 200 Auto-Graded Questions · 30 Minutes · Max Score: 2,000 Points (10 pts/question)",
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
        officialTitle: "ETS TOEFL PRIMARY® READING — PRACTICE EXCERPT",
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
        officialTitle: "ETS TOEFL JUNIOR® STANDARD — PRACTICE EXCERPT",
        officialSpec: "Official Format: 126 Multiple-Choice Questions (A, B, C, D) · 115 Minutes (Listening 40' · Language Form & Meaning 25' · Reading 50') · Score: 600–900",
        groups: [
            { label: "SECTION I: LANGUAGE FORM AND MEANING", secs: ["mcq", "fill"] },
            { label: "SECTION II: READING COMPREHENSION", secs: ["matching", "reading"] },
        ],
        sections: {
            mcq: { t: "Questions {range}: Choose the word or phrase (A), (B), (C), or (D) that best completes each sentence." },
            fill: { t: "Questions {range}: Choose the word (A), (B), (C), or (D) that best completes each blank." },
            matching: { t: "Questions {range}: Read each exchange and choose the most appropriate response (A), (B), (C), or (D)." },
            reading: { t: "Questions {range} refer to the following passage. Choose the best answer (A), (B), (C), or (D)." },
        },
    },
    exam_toeic: {
        kind: "intl", numbering: "toeic", answerSheet: true, lang: "en",
        officialTitle: "ETS TOEIC® LISTENING & READING — PRACTICE EXCERPT",
        officialSpec: "Official TOEIC® L&R Format: 200 Multiple-Choice Questions · 120 Minutes (Listening 45' / 100 Qs · Reading 75' / 100 Qs) · Scaled Score: 10–990 (495 + 495)",
        start: { tracing: 1, matching: 7, mcq: 101, fill: 131, reading: 147 },
        groups: [
            { label: "SECTION I: LISTENING COMPREHENSION (Official: Parts 1–4 · 100 Questions · 45 Minutes · 5–495 Pts)", secs: ["tracing", "matching"] },
            { label: "SECTION II: READING COMPREHENSION (Official: Parts 5–7 · 100 Questions · 75 Minutes · 5–495 Pts)", secs: ["mcq", "fill", "reading"] },
        ],
        sections: {
            tracing: { t: "PART 1 – Photographs (Questions {range}): Select the option (A), (B), (C), or (D) that best describes the picture." },
            matching: { t: "PART 2 – Question-Response (Questions {range}): Select the best response (A), (B), or (C) to each question." },
            mcq: { t: "PART 5 – Incomplete Sentences (Questions {range}): Select the word or phrase (A), (B), (C), or (D) that best completes the sentence." },
            fill: { t: "PART 6 – Text Completion (Questions {range}): Select the best word (A), (B), (C), or (D) for each blank." },
            reading: { t: "PART 7 – Reading Comprehension (Questions {range} refer to the following text): Select the best answer (A), (B), (C), or (D)." },
        },
    },
    exam_hsk12: {
        kind: "intl", numbering: "continuous", lang: "zh",
        officialTitle: "汉语水平考试 HSK（一级 / 二级）阅读练习卷",
        officialSpec: "官方考试结构：HSK一级 40题·40分钟 ／ HSK二级 60题·55分钟（听力＋阅读，无书写）· 满分200分（120分合格）",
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
        officialTitle: "汉语水平考试 HSK（三级 / 四级）阅读与书写练习卷",
        officialSpec: "官方考试结构：HSK三级 80题·90分钟 ／ HSK四级 100题·105分钟（听力＋阅读＋书写）· 满分300分（180分合格）",
        groups: [
            { label: "一、阅 读", secs: ["matching", "fill", "mcq", "reading"] },
            { label: "二、书 写", secs: ["scramble", "tracing"] },
        ],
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
        officialTitle: "日本語能力試験（JLPT N5・N4）練習問題",
        officialSpec: "公式試験構成：全科目マークシート4肢選択式（N5：計90分・合格80/180点 ／ N4：計105分・合格90/180点）・満点180点",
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
        officialTitle: "国際交流基金日本語基礎テスト（JFT-Basic）練習問題",
        officialSpec: "公式試験構成：CBT方式・約50問・60分・全選択肢方式（記述なし）・総合得点 10〜250点（判定基準点 200点以上）",
        sections: {
            mcq: { t: "セクション1：文字と語彙（問{range}）—（　　）に 入る もっとも よい ものを 1・2・3・4から えらんで ください。" },
            fill: { t: "セクション2：語彙・表現（問{range}）— 空欄に 入る ことばを 1・2・3・4から えらんで ください。" },
            matching: { t: "セクション3：会話と表現（問{range}）— 会話の 返事として もっとも よい ものを 1・2・3・4から えらんで ください。" },
            reading: { t: "セクション4：読解（問{range}）— つぎの 文章を 読んで、質問の 答えを 1・2・3・4から えらんで ください。" },
        },
    },
    exam_topik: {
        kind: "intl", numbering: "continuous", lang: "ko",
        officialTitle: "한국어능력시험 (TOPIK I) 읽기 연습 문제",
        officialSpec: "공식 시험 구성: 총 70문항 (듣기 30문항 40분 · 읽기 40문항 60분, 총 100분) · 4지선다 객관식 (쓰기 없음) · 만점 200점 (1급 80점 · 2급 140점)",
        sections: {
            matching: { t: "※ [{range}] 다음 물음에 가장 알맞은 대답을 고르십시오." },
            mcq: { t: "※ [{range}] (   )에 들어갈 가장 알맞은 것을 고르십시오." },
            fill: { t: "※ [{range}] 다음 빈칸에 들어갈 가장 알맞은 단어를 고르십시오." },
            reading: { t: "※ [{range}] 다음을 읽고 물음에 답하십시오." },
        },
    },
    exam_epstopik: {
        kind: "intl", numbering: "continuous", lang: "ko",
        officialTitle: "고용허가제 한국어능력시험 (EPS-TOPIK) 연습 문제",
        officialSpec: "공식 시험 구성: 총 40문항 (읽기 20문항 25분 · 듣기 20문항 25분, 총 50분) · 4지선다 객관식 · 만점 200점 (문항당 5점)",
        sections: {
            tracing: { t: "※ [{range}] 다음 그림을 보고 맞는 단어나 문장을 고르십시오." },
            matching: { t: "※ [{range}] 다음 질문에 알맞은 대답을 고르십시오." },
            mcq: { t: "※ [{range}] 빈칸에 들어갈 가장 알맞은 것을 고르십시오." },
            fill: { t: "※ [{range}] 다음 문장의 빈칸에 알맞은 단어를 고르십시오." },
            reading: { t: "※ [{range}] 다음 글을 읽고 물음에 답하십시오." },
        },
    },
};

const EXAM_PAPER_LANG = {
    exam_cambridge: "en", exam_toefl: "en", exam_toeic: "en", exam_ioe: "en",
    exam_hsk12: "zh", exam_hsk34: "zh", exam_jlpt: "ja", exam_jft: "ja",
    exam_topik: "ko", exam_epstopik: "ko",
};

const EXAM_PAPER_LABELS = {
    en: { name: "Candidate Name", cls: "Candidate No.", score: "Excerpt Score" },
    zh: { name: "姓名", cls: "准考证号", score: "本卷得分" },
    ja: { name: "氏名（なまえ）", cls: "受験番号", score: "得点" },
    ko: { name: "성명 (이름)", cls: "수험번호", score: "득점" },
};

function getExamBlueprint(style, isVietnameseSubject) {
    const g = parseInt((typeof CURRENT_GRADE !== "undefined" ? CURRENT_GRADE : "3") || "3", 10);
    if (style === "exam_term") {
        if (isVietnameseSubject) return EXAM_BLUEPRINTS.exam_term_vi;
        return g >= 6 ? EXAM_BLUEPRINTS.exam_term_en_thcs : EXAM_BLUEPRINTS.exam_term_en;
    }
    if (style === "exam_toefl") {
        return isToeflJuniorMode() ? EXAM_BLUEPRINTS.exam_toefl_junior : EXAM_BLUEPRINTS.exam_toefl_primary;
    }
    if (style === "exam_cambridge") {
        const tier = getCambridgeTier();
        const base = EXAM_BLUEPRINTS.exam_cambridge;
        const mTitle = tier.key === "starters"
            ? "Part 2 – Look at the pictures. Look at the letters. Write the words."
            : "Part 2 – Read the question and choose the best answer. Circle A, B or C.";
        return {
            ...base,
            officialTitle: `CAMBRIDGE ENGLISH QUALIFICATIONS — ${tier.name.toUpperCase()} (READING & WRITING)`,
            officialSpec: `Official ${tier.name} R&W Format: ${tier.parts} Parts · ${tier.qs} Questions · Time: ${tier.mins} Minutes · Max Award: 5 Shields`,
            sections: { ...base.sections, matching: { t: mTitle } },
        };
    }
    return EXAM_BLUEPRINTS[style] || null;
}
