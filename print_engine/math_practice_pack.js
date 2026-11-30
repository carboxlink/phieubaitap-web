/* =============================================================================
   MATH PRACTICE PACK ENGINE (Đặt tính rồi tính + Xem đồng hồ kim SVG — Lớp 1–5)
   ============================================================================= */
(function (root) {
    function _rng(seedStr) {
        let h = 2166136261;
        for (let i = 0; i < seedStr.length; i++) { h ^= seedStr.charCodeAt(i); h = Math.imul(h, 16777619); }
        return () => { h += 0x6D2B79F5; let t = Math.imul(h ^ (h >>> 15), 1 | h); t ^= t + Math.imul(t ^ (t >>> 7), 61 | t); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    }
    const _int = (rng, lo, hi) => lo + Math.floor(rng() * (hi - lo + 1));
    const _fmt = n => Number.isInteger(n) ? String(n) : String(Number(n.toFixed(2))).replace(".", ",");

    function _makeVerticalOps(grade, rng) {
        const ops = [];
        const g = Math.max(1, Math.min(5, parseInt(grade || "3", 10)));
        for (let i = 0; i < 8; i++) {
            if (g === 1) {
                const isAdd = i % 2 === 0;
                if (isAdd) {
                    const a1 = _int(rng, 1, 6), a0 = _int(rng, 0, 5), b1 = _int(rng, 1, 9 - a1), b0 = _int(rng, 1, 9 - a0);
                    const a = a1 * 10 + a0, b = b1 * 10 + b0;
                    ops.push({ a, b, op: "+", ans: a + b });
                } else {
                    const a1 = _int(rng, 4, 9), a0 = _int(rng, 4, 9), b1 = _int(rng, 1, a1 - 1), b0 = _int(rng, 1, a0);
                    const a = a1 * 10 + a0, b = b1 * 10 + b0;
                    ops.push({ a, b, op: "−", ans: a - b });
                }
            } else if (g === 2) {
                if (i < 4) {
                    const a = _int(rng, 18, 69), b = _int(rng, 15, 99 - a);
                    ops.push({ a, b, op: "+", ans: a + b });
                } else {
                    const a = _int(rng, 45, 98), b = _int(rng, 16, a - 12);
                    ops.push({ a, b, op: "−", ans: a - b });
                }
            } else if (g === 3) {
                if (i < 2) { const a = _int(rng, 1250, 5400), b = _int(rng, 1120, 4200); ops.push({ a, b, op: "+", ans: a + b }); }
                else if (i < 4) { const a = _int(rng, 4500, 9600), b = _int(rng, 1250, 3900); ops.push({ a, b, op: "−", ans: a - b }); }
                else if (i < 6) { const a = _int(rng, 112, 328), b = _int(rng, 3, 9); ops.push({ a, b, op: "×", ans: a * b }); }
                else { const b = _int(rng, 3, 9), q = _int(rng, 18, 95); ops.push({ a: b * q, b, op: ":", ans: q }); }
            } else if (g === 4) {
                if (i < 2) { const a = _int(rng, 14500, 62000), b = _int(rng, 12800, 35000); ops.push({ a, b, op: "+", ans: a + b }); }
                else if (i < 4) { const a = _int(rng, 52000, 95000), b = _int(rng, 14500, 48000); ops.push({ a, b, op: "−", ans: a - b }); }
                else if (i < 6) { const a = _int(rng, 124, 485), b = _int(rng, 12, 38); ops.push({ a, b, op: "×", ans: a * b }); }
                else { const b = _int(rng, 12, 32), q = _int(rng, 14, 65); ops.push({ a: b * q, b, op: ":", ans: q }); }
            } else {
                if (i < 2) { const a = _int(rng, 125, 580) / 10, b = _int(rng, 115, 420) / 10; ops.push({ a, b, op: "+", ans: Number((a + b).toFixed(2)) }); }
                else if (i < 4) { const a = _int(rng, 450, 950) / 10, b = _int(rng, 125, 410) / 10; ops.push({ a, b, op: "−", ans: Number((a - b).toFixed(2)) }); }
                else if (i < 6) { const a = _int(rng, 12, 48) / 2, b = _int(rng, 2, 8) / 2; ops.push({ a, b, op: "×", ans: Number((a * b).toFixed(2)) }); }
                else { const b = _int(rng, 2, 8), q = _int(rng, 12, 45) / 10; ops.push({ a: Number((b * q).toFixed(2)), b, op: ":", ans: q }); }
            }
        }
        return ops;
    }

    function renderMathVerticalSheet(sheet) {
        const body = sheet?.querySelector(":scope > .a4-body");
        if (!body) return;
        const g = Math.max(1, Math.min(5, parseInt((typeof CURRENT_GRADE !== "undefined" ? CURRENT_GRADE : window.CURRENT_GRADE) || "3", 10)));
        const wid = new URLSearchParams(window.location.search).get("wid") || (typeof SHORT_ID !== "undefined" ? SHORT_ID : "") || String(Date.now());
        const rng = _rng(`${wid}|mv|g${g}|${window.__activeExamCode || "101"}`);
        const ops = _makeVerticalOps(g, rng);

        const brand = document.getElementById("ws-brand-line");
        if (brand) brand.innerText = "TRƯỜNG TIỂU HỌC ............................ - TỔ TOÁN HỌC";
        const title = sheet.querySelector(".ws-title");
        if (title) title.innerText = `PHIẾU LUYỆN TẬP ĐẶT TÍNH RỒI TÍNH — TOÁN LỚP ${g}`;
        const student = document.getElementById("ws-student-line");
        if (student) student.innerText = "Họ và tên học sinh: ........................................................... Lớp: ............. Thời gian: 30 phút";

        body.querySelectorAll(":scope > .ws-section").forEach(s => s.remove());

        const sec1 = document.createElement("div");
        sec1.className = "ws-section";
        sec1.dataset.sec = "calc";
        sec1.innerHTML = `
            <div class="ws-section-title section-title">Bài 1. Đặt tính rồi tính (Học sinh viết rõ từng hàng thẳng cột)</div>
            <div class="ex-mp-calc-grid">
                ${ops.map((o, i) => `
                <div class="ex-mp-calc-box" data-ans="${_fmt(o.ans)}">
                    <div class="ex-mp-calc-num">Câu ${i + 1}</div>
                    ${o.op === ":" ? `<div class="ex-mp-div">
                        <div class="ex-mp-div-left">${_fmt(o.a)}</div>
                        <div class="ex-mp-div-right"><div class="ex-mp-div-divisor">${_fmt(o.b)}</div><div class="ex-mp-div-quot"></div></div>
                    </div>` : `<div class="ex-mp-vert">
                        <span></span><span class="ex-mp-val">${_fmt(o.a)}</span>
                        <span class="ex-mp-op">${o.op}</span><span class="ex-mp-val">${_fmt(o.b)}</span>
                        <div class="ex-mp-line"></div>
                    </div>`}
                </div>`).join("")}
            </div>`;

        const fillRows = [];
        for (let i = 0; i < 6; i++) {
            const a = g <= 2 ? _int(rng, 10, 45) : _int(rng, 25, 180);
            const b = g <= 2 ? _int(rng, 5, 35) : _int(rng, 15, 120);
            const sum = a + b;
            fillRows.push(i % 2 === 0
                ? { q: `${a} + <span class="ex-mp-blank-box"></span> = ${sum}`, ans: String(b) }
                : { q: `<span class="ex-mp-blank-box"></span> − ${b} = ${a}`, ans: String(sum) });
        }
        const sec2 = document.createElement("div");
        sec2.className = "ws-section";
        sec2.dataset.sec = "fill";
        sec2.innerHTML = `
            <div class="ws-section-title section-title">Bài 2. Tìm số thích hợp điền vào ô trống</div>
            <div class="ex-mp-two-col">
                ${fillRows.map((r, i) => `<div class="ex-mp-row-item" data-ans="${r.ans}"><span><b>${i + 1}.</b> ${r.q}</span></div>`).join("")}
            </div>`;

        const cmpRows = [];
        for (let i = 0; i < 6; i++) {
            const a = g <= 2 ? _int(rng, 12, 48) : _int(rng, 30, 220);
            const b = g <= 2 ? _int(rng, 6, 32) : _int(rng, 20, 150);
            const delta = [-10, -5, 0, 0, 5, 10][i];
            const rhs = a + b + delta;
            const sign = (a + b) > rhs ? ">" : ((a + b) < rhs ? "<" : "=");
            cmpRows.push({ q: `${a} + ${b} <span class="ex-mp-sign-circle"></span> ${rhs}`, ans: sign });
        }
        const sec3 = document.createElement("div");
        sec3.className = "ws-section";
        sec3.dataset.sec = "mcq";
        sec3.innerHTML = `
            <div class="ws-section-title section-title">Bài 3. Điền dấu (&gt; , &lt; , =) thích hợp vào hình tròn</div>
            <div class="ex-mp-two-col">
                ${cmpRows.map((r, i) => `<div class="ex-mp-row-item" data-ans="${r.ans}"><span><b>${i + 1}.</b> ${r.q}</span></div>`).join("")}
            </div>`;

        [sec1, sec2, sec3].forEach(s => body.appendChild(s));
        const akTitle = document.getElementById("ak-main-title");
        if (akTitle) akTitle.innerText = `ĐÁP ÁN PHIẾU ĐẶT TÍNH RỒI TÍNH — TOÁN LỚP ${g}`;
    }

    function _drawClockSvg(hour, minute, showHands = true) {
        const ticks = Array.from({ length: 60 }, (_, i) => {
            const ang = (i * 6 - 90) * Math.PI / 180;
            const r1 = i % 5 === 0 ? 41 : 44, r2 = 47;
            const x1 = 50 + r1 * Math.cos(ang), y1 = 50 + r1 * Math.sin(ang);
            const x2 = 50 + r2 * Math.cos(ang), y2 = 50 + r2 * Math.sin(ang);
            return `<line x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="#0f172a" stroke-width="${i % 5 === 0 ? 1.8 : 0.8}"/>`;
        }).join("");
        const nums = Array.from({ length: 12 }, (_, idx) => {
            const n = idx + 1, ang = (n * 30 - 90) * Math.PI / 180;
            const x = 50 + 34 * Math.cos(ang), y = 50 + 34 * Math.sin(ang) + 3.2;
            return `<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" text-anchor="middle" font-size="9.5" font-weight="800" fill="#0f172a">${n}</text>`;
        }).join("");
        let hands = "";
        if (showHands) {
            const mAng = (minute * 6 - 90) * Math.PI / 180;
            const hAng = (((hour % 12) * 30 + minute * 0.5) - 90) * Math.PI / 180;
            hands = `
                <line x1="50" y1="50" x2="${(50 + 23 * Math.cos(hAng)).toFixed(1)}" y2="${(50 + 23 * Math.sin(hAng)).toFixed(1)}" stroke="#0f172a" stroke-width="3.2" stroke-linecap="round"/>
                <line x1="50" y1="50" x2="${(50 + 34 * Math.cos(mAng)).toFixed(1)}" y2="${(50 + 34 * Math.sin(mAng)).toFixed(1)}" stroke="#2563eb" stroke-width="2" stroke-linecap="round"/>`;
        }
        return `<svg class="ex-mp-clock-svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="48" fill="#fff" stroke="#0f172a" stroke-width="2.2"/>${ticks}${nums}${hands}<circle cx="50" cy="50" r="2.8" fill="#0f172a"/></svg>`;
    }

    function _formatViTime(h, m) {
        if (m === 0) return `${h} giờ đúng`;
        if (m === 30) return `${h} giờ 30 phút (${h} giờ rưỡi)`;
        if (m >= 45) return `${h} giờ ${m} phút (${h === 12 ? 1 : h + 1} giờ kém ${60 - m} phút)`;
        return `${h} giờ ${m} phút`;
    }

    function renderMathClockSheet(sheet) {
        const body = sheet?.querySelector(":scope > .a4-body");
        if (!body) return;
        const g = Math.max(1, Math.min(5, parseInt((typeof CURRENT_GRADE !== "undefined" ? CURRENT_GRADE : window.CURRENT_GRADE) || "2", 10)));
        const wid = new URLSearchParams(window.location.search).get("wid") || (typeof SHORT_ID !== "undefined" ? SHORT_ID : "") || String(Date.now());
        const rng = _rng(`${wid}|mc|g${g}|${window.__activeExamCode || "101"}`);
        const minChoices = g === 1 ? [0] : (g === 2 ? [0, 15, 30] : [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55]);

        const brand = document.getElementById("ws-brand-line");
        if (brand) brand.innerText = "TRƯỜNG TIỂU HỌC ............................ - TỔ TOÁN HỌC";
        const title = sheet.querySelector(".ws-title");
        if (title) title.innerText = `PHIẾU BÀI TẬP XEM ĐỒNG HỒ KIM & THỜI GIAN — LỚP ${g}`;
        const student = document.getElementById("ws-student-line");
        if (student) student.innerText = "Họ và tên học sinh: ........................................................... Lớp: ............. Thời gian: 30 phút";

        body.querySelectorAll(":scope > .ws-section").forEach(s => s.remove());

        const readClocks = Array.from({ length: 6 }, () => ({
            h: _int(rng, 1, 12), m: minChoices[_int(rng, 0, minChoices.length - 1)]
        }));
        const sec1 = document.createElement("div");
        sec1.className = "ws-section";
        sec1.dataset.sec = "clocks_read";
        sec1.innerHTML = `
            <div class="ws-section-title section-title">Bài 1. Quan sát mặt đồng hồ và viết số giờ tương ứng</div>
            <div class="ex-mp-clock-grid">
                ${readClocks.map((c, i) => `
                <div class="ex-mp-clock-card" data-ans="${_formatViTime(c.h, c.m)}">
                    <div class="ex-mp-clock-label">Đồng hồ ${i + 1}</div>
                    ${_drawClockSvg(c.h, c.m, true)}
                    <div class="ex-mp-clock-ans">..... giờ ..... phút</div>
                </div>`).join("")}
            </div>`;

        const drawClocks = Array.from({ length: 3 }, () => ({
            h: _int(rng, 1, 12), m: minChoices[_int(rng, 0, minChoices.length - 1)]
        }));
        const sec2 = document.createElement("div");
        sec2.className = "ws-section";
        sec2.dataset.sec = "clocks_draw";
        const _handDesc = (h, m) => {
            const nxt = h === 12 ? 1 : h + 1;
            if (m === 0) return `Kim giờ chỉ số ${h}, kim phút chỉ số 12`;
            if (m === 30) return `Kim giờ ở giữa số ${h} và ${nxt}, kim phút chỉ số 6`;
            return `Kim giờ qua số ${h} một chút, kim phút chỉ số ${m / 5}`;
        };
        sec2.innerHTML = `
            <div class="ws-section-title section-title">Bài 2. Em hãy tự vẽ kim giờ (ngắn) và kim phút (dài) lên mặt đồng hồ</div>
            <div class="ex-mp-clock-grid">
                ${drawClocks.map((c, i) => `
                <div class="ex-mp-clock-card" data-ans="${_handDesc(c.h, c.m)}">
                    <div class="ex-mp-clock-label">Hình ${i + 1}</div>
                    ${_drawClockSvg(c.h, c.m, false)}
                    <div class="ex-mp-clock-ans"><b>${c.h} giờ ${c.m === 0 ? "đúng" : c.m + " phút"}</b></div>
                </div>`).join("")}
            </div>`;

        const h1 = _int(rng, 7, 10), d1 = (g <= 2 ? [15, 30] : [15, 30, 45])[_int(rng, 0, g <= 2 ? 1 : 2)];
        const h2 = _int(rng, 13, 16), m2 = [10, 15, 20, 25][_int(rng, 0, 3)], d2 = [20, 25, 30, 35][_int(rng, 0, 3)];
        const hrs = _int(rng, 2, 5), days = _int(rng, 2, 4), pmH = _int(rng, 1, 6);
        const endM2 = m2 + d2, endH2 = h2 + Math.floor(endM2 / 60), remM2 = endM2 % 60;
        const timeQs = g <= 2 ? [
            { q: `1 giờ bằng bao nhiêu phút?`, ans: `60 phút` },
            { q: `1 ngày có tất cả bao nhiêu giờ?`, ans: `24 giờ` },
            { q: `Nam học từ ${h1} giờ đúng trong ${d1} phút. Nam học xong lúc mấy giờ?`, ans: _formatViTime(h1, d1) },
            { q: `${pmH} giờ chiều còn được gọi là mấy giờ trong ngày?`, ans: `${pmH + 12} giờ` }
        ] : [
            { q: `${hrs} giờ bằng bao nhiêu phút?`, ans: `${hrs * 60} phút` },
            { q: `${days} ngày có tất cả bao nhiêu giờ?`, ans: `${days * 24} giờ` },
            { q: `Nam học từ ${h1} giờ đúng trong ${d1} phút. Nam học xong lúc mấy giờ?`, ans: _formatViTime(h1, d1) },
            { q: `Tiết học bắt đầu lúc ${h2} giờ ${m2} phút và kéo dài ${d2} phút. Kết thúc lúc mấy giờ?`, ans: _formatViTime(endH2, remM2) }
        ];
        const sec3 = document.createElement("div");
        sec3.className = "ws-section";
        sec3.dataset.sec = "fill";
        sec3.innerHTML = `
            <div class="ws-section-title section-title">Bài 3. Trả lời nhanh câu hỏi về thời gian</div>
            <div class="ex-mp-two-col">
                ${timeQs.map((t, i) => `<div class="ex-mp-row-item" data-ans="${t.ans}"><span><b>${i + 1}.</b> ${t.q} ➔ ..................</span></div>`).join("")}
            </div>`;

        [sec1, sec2, sec3].forEach(s => body.appendChild(s));
        const akTitle = document.getElementById("ak-main-title");
        if (akTitle) akTitle.innerText = `ĐÁP ÁN PHIẾU XEM ĐỒNG HỒ & THỜI GIAN — LỚP ${g}`;
    }

    root.renderMathVerticalSheet = renderMathVerticalSheet;
    root.renderMathClockSheet = renderMathClockSheet;
})(window);
