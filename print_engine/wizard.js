/* =============================================================================
   PICK WIZARD — BẢNG HƯỚNG DẪN CHỌN BÀI "EM BÉ CŨNG DÙNG ĐƯỢC"
   -----------------------------------------------------------------------------
   Mở trang lần đầu (chưa có ?wid=) -> hiện bảng hỏi từng bước, mỗi bước 1 câu ngắn:
     Tiếng gì? -> Sách nào? -> Lớp mấy? -> Bài nào? -> Kiểu phiếu? -> Tạo phiếu
   - Tự BỎ QUA bước chỉ có 1 lựa chọn (vd. Tiếng Trung chỉ có 1 sách, 1 trình độ).
   - Dùng lại dữ liệu & logic có sẵn của trang: LANG_TREE, POOL_KEYS, sortBooksForLanguage,
     formatGradeLabel, isCertificationBook, filterStylesFor -> luôn khớp thanh công cụ.
   - Nút 🔊 đọc to câu hỏi (giúp bé chưa đọc thạo). Esc = đóng. Bàn phím đi được hết.
   ============================================================================= */
(function () {
    const SEEN_KEY = "pbt_wizard_seen_v1";
    // Cờ quốc gia (🇬🇧...) hiện thành chữ "GB" trên Windows -> dùng câu chào của chính ngôn ngữ đó
    const LANG_GREETING = { "Tiếng Anh": "Hello", "Toán học": "1 + 2 = 3", "Tiếng Việt": "Xin chào", "KHTN (6–9)": "Khoa học", "Tiền Tiểu học": "Bé 5–6 tuổi", "Tiếng Trung": "你好", "Tiếng Nhật": "こんにちは", "Tiếng Hàn": "안녕" };
    const langName = l => l.replace(/^[^\p{L}]+/u, "").trim();      // "🇬🇧 Tiếng Anh" -> "Tiếng Anh"
    const STYLE_FRIENDLY = {
        standard: ["📄", "Phiếu bài tập", "Đủ các dạng bài, có đáp án"],
        pre_primary_fun: ["🎨", "Tô màu & Kéo bút chì nối hình", "Tranh SVG rỗng ruột cho bé 5–6 tuổi"],
        math_review: ["📝", "Đề Ôn Tập Toán 1 Trang A4", "Tranh nét đen trắng, sơ đồ mũi tên & ô ly"],
        math_vertical: ["🧮", "Phiếu Đặt Tính Rồi Tính", "Cộng, trừ, nhân, chia khung chữ T (Lớp 1–5)"],
        math_clock: ["🕒", "Phiếu Xem Đồng Hồ Kim SVG", "Đọc giờ & vẽ kim đồng hồ chuẩn GDPT 2018"],
        exam_15m: ["⏱️", "Đề kiểm tra 15 phút", "Gọn đúng 01 trang A4 · thang 10"],
        exam_term: ["📋", "Đề kiểm tra định kỳ", "Chuẩn Bộ GD&ĐT (thang 10 điểm)"],
        exam_lop10: ["🎯", "Đề tuyển sinh Lớp 10", "Chuẩn Sở GD&ĐT · 40 câu · 60'"],
        vocab_games: ["🧩", "Trò chơi chữ", "Vừa chơi vừa học từ mới"],
        visual: ["🖼️", "Học bằng hình", "Hợp với bé lớp 1–2"],
        exam_ioe: ["🏆", "Luyện thi IOE", "Chuẩn 40 câu · 30 phút · 400đ"],
        exam_cambridge: ["🎓", "Luyện Cambridge YLE", "Starters / Movers / Flyers (5 Khiên)"],
        exam_thpt: ["🏫", "Đề thi TN THPT", "40 câu trắc nghiệm A–D · 50' · thang 10"],
        exam_toefl: ["🦅", "Đề thi TOEFL ETS", "Primary (36 câu) / Junior (42 câu)"],
        exam_toeic: ["💼", "Đề thi TOEIC L&R", "Chuẩn ETS 50 câu · Đủ Part 1, 2, 5, 6, 7"],
        exam_hsk12: ["🏮", "Đề thi HSK 1–2", "20 câu trắc nghiệm có Pinyin · 100đ"],
        exam_hsk34: ["🐉", "Mở rộng HSK 3–4", "40 câu Đọc & Viết chữ Hán · 60'"],
        zh_tianzi: ["✍️", "Tập viết chữ Hán", "Viết vào ô chữ điền (田)"],
        exam_jlpt: ["🌸", "Đề thi JLPT N5–N4", "35 câu trắc nghiệm 1–4 & câu ★ · 50'"],
        exam_jft: ["🗾", "Đề thi JFT-Basic", "Chuẩn Tokutei A2 · 36 câu · 45'"],
        exam_topik: ["🌺", "Đề thi TOPIK I", "40 câu trắc nghiệm ①–④ · 60' · 100đ"],
        exam_epstopik: ["👷", "Đề thi EPS-TOPIK", "40 câu trắc nghiệm ①–④ · 50' · 200đ"],
        exam_trangnguyen: ["📜", "Trạng Nguyên Tiếng Việt", "Chuẩn 30 câu · 30 phút · 300đ"],
    };
    const state = { lang: "", book: "", grade: "", unit: "", style: "" };
    let stepIdx = 0, root = null, lastFocus = null;

    const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
    const books = () => sortBooksForLanguage(state.lang, Object.keys(LANG_TREE[state.lang] || {}));
    const grades = () => Object.keys((LANG_TREE[state.lang] || {})[state.book] || {}).sort((a, b) => parseInt(a) - parseInt(b));
    const units = () => (typeof sortUnitsNaturally === "function"
        ? sortUnitsNaturally((((LANG_TREE[state.lang] || {})[state.book] || {})[state.grade]) || [])
        : [...((((LANG_TREE[state.lang] || {})[state.book] || {})[state.grade]) || [])]);
    const styles = () => filterStylesFor(state.lang, state.book, state.grade);
    const isCert = () => isCertificationBook(state.book);

    // ---------- Định nghĩa các bước (câu chữ ngắn, thân quen) ----------
    const STEPS = [
        {
            key: "lang", ask: "Bạn muốn học môn / ngôn ngữ gì?", hint: "Chào bạn! 👋 Bấm vào một ô nhé.",
            options: () => Object.keys(LANG_TREE).map(l => {
                const name = langName(l);
                return { value: l, greet: LANG_GREETING[name] || "🌏", title: name };
            }),
        },
        {
            key: "book", ask: "Bạn chọn bộ sách hay chương trình nào?", hint: "Sách giáo khoa trên lớp hoặc chứng chỉ quốc tế.",
            options: () => books().map(b => {
                const gs = Object.keys(LANG_TREE[state.lang][b] || {}).map(Number).sort((x, y) => x - y);
                let range = gs.length > 1 ? `Lớp ${gs[0]}–${gs[gs.length - 1]}` : `Lớp ${gs[0]}`;
                if (b.includes("TOEIC")) range = "Mục tiêu 450+ → 800+";
                else if (b.includes("TOEFL")) range = "Tiểu học & THCS";
                else if (isCertificationBook(b)) range = "Luyện thi chứng chỉ";
                return { value: b, icon: isCertificationBook(b) ? "🎓" : "📘", title: b, desc: range };
            }),
        },
        {
            key: "grade", ask: () => isCert() ? "Bạn chọn mục tiêu / cấp độ nào?" : "Bạn học lớp mấy?",
            hint: () => isCert() ? "Chọn cấp độ phù hợp với mục tiêu của bạn." : "Bấm vào khối lớp tương ứng.",
            options: () => grades().map(g => isCert()
                ? { value: g, icon: "🎯", title: formatGradeLabel(state.book, g) }
                : { value: g, big: g, title: formatGradeLabel(state.book, g) }),
        },
        {
            key: "unit", ask: () => isCert() ? "Chọn chuyên đề / bài học:" : "Hôm nay ôn bài nào?",
            hint: "Các bài được sắp xếp đúng thứ tự từ Bài 1 trở đi.", list: true,
            options: () => units().map(u => ({
                value: u,
                title: typeof formatUnitDisplayLabel === "function" ? formatUnitDisplayLabel(state.book, u) : u,
                star: false,
            })),
        },
        {
            key: "style", ask: "Chọn mẫu phiếu hoặc cấu trúc đề:", hint: "Ô đầu tiên là mẫu đề khuyên dùng cho cấp độ này.",
            options: () => styles().map(st => {
                const f = STYLE_FRIENDLY[st.value];
                if (f) return { value: st.value, icon: f[0], title: f[1], desc: f[2] };
                const m = st.label.match(/^(\S+)\s+(.*)$/) || [null, "📄", st.label];
                return { value: st.value, icon: m[1], title: m[2] };
            }),
        },
        { key: "done", ask: "Sẵn sàng rồi! 🎉", hint: "Kiểm tra nhanh lựa chọn rồi bấm nút xanh bên dưới." },
    ];

    const textOf = v => (typeof v === "function" ? v() : v);
    /** Bước có đúng 1 lựa chọn -> tự chọn & bỏ qua để luồng ngắn nhất. */
    function autoPick(step) {
        if (!step.options) return false;
        const opts = step.options();
        if (opts.length === 1) { state[step.key] = opts[0].value; return true; }
        return false;
    }
    function resetAfter(key) {
        const order = ["lang", "book", "grade", "unit", "style"];
        order.slice(order.indexOf(key) + 1).forEach(k => { state[k] = ""; });
    }

    // ---------- Vẽ giao diện ----------
    function build() {
        root = document.createElement("div");
        root.className = "pw-backdrop no-print";
        root.setAttribute("role", "dialog");
        root.setAttribute("aria-modal", "true");
        root.setAttribute("aria-labelledby", "pw-ask");
        root.innerHTML = `
            <div class="pw-card">
                <div class="pw-top">
                    <button type="button" class="pw-back" aria-label="Quay lại">← Quay lại</button>
                    <div class="pw-dots" aria-hidden="true"></div>
                    <button type="button" class="pw-close" aria-label="Đóng">✕</button>
                </div>
                <div class="pw-head">
                    <div class="pw-mascot" aria-hidden="true">🦉</div>
                    <div>
                        <h2 id="pw-ask" class="pw-ask"></h2>
                        <p class="pw-hint"></p>
                    </div>
                    <button type="button" class="pw-speak" aria-label="Đọc to câu hỏi" title="Đọc to">🔊</button>
                </div>
                <div class="pw-body"></div>
            </div>`;
        root.querySelector(".pw-back").addEventListener("click", back);
        root.querySelector(".pw-close").addEventListener("click", close);
        root.querySelector(".pw-speak").addEventListener("click", speak);
        root.addEventListener("keydown", onKey);
        document.body.appendChild(root);
    }

    function render() {
        const step = STEPS[stepIdx];
        const realSteps = STEPS.length - 1;
        root.querySelector(".pw-ask").textContent = textOf(step.ask);
        root.querySelector(".pw-hint").textContent = textOf(step.hint);
        root.querySelector(".pw-back").style.visibility = stepIdx === 0 ? "hidden" : "visible";
        root.querySelector(".pw-dots").innerHTML = Array.from({ length: realSteps }, (_, i) =>
            `<span class="${i < stepIdx ? "is-done" : i === stepIdx ? "is-now" : ""}"></span>`).join("");
        const body = root.querySelector(".pw-body");

        if (step.key === "done") {
            const isEx = String(state.style || "").startsWith("exam_");
            const uDisp = typeof formatUnitDisplayLabel === "function" ? formatUnitDisplayLabel(state.book, state.unit) : state.unit;
            const chips = [["lang", "🗣️", langName(state.lang)], ["book", "📘", state.book],
                ["grade", "🏷️", formatGradeLabel(state.book, state.grade)], ["unit", "📖", uDisp],
                ["style", "📄", (STYLE_FRIENDLY[state.style] || [])[1] || state.style]];
            body.innerHTML = `
                <div class="pw-summary">${chips.map(([k, ic, v]) =>
                    `<button type="button" class="pw-chip" data-goto="${k}" title="Bấm để đổi">${ic} ${esc(v)} <span>✎</span></button>`).join("")}</div>
                <button type="button" class="pw-go">✨ ${isEx ? "Tạo đề thi ngay" : "Tạo phiếu bài tập ngay"}</button>
                <p class="pw-note">Đầy đủ câu hỏi chuẩn A4 kèm tờ đáp án riêng ở cuối. Xuất PDF hoặc in giấy dùng ngay!</p>`;
            body.querySelectorAll(".pw-chip").forEach(c => c.addEventListener("click", () => {
                stepIdx = STEPS.findIndex(s => s.key === c.dataset.goto); render();
            }));
            body.querySelector(".pw-go").addEventListener("click", submit);
            body.querySelector(".pw-go").focus();
            return;
        }

        const opts = step.options();
        const search = step.list && opts.length > 8
            ? `<input type="search" class="pw-search" placeholder="🔎 Gõ vài chữ để tìm bài..." aria-label="Tìm bài">` : "";
        body.innerHTML = `${search}<div class="${step.list ? "pw-list" : "pw-grid"}">${opts.map((o, i) => `
            <button type="button" class="pw-opt${state[step.key] === o.value ? " is-picked" : ""}" data-i="${i}">
                ${o.big ? `<span class="pw-big">${esc(o.big)}</span>` : o.greet ? `<span class="pw-greet">${esc(o.greet)}</span>`
                    : o.icon ? `<span class="pw-icon">${esc(o.icon)}</span>` : ""}
                <span class="pw-title">${o.star ? "⭐ " : ""}${esc(o.title)}</span>
                ${o.desc ? `<span class="pw-desc">${esc(o.desc)}</span>` : ""}
            </button>`).join("")}</div>`;
        body.querySelectorAll(".pw-opt").forEach(btn => btn.addEventListener("click", () => pick(step, opts[+btn.dataset.i].value)));
        const box = body.querySelector(".pw-search");
        if (box) box.addEventListener("input", () => {
            const q = box.value.trim().toLowerCase();
            body.querySelectorAll(".pw-opt").forEach(b => { b.hidden = q && !b.textContent.toLowerCase().includes(q); });
        });
        (body.querySelector(".pw-opt.is-picked") || body.querySelector(".pw-opt"))?.focus();
    }

    // ---------- Điều hướng ----------
    function pick(step, value) {
        if (state[step.key] !== value) resetAfter(step.key);
        state[step.key] = value;
        stepIdx++;
        while (stepIdx < STEPS.length - 1 && autoPick(STEPS[stepIdx])) stepIdx++;
        render();
    }
    function back() {
        stepIdx = Math.max(0, stepIdx - 1);
        // Lùi qua các bước tự chọn (chỉ có 1 lựa chọn) để không bị "kẹt"
        while (stepIdx > 0 && STEPS[stepIdx].options && STEPS[stepIdx].options().length === 1) stepIdx--;
        render();
    }
    function speak() {
        const text = `${root.querySelector(".pw-ask").textContent}. ${root.querySelector(".pw-hint").textContent}`;
        if (window.PBTVoice) { PBTVoice.init("vi-VN"); PBTVoice.speak(text); return; }   // chọn giọng Việt tốt nhất
        if (!("speechSynthesis" in window)) return;
        window.speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance(text);
        u.lang = "vi-VN";
        u.rate = 0.95;
        window.speechSynthesis.speak(u);
    }
    function onKey(e) {
        if (e.key === "Escape") { e.preventDefault(); close(); return; }
        if (e.key !== "Tab") return;                       // giữ focus trong bảng (focus trap)
        const f = [...root.querySelectorAll("button, input")].filter(el => !el.hidden && el.offsetParent !== null);
        if (!f.length) return;
        if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
        else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
    function submit() {
        const go = root.querySelector(".pw-go");
        go.disabled = true;
        go.textContent = "Chờ một chút nhé... ⏳";
        const form = document.createElement("form");
        form.method = "post";
        form.action = "/generate";
        form.hidden = true;
        Object.entries({ book: state.book, grade: state.grade, unit_name: state.unit, style: state.style, mode: "library" })
            .forEach(([k, v]) => { const i = document.createElement("input"); i.name = k; i.value = v; form.appendChild(i); });
        document.body.appendChild(form);
        try { localStorage.setItem(SEEN_KEY, "1"); } catch (e) { }
        form.submit();
    }

    // ---------- Mở / đóng ----------
    function open() {
        if (!Object.keys(LANG_TREE).length) return;
        if (!root) build();
        // Mở lại từ một phiếu đang xem -> chọn sẵn đúng bài hiện tại cho nhanh
        Object.assign(state, { lang: CURRENT_LANG, book: CURRENT_BOOK, grade: CURRENT_GRADE, unit: CURRENT_UNIT, style: CURRENT_STYLE });
        if (!LANG_TREE[state.lang]) Object.keys(state).forEach(k => { state[k] = ""; });
        stepIdx = 0;
        lastFocus = document.activeElement;
        root.hidden = false;
        document.documentElement.classList.add("pw-open");
        render();
    }
    function close() {
        if (!root) return;
        root.hidden = true;
        document.documentElement.classList.remove("pw-open");
        if ("speechSynthesis" in window) window.speechSynthesis.cancel();
        try { localStorage.setItem(SEEN_KEY, "1"); } catch (e) { }
        if (lastFocus && lastFocus.focus) lastFocus.focus();
    }

    window.openPickWizard = open;
    window.addEventListener("DOMContentLoaded", () => {
        document.getElementById("btn-open-wizard")?.addEventListener("click", open);
        const fresh = !new URLSearchParams(location.search).has("wid");
        let seen = false;
        try { seen = !!localStorage.getItem(SEEN_KEY); } catch (e) { }
        if (fresh && !seen) setTimeout(open, 250);          // chờ thanh công cụ dựng xong
    });
})();

