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
    const LANG_GREETING = { "Tiếng Anh": "Hello", "Tiếng Trung": "你好", "Tiếng Nhật": "こんにちは", "Tiếng Hàn": "안녕", "Tiếng Việt": "Xin chào" };
    const langName = l => l.replace(/^[^\p{L}]+/u, "").trim();      // "🇬🇧 Tiếng Anh" -> "Tiếng Anh"
    const STYLE_FRIENDLY = {
        standard: ["📄", "Phiếu bài tập", "Đủ các dạng bài, có đáp án"],
        exam_term: ["📋", "Đề kiểm tra định kỳ", "Chuẩn Bộ GD&ĐT (thang 10 điểm)"],
        vocab_games: ["🧩", "Trò chơi chữ", "Vừa chơi vừa học từ mới"],
        visual: ["🖼️", "Học bằng hình", "Hợp với bé lớp 1–2"],
        exam_ioe: ["🏆", "Luyện thi IOE", "Chuẩn 200 câu · 30 phút · 2.000đ"],
        exam_cambridge: ["🎓", "Luyện Cambridge YLE", "Starters / Movers / Flyers (5 Khiên)"],
        exam_thpt: ["🏫", "Đề thi THPT", "Trắc nghiệm A–D · 50 phút · thang 10"],
        exam_toefl: ["🦅", "Luyện TOEFL", "Primary (A–C) / Junior (A–D)"],
        exam_toeic: ["💼", "Luyện TOEIC L&R", "Chuẩn ETS 200 câu · 120' · 990đ"],
        exam_hsk12: ["🏮", "Luyện HSK 1–2", "Trắc nghiệm có Pinyin · 200đ"],
        exam_hsk34: ["🐉", "Luyện HSK 3–4", "Đọc & Viết chữ Hán · 300đ"],
        zh_tianzi: ["✍️", "Tập viết chữ Hán", "Viết vào ô chữ điền (田)"],
        exam_jlpt: ["🌸", "Luyện JLPT N5–N4", "Trắc nghiệm 1–4 & câu ★ · 180đ"],
        exam_jft: ["🗾", "Luyện JFT-Basic", "Chuẩn Tokutei A2 · 60' · 250đ"],
        exam_topik: ["🌺", "Luyện TOPIK I", "Trắc nghiệm ①–④ · 100' · 200đ"],
        exam_epstopik: ["👷", "Luyện EPS-TOPIK", "Trắc nghiệm ①–④ · 50' · 200đ"],
        exam_trangnguyen: ["📜", "Trạng Nguyên Tiếng Việt", "Chuẩn 30 câu · 30 phút · 300đ"],
    };
    // Sắp xếp tự nhiên theo số bài: "Unit 2" trước "Unit 10", Bài 1 lên đầu
    const unitNum = u => { const m = String(u).match(/(\d+)/); return m ? parseInt(m[1], 10) : 9999; };
    const state = { lang: "", book: "", grade: "", unit: "", style: "" };
    let stepIdx = 0, root = null, lastFocus = null;

    const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
    const books = () => sortBooksForLanguage(state.lang, Object.keys(LANG_TREE[state.lang] || {}));
    const grades = () => Object.keys((LANG_TREE[state.lang] || {})[state.book] || {}).sort((a, b) => parseInt(a) - parseInt(b));
    const units = () => [...((((LANG_TREE[state.lang] || {})[state.book] || {})[state.grade]) || [])]
        .sort((a, b) => unitNum(a) - unitNum(b));
    const styles = () => filterStylesFor(state.lang, state.book, state.grade);
    const isCert = () => isCertificationBook(state.book);

    // ---------- Định nghĩa các bước (câu chữ ngắn, thân quen) ----------
    const STEPS = [
        {
            key: "lang", ask: "Bạn muốn học tiếng gì?", hint: "Chào bạn! 👋 Bấm vào một ô nhé.",
            options: () => Object.keys(LANG_TREE).map(l => {
                const name = langName(l);
                return { value: l, greet: LANG_GREETING[name] || "🌏", title: name };
            }),
        },
        {
            key: "book", ask: "Bạn học sách nào?", hint: "Là sách đang học ở lớp. Chưa biết thì hỏi bố mẹ hoặc thầy cô nhé!",
            options: () => books().map(b => {
                const gs = Object.keys(LANG_TREE[state.lang][b] || {}).map(Number).sort((x, y) => x - y);
                const range = isCertificationBook(b) ? "Luyện thi" : (gs.length > 1 ? `Lớp ${gs[0]}–${gs[gs.length - 1]}` : `Lớp ${gs[0]}`);
                return { value: b, icon: "📘", title: b, desc: range };
            }),
        },
        {
            key: "grade", ask: () => isCert() ? "Bạn đang ở trình độ nào?" : "Bạn học lớp mấy?",
            hint: () => isCert() ? "Chọn mức gần với bạn nhất nhé." : "Bấm vào số lớp của bạn.",
            options: () => grades().map(g => isCert()
                ? { value: g, icon: "🎯", title: formatGradeLabel(state.book, g) }
                : { value: g, big: g, title: `Lớp ${g}` }),
        },
        {
            key: "unit", ask: "Hôm nay học bài nào?", hint: "⭐ là bài có sẵn nhiều câu hỏi hay.", list: true,
            options: () => units().map(u => ({
                value: u, title: u, star: POOL_KEYS.has(`${state.book}|${state.grade}|${u}`),
            })),
        },
        {
            key: "style", ask: "Bạn thích kiểu phiếu nào?", hint: "Chưa chắc thì chọn ô đầu tiên nhé.",
            options: () => styles().map(st => {
                const f = STYLE_FRIENDLY[st.value];
                if (f) return { value: st.value, icon: f[0], title: f[1], desc: f[2] };
                const m = st.label.match(/^(\S+)\s+(.*)$/) || [null, "📄", st.label];
                return { value: st.value, icon: m[1], title: m[2] };
            }),
        },
        { key: "done", ask: "Xong rồi! 🎉", hint: "Bấm nút xanh để tạo phiếu nha." },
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
            const chips = [["lang", "🗣️", langName(state.lang)], ["book", "📘", state.book],
                ["grade", "🏷️", formatGradeLabel(state.book, state.grade)], ["unit", "📖", state.unit],
                ["style", "📄", (STYLE_FRIENDLY[state.style] || [])[1] || state.style]];
            body.innerHTML = `
                <div class="pw-summary">${chips.map(([k, ic, v]) =>
                    `<button type="button" class="pw-chip" data-goto="${k}" title="Bấm để đổi">${ic} ${esc(v)} <span>✎</span></button>`).join("")}</div>
                <button type="button" class="pw-go">✨ Tạo phiếu ngay</button>
                <p class="pw-note">Phiếu có sẵn đáp án ở trang sau. In ra giấy là dùng được!</p>`;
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

