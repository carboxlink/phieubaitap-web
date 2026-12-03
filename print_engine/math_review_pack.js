/* =============================================================================
   PRIMARY MATH REVIEW PACK (1-Page A4 Illustrated Worksheet — Grades 1–5)
   Exports window.renderMathReviewSheet(sheet). Zero AI APIs, 100% client-side.
   ============================================================================= */
(function (root) {
    function _rng(seedStr) {
        let h = 2166136261 >>> 0;
        for (let i = 0; i < seedStr.length; i++) { h ^= seedStr.charCodeAt(i); h = Math.imul(h, 16777619); }
        return () => {
            h = (h + 0x6D2B79F5) | 0;
            let t = Math.imul(h ^ (h >>> 15), 1 | h);
            t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
            return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
        };
    }
    const _int = (r, lo, hi) => lo + Math.floor(r() * (hi - lo + 1));
    const _pick = (r, arr) => arr[Math.floor(r() * arr.length)];
    function _shuf(r, arr) {
        const a = [...arr];
        for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
        return a;
    }
    function _distinctInts(r, n, lo, hi) {
        const s = new Set(); let g = 0;
        while (s.size < n && g++ < 200) s.add(_int(r, lo, hi));
        return Array.from(s);
    }

    // Crisp B&W line-art SVGs (black strokes, white fill — kids can color after solving!)
    const CORNER_SVGS = [
        `<svg class="ex-mr-art" viewBox="0 0 64 64"><polygon points="32,6 39,23 58,24 43,36 48,54 32,44 16,54 21,36 6,24 25,23" fill="#fff" stroke="#0f172a" stroke-width="2.4" stroke-linejoin="round"/><circle cx="26" cy="30" r="2" fill="#0f172a"/><circle cx="38" cy="30" r="2" fill="#0f172a"/><path d="M26 36 Q32 42 38 36" fill="none" stroke="#0f172a" stroke-width="2" stroke-linecap="round"/></svg>`,
        `<svg class="ex-mr-art" viewBox="0 0 64 64"><ellipse cx="26" cy="20" rx="8" ry="11" fill="#fff" stroke="#0f172a" stroke-width="2"/><ellipse cx="38" cy="20" rx="8" ry="11" fill="#fff" stroke="#0f172a" stroke-width="2"/><ellipse cx="32" cy="38" rx="18" ry="13" fill="#fff" stroke="#0f172a" stroke-width="2.3"/><line x1="25" y1="26" x2="25" y2="50" stroke="#0f172a" stroke-width="2"/><line x1="34" y1="25" x2="34" y2="51" stroke="#0f172a" stroke-width="2"/><circle cx="43" cy="35" r="2" fill="#0f172a"/><path d="M40 41 Q44 44 47 41" fill="none" stroke="#0f172a" stroke-width="1.8" stroke-linecap="round"/></svg>`,
        `<svg class="ex-mr-art" viewBox="0 0 64 64"><circle cx="24" cy="24" r="11" fill="#fff" stroke="#0f172a" stroke-width="2.2"/><path d="M24 6v5M24 37v5M6 24h5M37 24h5M11 11l4 4M33 33l4 4M37 11l-4 4M11 37l4-4" stroke="#0f172a" stroke-width="2" stroke-linecap="round"/><path d="M26 48h24a8 8 0 0 0 0-16 10 10 0 0 0-19-2 7 7 0 0 0-5 18z" fill="#fff" stroke="#0f172a" stroke-width="2.2"/></svg>`,
        `<svg class="ex-mr-art" viewBox="0 0 64 64"><rect x="12" y="24" width="38" height="22" rx="5" fill="#fff" stroke="#0f172a" stroke-width="2.2"/><rect x="34" y="14" width="14" height="10" rx="2" fill="#fff" stroke="#0f172a" stroke-width="2"/><rect x="18" y="16" width="8" height="8" fill="#fff" stroke="#0f172a" stroke-width="2"/><circle cx="22" cy="49" r="6" fill="#fff" stroke="#0f172a" stroke-width="2.2"/><circle cx="42" cy="49" r="6" fill="#fff" stroke="#0f172a" stroke-width="2.2"/></svg>`,
        `<svg class="ex-mr-art" viewBox="0 0 64 64"><ellipse cx="23" cy="17" rx="5" ry="12" fill="#fff" stroke="#0f172a" stroke-width="2.2"/><ellipse cx="41" cy="17" rx="5" ry="12" fill="#fff" stroke="#0f172a" stroke-width="2.2"/><circle cx="32" cy="39" r="16" fill="#fff" stroke="#0f172a" stroke-width="2.3"/><circle cx="26" cy="36" r="2" fill="#0f172a"/><circle cx="38" cy="36" r="2" fill="#0f172a"/><polygon points="32,40 29,43 35,43" fill="#0f172a"/><path d="M27 46 Q32 50 37 46" fill="none" stroke="#0f172a" stroke-width="1.8" stroke-linecap="round"/></svg>`,
        `<svg class="ex-mr-art" viewBox="0 0 64 64"><circle cx="32" cy="16" r="9" fill="#fff" stroke="#0f172a" stroke-width="2"/><circle cx="46" cy="27" r="9" fill="#fff" stroke="#0f172a" stroke-width="2"/><circle cx="40" cy="43" r="9" fill="#fff" stroke="#0f172a" stroke-width="2"/><circle cx="24" cy="43" r="9" fill="#fff" stroke="#0f172a" stroke-width="2"/><circle cx="18" cy="27" r="9" fill="#fff" stroke="#0f172a" stroke-width="2"/><circle cx="32" cy="31" r="9" fill="#fff" stroke="#0f172a" stroke-width="2.2"/><circle cx="29" cy="29" r="1.5" fill="#0f172a"/><circle cx="35" cy="29" r="1.5" fill="#0f172a"/><path d="M29 33 Q32 36 35 33" fill="none" stroke="#0f172a" stroke-width="1.6"/></svg>`
    ];

    function _makeNumOpts(r, ans, deltas) {
        const set = new Set([ans]);
        for (const d of _shuf(r, deltas)) {
            if (set.size >= 4) break;
            if (ans + d >= 0) set.add(ans + d);
        }
        for (let step = 1; set.size < 4; step++) set.add(ans + step);
        const opts = _shuf(r, Array.from(set).map(String));
        return { opts, ans: "ABCD"[opts.indexOf(String(ans))] };
    }

    function _buildMcqs(g, r) {
        const qs = [];
        // Q1: Số bé nhất / lớn nhất trong 4 số
        const lo1 = [0, 1, 12, 110, 1200, 1200][g], hi1 = [0, 20, 98, 980, 9800, 9800][g];
        const nums = _distinctInts(r, 4, lo1, hi1), askMin = r() < 0.5;
        const target = askMin ? Math.min(...nums) : Math.max(...nums);
        const o1 = _shuf(r, nums.map(String));
        qs.push({ stem: `Số ${askMin ? "bé nhất" : "lớn nhất"} trong các số <b>${nums.join(", ")}</b> là:`, opts: o1, ans: "ABCD"[o1.indexOf(String(target))] });

        // Q2: Phép tính 2 bước
        let s2, a2, d2 = [-3, -2, -1, 1, 2, 3, 4];
        if (g === 1) { const a = _int(r, 2, 9), b = _int(r, 2, 10 - Math.min(a, 5)), c = _int(r, 1, a + b - 1); a2 = a + b - c; s2 = `Kết quả của phép tính <b>${a} + ${b} − ${c}</b> là:`; }
        else if (g === 2) { const a = _int(r, 15, 48), b = _int(r, 12, 35), c = _int(r, 8, 25); a2 = a + b - c; s2 = `Kết quả của phép tính <b>${a} + ${b} − ${c}</b> là:`; d2 = [-10, -2, -1, 1, 2, 10]; }
        else if (g === 3) { const a = _int(r, 6, 18), b = _int(r, 3, 7), c = _int(r, 10, 45); a2 = a * b + c; s2 = `Giá trị của biểu thức <b>${a} × ${b} + ${c}</b> là:`; d2 = [-10, -5, -2, 2, 5, 10]; }
        else { const a = _int(r, 12, 35), b = _int(r, 4, 9), c = _int(r, 15, 50); a2 = a * b - c; s2 = `Giá trị của biểu thức <b>${a} × ${b} − ${c}</b> là:`; d2 = [-12, -6, -2, 2, 6, 12]; }
        qs.push({ stem: s2, ..._makeNumOpts(r, a2, d2) });

        // Q3: So sánh 2 biểu thức (> , < , =)
        const a3 = g === 1 ? _int(r, 2, 9) : _int(r, 12, 45), b3 = g === 1 ? _int(r, 1, 8) : _int(r, 8, 35);
        const c3 = g === 1 ? _int(r, 2, 9) : _int(r, 10, 45), d3 = Math.max(1, a3 + b3 - c3 + _pick(r, [-3, -1, 0, 0, 1, 3]));
        const sign3 = (a3 + b3) > (c3 + d3) ? ">" : ((a3 + b3) < (c3 + d3) ? "<" : "=");
        const o3 = _shuf(r, [">", "<", "=", "+"]);
        qs.push({ stem: `Dấu thích hợp điền vào chỗ chấm: <b>${a3} + ${b3} ... ${c3} + ${d3}</b>`, opts: o3, ans: "ABCD"[o3.indexOf(sign3)] });

        // Q4: Tìm số điền chỗ chấm (a + b = ... + c)
        const a4 = g === 1 ? _int(r, 3, 9) : _int(r, 15, 50), b4 = g === 1 ? _int(r, 2, 8) : _int(r, 10, 35);
        const c4 = _int(r, 1, a4 + b4 - 2);
        qs.push({ stem: `Số thích hợp điền vào chỗ chấm: <b>${a4} + ${b4} = ... + ${c4}</b>`, ..._makeNumOpts(r, a4 + b4 - c4, [-3, -2, -1, 1, 2, 3, 5]) });

        // Q5: Số liền trước / liền sau (G1–2) hoặc tìm x (G3–5)
        if (g <= 2) {
            const base5 = g === 1 ? _int(r, 4, 18) : _int(r, 20, 89), after = r() < 0.5;
            qs.push({ stem: `Số liền ${after ? "sau" : "trước"} của số <b>${base5}</b> là:`, ..._makeNumOpts(r, after ? base5 + 1 : base5 - 1, [-2, -1, 1, 2, 3]) });
        } else {
            const x5 = _int(r, 12, 48), k5 = _int(r, 3, 8);
            qs.push({ stem: `Tìm <b>x</b> biết: <b>x × ${k5} = ${x5 * k5}</b>`, ..._makeNumOpts(r, x5, [-6, -3, -1, 1, 3, 6]) });
        }

        // Q6: Toán lời văn ngắn phù hợp khối lớp
        const nm = _pick(r, ["Lan", "Minh", "Hoa", "Nam", "An", "Chi", "Bình"]);
        const it = _pick(r, ["quả táo", "bông hoa", "cái kẹo", "quyển vở", "bút chì", "viên bi"]);
        let s6 = "", a6 = 0, u6 = it;
        if (g <= 2) {
            const add = r() < 0.5, x = g === 1 ? _int(r, 4, 9) : _int(r, 18, 45);
            const y = g === 1 ? _int(r, 2, add ? 8 : x - 1) : _int(r, 8, add ? 32 : x - 5);
            a6 = add ? x + y : x - y;
            s6 = add ? `${nm} có <b>${x}</b> ${it}, mẹ cho thêm <b>${y}</b> ${it}. Hỏi ${nm} có tất cả bao nhiêu ${it}?`
                : `${nm} có <b>${x}</b> ${it}, ${nm} tặng bạn <b>${y}</b> ${it}. Hỏi ${nm} còn lại bao nhiêu ${it}?`;
        } else if (g === 3) {
            const x = _int(r, 4, 9), y = _int(r, 3, 8); a6 = x * y;
            s6 = `Mỗi hộp có <b>${x}</b> ${it}. Hỏi <b>${y}</b> hộp như thế có tất cả bao nhiêu ${it}?`;
        } else if (g === 4) {
            const l = _int(r, 12, 24), w = _int(r, 5, l - 3); a6 = (l + w) * 2; u6 = "cm";
            s6 = `Hình chữ nhật có chiều dài <b>${l} cm</b>, chiều rộng <b>${w} cm</b>. Chu vi hình chữ nhật là:`;
        } else {
            const b = _int(r, 4, 12) * 2, h = _int(r, 5, 13); a6 = (b * h) / 2; u6 = "cm²";
            s6 = `Hình tam giác có đáy <b>${b} cm</b>, chiều cao <b>${h} cm</b>. Diện tích hình tam giác là:`;
        }
        const m6 = _makeNumOpts(r, a6, [-4, -2, -1, 1, 2, 4, 6]);
        qs.push({ stem: s6, opts: m6.opts.map(v => `${v} ${u6}`), ans: m6.ans, wide: true });
        return qs;
    }

    const _arrowSvg = label => `<svg class="ex-mr-arrow" viewBox="0 0 60 28"><text x="27" y="11" text-anchor="middle" font-size="11" font-weight="800" fill="#0f172a">${label}</text><line x1="2" y1="18" x2="50" y2="18" stroke="#0f172a" stroke-width="1.8"/><polygon points="48,13 58,18 48,23" fill="#0f172a"/></svg>`;

    function _picSvg(r, a, b, isSub) {
        const kind = _pick(r, ["apple", "flower", "star"]);
        const icon = (x, y, cross) => {
            let s = kind === "apple"
                ? `<circle cx="${x}" cy="${y + 2}" r="9" fill="#fff" stroke="#0f172a" stroke-width="1.8"/><path d="M${x} ${y - 7} Q${x + 2} ${y - 12} ${x + 5} ${y - 11}" fill="none" stroke="#0f172a" stroke-width="1.6"/>`
                : kind === "flower"
                    ? `<circle cx="${x}" cy="${y - 6}" r="4.5" fill="#fff" stroke="#0f172a" stroke-width="1.5"/><circle cx="${x + 6}" cy="${y}" r="4.5" fill="#fff" stroke="#0f172a" stroke-width="1.5"/><circle cx="${x}" cy="${y + 6}" r="4.5" fill="#fff" stroke="#0f172a" stroke-width="1.5"/><circle cx="${x - 6}" cy="${y}" r="4.5" fill="#fff" stroke="#0f172a" stroke-width="1.5"/><circle cx="${x}" cy="${y}" r="4" fill="#fff" stroke="#0f172a" stroke-width="1.6"/>`
                    : `<polygon points="${x},${y - 9} ${x + 3},${y - 2} ${x + 10},${y - 2} ${x + 4},${y + 2} ${x + 6},${y + 9} ${x},${y + 5} ${x - 6},${y + 9} ${x - 4},${y + 2} ${x - 10},${y - 2} ${x - 3},${y - 2}" fill="#fff" stroke="#0f172a" stroke-width="1.6"/>`;
            return cross ? s + `<line x1="${x - 9}" y1="${y - 9}" x2="${x + 9}" y2="${y + 9}" stroke="#0f172a" stroke-width="2"/>` : s;
        };
        const total = isSub ? a : a + b, w = Math.max(120, total * 24 + 26);
        let parts = "";
        for (let i = 0; i < total; i++) parts += icon(16 + i * 23 + (!isSub && i >= a ? 14 : 0), 26, isSub && i >= (a - b));
        return `<svg class="ex-mr-pic-svg" viewBox="0 0 ${w} 50">${parts}</svg>`;
    }

    function renderMathReviewSheet(sheet) {
        const body = sheet?.querySelector(":scope > .a4-body");
        if (!body) return;
        const rawG = parseInt((typeof CURRENT_GRADE !== "undefined" ? CURRENT_GRADE : window.CURRENT_GRADE) || "1", 10);
        const g = Math.max(1, Math.min(5, Number.isFinite(rawG) && rawG > 0 ? rawG : 1));
        const wid = new URLSearchParams(window.location.search).get("wid") || (typeof SHORT_ID !== "undefined" ? SHORT_ID : "") || String(Date.now());
        const code = window.__activeExamCode || "101";
        const r = _rng(`${wid}|mr|g${g}|${code}`);
        const num = _int(r, 1, 99), idxL = _int(r, 0, CORNER_SVGS.length - 1);
        const artL = CORNER_SVGS[idxL], artR = CORNER_SVGS[(idxL + _int(r, 1, CORNER_SVGS.length - 1)) % CORNER_SVGS.length];

        sheet.classList.add("ex-mr-active");
        const titleEl = sheet.querySelector(".ws-title");
        if (titleEl) titleEl.innerText = `ĐỀ ÔN TẬP TOÁN — LỚP ${g} (ĐỀ SỐ ${num})`;
        const akTitle = document.getElementById("ak-main-title");
        if (akTitle) akTitle.innerText = `ĐÁP ÁN ĐỀ ÔN TẬP TOÁN — LỚP ${g} (ĐỀ SỐ ${num})`;

        const mcqs = _buildMcqs(g, r);
        const b1 = Array.from({ length: 6 }, (_, i) => {
            const add = i % 2 === 0;
            if (g === 1) { const a = _int(r, add ? 1 : 5, add ? 9 : 15), b = _int(r, 1, add ? 10 - Math.min(a, 5) : a - 1); return { q: `${a} ${add ? "+" : "−"} ${b} = ......`, ans: String(add ? a + b : a - b) }; }
            if (g === 2) { const a = _int(r, add ? 14 : 45, add ? 54 : 95), b = _int(r, 11, add ? 39 : a - 10); return { q: `${a} ${add ? "+" : "−"} ${b} = ......`, ans: String(add ? a + b : a - b) }; }
            const a = _int(r, 6, 19), b = _int(r, 3, 9);
            return add ? { q: `${a} × ${b} = ......`, ans: String(a * b) } : { q: `${a * b} : ${b} = ......`, ans: String(a) };
        });
        const chains = Array.from({ length: 2 }, () => {
            const s0 = g === 1 ? _int(r, 2, 7) : _int(r, 10, 35), d1 = g === 1 ? _int(r, 2, 5) : _int(r, 5, 18), m1 = s0 + d1;
            const sub2 = r() < 0.5 && m1 > 4, d2 = sub2 ? _int(r, 1, Math.min(m1 - 1, g === 1 ? 5 : 15)) : _int(r, 2, g === 1 ? 5 : 15);
            return { s0, op1: `+ ${d1}`, m1, op2: `${sub2 ? "−" : "+"} ${d2}`, m2: sub2 ? m1 - d2 : m1 + d2 };
        });
        const cmps = [-2, 0, 3, -1].map(delta => {
            const a = g === 1 ? _int(r, 2, 9) : _int(r, 12, 48), b = g === 1 ? _int(r, 1, 8) : _int(r, 8, 35), rhs = Math.max(1, a + b + delta);
            return { q: `${a} + ${b} <span class="ex-mr-sign-box"></span> ${rhs}`, ans: (a + b) > rhs ? ">" : ((a + b) < rhs ? "<" : "=") };
        });
        const isSub4 = r() < 0.45, a4 = isSub4 ? _int(r, 5, 8) : _int(r, 2, 5), b4 = isSub4 ? _int(r, 2, a4 - 2) : _int(r, 2, 4);
        const ans4 = isSub4 ? `${a4} − ${b4} = ${a4 - b4}` : `${a4} + ${b4} = ${a4 + b4}`;
        const b5Nums = _distinctInts(r, 4, g === 1 ? 1 : 10 * g, g === 1 ? 15 : 25 * g), b5Max = r() < 0.5;
        const b5Ans = b5Max ? Math.max(...b5Nums) : Math.min(...b5Nums);

        body.querySelectorAll(":scope > .ws-section, :scope > .ex-mr-frame, :scope > .ws-score-strip").forEach(el => el.remove());
        const frame = document.createElement("div");
        frame.className = "ex-mr-frame";
        frame.innerHTML = `
            <div class="ex-mr-head">${artL}<div class="ex-mr-title-wrap"><div class="ex-mr-pill" contenteditable="true">ĐỀ ÔN TẬP TOÁN — LỚP ${g}</div>
                <div class="ex-mr-sub"><span>ĐỀ SỐ ${num}</span><span>•</span><span>Thời gian: 35 phút</span><span>•</span><span>Mã đề: ${code}</span></div></div>${artR}</div>
            <div class="ex-mr-info-row" contenteditable="true"><span>Họ và tên: ........................................................................</span><span>Lớp: ..................</span></div>
            <div class="ex-mr-grade-box"><div class="ex-mr-score-cell">Điểm</div><div class="ex-mr-remark-cell">Lời phê của giáo viên:</div></div>
            <div class="ws-section" data-sec="mcq">
                <div class="ws-section-title section-title ex-mr-part-bar">I. TRẮC NGHIỆM (5,0 điểm) — Khoanh tròn vào chữ cái đặt trước câu trả lời đúng:</div>
                <div class="ex-mr-mcq-grid">${mcqs.map((q, i) => `<div class="ex-mr-mcq-card" data-num="${i + 1}" data-ans="${q.ans}">
                    <div class="ex-mr-mcq-stem"><b>Câu ${i + 1}.</b> ${q.stem}</div>
                    <div class="ex-mr-mcq-opts${q.wide ? " is-wide" : ""}">${q.opts.map((o, k) => `<span><b>${"ABCD"[k]}.</b> ${String(o).replace(/</g, "&lt;").replace(/>/g, "&gt;")}</span>`).join("")}</div></div>`).join("")}</div>
            </div>
            <div class="ex-mr-part-bar">II. TỰ LUẬN (5,0 điểm)</div>
            <div class="ws-section" data-sec="essay_1">
                <div class="ws-section-title section-title">Bài 1. Tính (1,0 điểm):</div>
                <div class="ex-mr-calc-grid">${b1.map((x, i) => `<div class="ex-mr-calc-item" data-num="${i + 1}" data-ans="${x.ans}"><span>${x.q}</span></div>`).join("")}</div>
            </div>
            <div class="ws-section" data-sec="essay_2">
                <div class="ws-section-title section-title">Bài 2. Điền số thích hợp vào ô trống (1,0 điểm):</div>
                <div class="ex-mr-chain-grid">${chains.map((c, i) => `<div class="ex-mr-chain-card">
                    <span class="ex-mr-box">${c.s0}</span>${_arrowSvg(c.op1)}<span class="ex-mr-box is-blank" data-num="${i + 1}a" data-ans="${c.m1}"></span>${_arrowSvg(c.op2)}<span class="ex-mr-box is-blank" data-num="${i + 1}b" data-ans="${c.m2}"></span></div>`).join("")}</div>
            </div>
            <div class="ws-section" data-sec="essay_3">
                <div class="ws-section-title section-title">Bài 3. Điền dấu (&gt; , &lt; , =) thích hợp vào ô trống (1,0 điểm):</div>
                <div class="ex-mr-cmp-grid">${cmps.map((c, i) => `<div class="ex-mr-cmp-item" data-num="${i + 1}" data-ans="${c.ans}"><span><b>${"abcd"[i]})</b> ${c.q}</span></div>`).join("")}</div>
            </div>
            <div class="ex-mr-bottom-row">
                <div class="ws-section" data-sec="essay_4">
                    <div class="ws-section-title section-title">Bài 4. Quan sát hình vẽ và viết phép tính vào ô ly (1,0 điểm):</div>
                    <div class="ex-mr-pic-wrap" data-num="1" data-ans="${ans4}">${_picSvg(r, a4, b4, isSub4)}<div class="ex-mr-oly"><span></span><span></span><span></span><span></span><span></span></div></div>
                </div>
                <div class="ws-section" data-sec="essay_5">
                    <div class="ws-section-title section-title">Bài 5. Khoanh vào số ${b5Max ? "lớn nhất" : "bé nhất"} (1,0 điểm):</div>
                    <div class="ex-mr-pill-box" data-num="1" data-ans="${b5Ans}">${b5Nums.map(n => `<span>${n}</span>`).join("")}</div>
                </div>
            </div>`;
        body.appendChild(frame);
        const akSub = document.querySelector("#answer-key-sheet .ws-subtitle");
        if (akSub) akSub.innerText = `Đề: ĐỀ ÔN TẬP TOÁN — LỚP ${g} (Đề số ${num} · Mã đề ${code})`;
    }

    root.renderMathReviewSheet = renderMathReviewSheet;
})(window);
