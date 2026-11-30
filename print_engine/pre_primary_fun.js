/* =============================================================================
   PRE-PRIMARY FUN WORKSHEET ENGINE (5–6 Tuổi: Tô màu SVG + Kéo bút chì nối hình)
   ============================================================================= */
(function (root) {
    const COLORS = [
        { id: "#ef4444", name: "ĐỎ" },
        { id: "#3b82f6", name: "XANH DƯƠNG" },
        { id: "#facc15", name: "VÀNG" },
        { id: "#22c55e", name: "XANH LÁ" },
        { id: "#f97316", name: "CAM" },
        { id: "#ec4899", name: "HỒNG" },
        { id: "#a855f7", name: "TÍM" }
    ];
    let activeColor = COLORS[0].id;

    function _svgShape(kind, size = 34) {
        const st = 'fill="#ffffff" stroke="#0f172a" stroke-width="2.3" stroke-linejoin="round"';
        if (kind === "circle") return `<svg width="${size}" height="${size}" viewBox="0 0 40 40"><circle cx="20" cy="20" r="15" ${st}/></svg>`;
        if (kind === "square") return `<svg width="${size}" height="${size}" viewBox="0 0 40 40"><rect x="6" y="6" width="28" height="28" rx="3" ${st}/></svg>`;
        if (kind === "triangle") return `<svg width="${size}" height="${size}" viewBox="0 0 40 40"><polygon points="20,5 36,34 4,34" ${st}/></svg>`;
        if (kind === "diamond") return `<svg width="${size}" height="${size}" viewBox="0 0 40 40"><polygon points="20,4 35,20 20,36 5,20" ${st}/></svg>`;
        if (kind === "hex") return `<svg width="${size}" height="${size}" viewBox="0 0 40 40"><polygon points="11,6 29,6 37,20 29,34 11,34 3,20" ${st}/></svg>`;
        if (kind === "star") return `<svg width="${size}" height="${size}" viewBox="0 0 40 40"><polygon points="20,4 25,15 37,16 28,24 30,36 20,30 10,36 12,24 3,16 15,15" ${st}/></svg>`;
        if (kind === "cloud") return `<svg width="${size}" height="${size}" viewBox="0 0 40 40"><path d="M11 31 H30 A7 7 0 0 0 30 17 A9 9 0 0 0 13 14 A7 7 0 0 0 11 31 Z" ${st}/></svg>`;
        return `<svg width="${size}" height="${size}" viewBox="0 0 40 40"><path d="M20 35 C8 25 4 18 4 12 C4 7 8 4 12 4 C16 4 18 7 20 10 C22 7 24 4 28 4 C32 4 36 7 36 12 C36 18 32 25 20 35 Z" ${st}/></svg>`;
    }

    function _seeded(seedStr) {
        let h = 2166136261;
        for (let i = 0; i < seedStr.length; i++) { h ^= seedStr.charCodeAt(i); h = Math.imul(h, 16777619); }
        return () => { h += 0x6D2B79F5; let t = Math.imul(h ^ (h >>> 15), 1 | h); t ^= t + Math.imul(t ^ (t >>> 7), 61 | t); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    }

    function _shuf(arr, rng) {
        const a = [...arr];
        for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
        return a;
    }

    function _wireColoring(rootEl) {
        rootEl.querySelectorAll(".ex-pp-swatch").forEach(btn => {
            btn.addEventListener("click", () => {
                activeColor = btn.dataset.color;
                rootEl.querySelectorAll(".ex-pp-swatch, .ex-pp-eraser").forEach(b => b.classList.remove("is-active"));
                btn.classList.add("is-active");
            });
        });
        rootEl.querySelector(".ex-pp-eraser")?.addEventListener("click", e => {
            activeColor = "#ffffff";
            rootEl.querySelectorAll(".ex-pp-swatch, .ex-pp-eraser").forEach(b => b.classList.remove("is-active"));
            e.currentTarget.classList.add("is-active");
        });
        rootEl.querySelectorAll(".ex-pp-shape-btn").forEach(btn => {
            btn.addEventListener("click", () => {
                btn.querySelectorAll("path, circle, rect, polygon").forEach(el => { el.style.fill = activeColor; });
            });
        });
    }

    function _wireLineMatching(wrap) {
        if (!wrap) return;
        const svg = wrap.querySelector(".ex-pp-match-svg");
        const pairs = new Map();
        const lineColors = ["#ef4444", "#2563eb", "#16a34a", "#d97706", "#ec4899"];
        let pickedLeft = null;

        function redraw() {
            if (!svg) return;
            const w = wrap.offsetWidth || 1, h = wrap.offsetHeight || 1;
            const wr = wrap.getBoundingClientRect();
            const sx = wr.width ? wr.width / w : 1, sy = wr.height ? wr.height / h : 1;
            svg.setAttribute("viewBox", `0 0 ${w} ${h}`);
            svg.innerHTML = "";
            let idx = 0;
            pairs.forEach((rightVal, leftId) => {
                const lDot = wrap.querySelector(`.ex-pp-match-card[data-left="${leftId}"] .ex-pp-dot`);
                const rDot = wrap.querySelector(`.ex-pp-match-card[data-right="${rightVal}"] .ex-pp-dot`);
                if (!lDot || !rDot) return;
                const lr = lDot.getBoundingClientRect(), rr = rDot.getBoundingClientRect();
                const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
                line.setAttribute("x1", ((lr.left + lr.width / 2 - wr.left) / sx).toFixed(1));
                line.setAttribute("y1", ((lr.top + lr.height / 2 - wr.top) / sy).toFixed(1));
                line.setAttribute("x2", ((rr.left + rr.width / 2 - wr.left) / sx).toFixed(1));
                line.setAttribute("y2", ((rr.top + rr.height / 2 - wr.top) / sy).toFixed(1));
                line.setAttribute("stroke", lineColors[idx % lineColors.length]);
                line.setAttribute("stroke-width", "3.2");
                line.setAttribute("stroke-linecap", "round");
                svg.appendChild(line);
                idx++;
            });
        }

        wrap.querySelectorAll(".ex-pp-match-card[data-left]").forEach(card => {
            card.addEventListener("click", () => {
                wrap.querySelectorAll(".ex-pp-match-card[data-left]").forEach(c => c.classList.remove("is-selected"));
                pickedLeft = card.dataset.left;
                card.classList.add("is-selected");
            });
        });
        wrap.querySelectorAll(".ex-pp-match-card[data-right]").forEach(card => {
            card.addEventListener("click", () => {
                if (!pickedLeft) return;
                pairs.set(pickedLeft, card.dataset.right);
                wrap.querySelectorAll(".ex-pp-match-card[data-left]").forEach(c => c.classList.remove("is-selected"));
                pickedLeft = null;
                redraw();
            });
        });
        window.addEventListener("resize", redraw);
    }

    function renderPrePrimaryFunSheet(sheet) {
        if (!sheet) return;
        const body = sheet.querySelector(":scope > .a4-body");
        if (!body) return;
        const wid = new URLSearchParams(window.location.search).get("wid") || (typeof SHORT_ID !== "undefined" ? SHORT_ID : "") || String(Date.now());
        const seed = `${wid}|${window.__activeExamCode || "101"}`;
        const rng = _seeded(seed);

        const brand = document.getElementById("ws-brand-line");
        if (brand) brand.innerText = "TRƯỜNG MẦM NON / LỚP HÀNH TRANG VÀO LỚP 1 — BÉ 5–6 TUỔI";
        const student = document.getElementById("ws-student-line");
        if (student) student.innerText = "Họ và tên bé: ........................................................... Lớp: ............. Ngày làm bài: ....../....../......";

        body.querySelectorAll(":scope > .ws-section").forEach(s => s.remove());

        // Bài 1: Luyện nét cơ bản SVG (trộn ngẫu nhiên 4/8 cặp nhân vật + 4/6 kiểu nét)
        const tracePairs = _shuf([
            ["🐝", "🌸"], ["🐟", "🌊"], ["🚗", "🏠"], ["🐰", "🥕"],
            ["🦋", "🌻"], ["🚀", "🌙"], ["🐶", "🦴"], ["🐼", "🎋"]
        ], rng).slice(0, 4);
        const tracePaths = _shuf([
            `<path d="M8,17 L492,17" fill="none" stroke="#475569" stroke-width="2.6" stroke-dasharray="8 7" stroke-linecap="round"/>`,
            `<path d="M8,17 Q48,2 88,17 T168,17 T248,17 T328,17 T408,17 T492,17" fill="none" stroke="#475569" stroke-width="2.6" stroke-dasharray="8 6" stroke-linecap="round"/>`,
            `<polyline points="8,28 56,6 104,28 152,6 200,28 248,6 296,28 344,6 392,28 440,6 492,28" fill="none" stroke="#475569" stroke-width="2.6" stroke-dasharray="7 6" stroke-linecap="round" stroke-linejoin="round"/>`,
            `<path d="M8,28 Q38,2 68,28 Q98,2 128,28 Q158,2 188,28 Q218,2 248,28 Q278,2 308,28 Q338,2 368,28 Q398,2 428,28 Q460,2 492,28" fill="none" stroke="#475569" stroke-width="2.6" stroke-dasharray="7 6" stroke-linecap="round"/>`,
            `<polyline points="8,28 68,28 68,8 128,8 128,28 188,28 188,8 248,8 248,28 308,28 308,8 368,8 368,28 428,28 428,8 492,8" fill="none" stroke="#475569" stroke-width="2.5" stroke-dasharray="7 5" stroke-linecap="round" stroke-linejoin="round"/>`,
            `<path d="M8,6 Q48,32 88,6 Q128,32 168,6 Q208,32 248,6 Q288,32 328,6 Q368,32 408,6 Q450,32 492,6" fill="none" stroke="#475569" stroke-width="2.6" stroke-dasharray="7 6" stroke-linecap="round"/>`
        ], rng).slice(0, 4);
        const sec1 = document.createElement("div");
        sec1.className = "ws-section";
        sec1.dataset.sec = "tracing";
        sec1.innerHTML = `
            <div class="ws-section-title section-title">Bài 1. Luyện nét cơ bản — Bé cầm bút chì tô theo đường nét đứt giúp bạn nhỏ về đích</div>
            <div class="ex-pp-trace-list">
                ${tracePairs.map((pair, i) => `<div class="ex-pp-trace-row"><span class="ex-pp-trace-icon">${pair[0]}</span>
                    <svg class="ex-pp-trace-svg" viewBox="0 0 500 34" preserveAspectRatio="none">${tracePaths[i]}</svg>
                    <span class="ex-pp-trace-icon">${pair[1]}</span></div>`).join("")}
            </div>`;

        // Bài 2: 6 khung Tô màu ngẫu nhiên hoàn toàn (hình + màu + số lượng) + 2 dãy quy luật
        const shapeCatalog = [
            { kind: "circle", label: "hình tròn" }, { kind: "star", label: "ngôi sao" },
            { kind: "triangle", label: "hình tam giác" }, { kind: "heart", label: "trái tim" },
            { kind: "square", label: "hình vuông" }, { kind: "diamond", label: "hình thoi" },
            { kind: "cloud", label: "đám mây" }, { kind: "hex", label: "lục giác" }
        ];
        const colorNames = _shuf(COLORS.map(c => c.name), rng);
        const pickedColorTasks = _shuf(shapeCatalog, rng).slice(0, 6).map((sh, i) => {
            const total = 5 + Math.floor(rng() * 2);
            const target = 2 + Math.floor(rng() * (total - 2));
            return { kind: sh.kind, label: sh.label, color: colorNames[i % colorNames.length], target, total };
        });
        const patShapes = _shuf(shapeCatalog, rng);
        const patColors = _shuf(COLORS.map(c => c.name), rng);
        const patternTasks = [
            { a: patShapes[0].kind, b: patShapes[1].kind, c1: patColors[0], c2: patColors[1] },
            { a: patShapes[2].kind, b: patShapes[3].kind, c1: patColors[2], c2: patColors[3] }
        ];
        const sec2 = document.createElement("div");
        sec2.className = "ws-section";
        sec2.dataset.sec = "coloring";
        sec2.innerHTML = `
            <div class="ws-section-title section-title">Bài 2. Bé tô màu theo số lượng &amp; quy luật (In A4 nét rỗng để tô bút sáp — hoặc bấm màu tô trực tiếp)</div>
            <div class="ex-pp-palette no-print d-print-none">
                <span>🎨 Bút màu thử trên màn hình:</span>
                ${COLORS.map((c, i) => `<button type="button" class="ex-pp-swatch${i === 0 ? " is-active" : ""}" data-color="${c.id}" style="background:${c.id};" title="${c.name}"></button>`).join("")}
                <button type="button" class="ex-pp-eraser">Tẩy trắng</button>
            </div>
            <div class="ex-pp-color-grid">
                ${pickedColorTasks.map((t, idx) => `
                <div class="ex-pp-color-card" data-ans="Tô ${t.target} ${t.label} màu ${t.color}">
                    <div class="ex-pp-color-prompt">${idx + 1}. Tô màu <u>${t.color}</u> vào đúng <b>${t.target} ${t.label}</b>:</div>
                    <div class="ex-pp-shapes-row">${Array.from({ length: t.total }, () => `<button type="button" class="ex-pp-shape-btn" title="Bấm để tô màu">${_svgShape(t.kind, 34)}</button>`).join("")}</div>
                </div>`).join("")}
                ${patternTasks.map((p, idx) => `
                <div class="ex-pp-color-card" data-ans="Tô xen kẽ ${p.c1} – ${p.c2}">
                    <div class="ex-pp-color-prompt">${idx + 7}. Tô màu xen kẽ <u>${p.c1}</u> – <u>${p.c2}</u> theo quy luật:</div>
                    <div class="ex-pp-shapes-row">${[p.a, p.b, p.a, p.b, p.a, p.b].map(k => `<button type="button" class="ex-pp-shape-btn" title="Bấm để tô màu">${_svgShape(k, 32)}</button>`).join("")}</div>
                </div>`).join("")}
            </div>`;

        // Bài 3: 5 cặp Kéo bút chì nối hình với số đúng
        const matchShapes = _shuf(["circle", "square", "triangle", "star", "heart", "diamond"], rng).slice(0, 5);
        const counts = _shuf([2, 3, 4, 5, 6, 7], rng).slice(0, 5);
        const rightNums = _shuf(counts, rng);
        const sec3 = document.createElement("div");
        sec3.className = "ws-section";
        sec3.dataset.sec = "matching";
        sec3.innerHTML = `
            <div class="ws-section-title section-title">Bài 3. Bé đếm số hình bên trái rồi dùng bút chì kéo đường nối chấm tròn (●) với số đúng bên phải</div>
            <div class="ex-pp-match-wrap">
                <svg class="ex-pp-match-svg" aria-hidden="true"></svg>
                <div class="ex-pp-match-col">
                    ${counts.map((cnt, i) => `
                    <div class="ex-pp-match-card" data-left="${i + 1}" data-ans="Số ${cnt}">
                        <div class="d-flex flex-wrap gap-1 align-items-center">${Array.from({ length: cnt }, () => _svgShape(matchShapes[i], 23)).join("")}</div>
                        <span class="ex-pp-dot" title="Bấm chấm này rồi bấm số bên phải"></span>
                    </div>`).join("")}
                </div>
                <div></div>
                <div class="ex-pp-match-col">
                    ${rightNums.map(num => `
                    <div class="ex-pp-match-card" data-right="${num}">
                        <span class="ex-pp-dot"></span>
                        <span class="ex-pp-match-num">${num}</span>
                    </div>`).join("")}
                </div>
            </div>`;

        // Bài 4: 6 khung Đếm hình & khoanh tròn số đúng (2–9)
        const countNums = _shuf([2, 3, 4, 5, 6, 7, 8, 9], rng).slice(0, 6);
        const countIcons = ["circle", "triangle", "star", "heart", "square", "diamond"];
        const sec4 = document.createElement("div");
        sec4.className = "ws-section";
        sec4.dataset.sec = "mcq";
        sec4.innerHTML = `
            <div class="ws-section-title section-title">Bài 4. Bé đếm số hình trong mỗi khung rồi khoanh tròn vào chữ số đúng</div>
            <div class="ex-pp-count-grid">
                ${countNums.map((n, i) => {
                    const opts = _shuf([n, Math.max(1, n - 1), Math.min(10, n + 1)], rng);
                    return `<div class="ex-pp-count-card" data-ans="Số ${n}">
                        <div class="d-flex flex-wrap gap-1 align-items-center">${Array.from({ length: n }, () => _svgShape(countIcons[i % 6], 21)).join("")}</div>
                        <div class="ex-pp-count-choices">${opts.map(o => `<button type="button" class="ex-pp-num-circle" onclick="this.parentElement.querySelectorAll('.ex-pp-num-circle').forEach(b=>b.classList.remove('is-picked')); this.classList.add('is-picked');">${o}</button>`).join("")}</div>
                    </div>`;
                }).join("")}
            </div>`;

        [sec1, sec2, sec3, sec4].forEach(s => body.appendChild(s));
        _wireColoring(sec2);
        _wireLineMatching(sec3.querySelector(".ex-pp-match-wrap"));

        const akTitle = document.getElementById("ak-main-title");
        if (akTitle) akTitle.innerText = "ĐÁP ÁN HƯỚNG DẪN PHỤ HUYNH — PHIẾU TÔ MÀU & NỐI HÌNH (5–6 TUỔI)";
    }

    root.renderPrePrimaryFunSheet = renderPrePrimaryFunSheet;
})(window);
