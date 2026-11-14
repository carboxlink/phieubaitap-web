/* =============================================================================
   PBT VOICE — ĐỌC TO ĐA NGÔN NGỮ (Web Speech API của trình duyệt, 0đ, không tải server)
   -----------------------------------------------------------------------------
   Văn bản trong đề thường TRỘN nhiều thứ tiếng:
     "저는 ___ 사람입니다. (Tôi là người Việt Nam)."  /  "本 (ほん)"  /  "(Xin lỗi - duìbuqǐ)"
   -> Tách theo chữ viết: Hangul=ko, Kana=ja, Hán=zh (hoặc ja nếu đề tiếng Nhật), Latin có
      dấu tiếng Việt=vi, Latin thường=ngôn ngữ của đề. Mỗi đoạn đọc bằng ĐÚNG giọng của nó.
   -> Bỏ qua: chỗ trống "____", phiên âm IPA /.../, pinyin/romaji trong ngoặc, furigana lặp.
   ============================================================================= */
(function (root) {
    const VI = "ăâđêôơưãẽĩõũỹảẻỉỏủỷạẹịọụỵằắẳẵặầấẩẫậềếểễệồốổỗộờớởỡợừứửữựĂÂĐÊÔƠƯ";
    const RE_VI = new RegExp(`[${VI}]`, "i");
    const RE_PINYIN = /[āēīōūǎěǐǒǔǖǘǚǜü]/i;
    const LANG_NAME = { en: "Tiếng Anh", zh: "Tiếng Trung", ja: "Tiếng Nhật", ko: "Tiếng Hàn", vi: "Tiếng Việt", fr: "Tiếng Pháp" };
    const LANG_TAG = { en: "en-US", zh: "zh-CN", ja: "ja-JP", ko: "ko-KR", vi: "vi-VN", fr: "fr-FR" };
    const SAMPLE = { en: "Hello! How are you?", zh: "你好！", ja: "こんにちは。", ko: "안녕하세요?", vi: "Xin chào các bạn!", fr: "Bonjour !" };
    const RATES = { slow: 0.7, normal: 0.9, fast: 1.05 };

    function charKind(ch) {
        const c = ch.codePointAt(0);
        if ((c >= 0xAC00 && c <= 0xD7AF) || (c >= 0x1100 && c <= 0x11FF) || (c >= 0x3130 && c <= 0x318F)) return "ko";
        if ((c >= 0x3040 && c <= 0x30FF) || (c >= 0x31F0 && c <= 0x31FF)) return "kana";
        if ((c >= 0x3400 && c <= 0x9FFF) || (c >= 0xF900 && c <= 0xFAFF)) return "han";
        if (/\p{L}/u.test(ch)) return "latin";
        return "other";                                     // số, dấu câu, khoảng trắng
    }

    /** Một cụm chữ Latin thuộc tiếng nào (hoặc null = bỏ qua vì là phiên âm). */
    function latinLang(txt, base, inParens) {
        const hasVi = RE_VI.test(txt), hasPy = RE_PINYIN.test(txt);
        // Dấu sắc/huyền/nặng thường (á à í...) không có trong romaji/romanization Hàn -> là tiếng Việt;
        // riêng đề tiếng Trung thì pinyin cũng dùng các dấu này -> chỉ nhận là Việt khi có >= 2 từ
        const hasAccent = /[áàíìúùóòéèýỳ]/i.test(txt);
        if (hasVi && !hasPy) return "vi";
        if (hasPy) return null;                              // pinyin: đã có chữ Hán đọc rồi
        if (hasAccent && (base !== "zh" || txt.trim().split(/\s+/).length >= 2)) return "vi";
        if (base === "vi") return "vi";
        if (base === "en" || base === "fr") return inParens ? "vi" : base;   // ngoặc = nghĩa tiếng Việt
        if (inParens) return null;                           // romaji / romanization: "hon", "keom-pyu-teo"
        return txt.replace(/[^\p{L}]/gu, "").length <= 2 ? null : "vi";      // nhãn "A:", "B:"
    }

    function runsOf(text, base, inParens) {
        const out = [];
        let cur = null, pending = "";
        for (const ch of text) {
            const k = charKind(ch);
            if (k === "other") { if (cur) cur.text += ch; else pending += ch; continue; }
            const lang = k === "ko" ? "ko" : k === "kana" ? "ja" : k === "han" ? (base === "ja" ? "ja" : "zh") : "latin";
            if (cur && cur.kind === lang) { cur.text += ch; continue; }
            cur = { kind: lang, text: pending + ch };
            pending = "";
            out.push(cur);
        }
        return out.map(r => ({ lang: r.kind === "latin" ? latinLang(r.text, base, inParens) : r.kind, text: r.text }));
    }

    /** Tách văn bản thành [{lang, text}] theo đúng thứ tiếng; đã lọc phần không cần đọc. */
    function segment(text, baseTag) {
        const base = String(baseTag || "en").slice(0, 2).toLowerCase();
        const clean = String(text || "")
            .replace(/\/[^/\n]*[ˈˌəɪʊæʌɔːθðŋʃʒ][^/\n]*\//g, " ")   // IPA /ˈmjuː.zɪk/
            .replace(/_{2,}|\.{4,}|…+/g, " , ")                    // chỗ trống -> ngắt nhịp
            .replace(/(\p{L})\s*\/\s*(?=\p{L})/gu, "$1, ")           // "ngày/đêm" -> "ngày, đêm"
            .replace(/[➔→⟶]/g, " ");
        const parts = clean.split(/(\([^()]*\)|（[^（）]*）)/);
        let segs = [];
        parts.forEach(p => {
            if (!p) return;
            const paren = /^[(（].*[)）]$/.test(p);
            if (!paren) { segs.push(...runsOf(p, base, false)); return; }
            const inner = p.slice(1, -1);
            const prev = segs[segs.length - 1];
            // Furigana: "本 (ほん)" -> không đọc lặp phần kana trong ngoặc
            if (base === "ja" && /^[\u3040-\u30FF\s]+$/.test(inner) && prev && prev.lang === "ja") return;
            inner.split(/\s+[-–]\s+/).forEach(piece => segs.push(...runsOf(piece, base, true)));
        });
        segs = segs.filter(s => s.lang && /[\p{L}\p{N}]/u.test(s.text));
        const merged = [];
        segs.forEach(s => {
            const last = merged[merged.length - 1];
            if (last && last.lang === s.lang) last.text += " " + s.text; else merged.push({ ...s });
        });
        return merged.map(s => ({ lang: s.lang, text: s.text.replace(/\s+/g, " ").replace(/^[\s,.;:!?。，、！？：；]+/, "").trim() }))
            .filter(s => /[\p{L}\p{N}]/u.test(s.text));
    }

    // ---------------------------------------------------------------- phần trình duyệt
    if (typeof window === "undefined") { root.PBTVoiceCore = { segment }; return; }
    const synth = window.speechSynthesis;
    const store = {
        get rate() { return localStorage.getItem("pbt_voice_rate") || "normal"; },
        set rate(v) { localStorage.setItem("pbt_voice_rate", v); },
        get readVi() { return localStorage.getItem("pbt_voice_vi") !== "0"; },
        set readVi(v) { localStorage.setItem("pbt_voice_vi", v ? "1" : "0"); },
    };
    let base = "en", token = 0, queue = [], warned = new Set(), stopBtn = null;

    function bestVoice(lang) {
        const all = synth ? synth.getVoices() : [];
        if (!all.length) return undefined;                  // chưa biết (trình duyệt chưa nạp danh sách)
        const want = LANG_TAG[lang].toLowerCase(), pre = lang;
        const norm = v => v.lang.replace("_", "-").toLowerCase();
        let c = all.filter(v => norm(v) === want);
        if (!c.length) c = all.filter(v => norm(v).startsWith(pre));
        if (!c.length) return null;
        const score = v => (/natural|neural|online|premium|enhanced/i.test(v.name) ? 3 : 0)
            + (/google|microsoft/i.test(v.name) ? 1 : 0) + (v.default ? 0.5 : 0);
        return c.sort((a, b) => score(b) - score(a))[0];
    }

    function toast(msg) {
        let t = document.getElementById("vc-toast");
        if (!t) { t = document.createElement("div"); t.id = "vc-toast"; t.className = "vc-toast no-print"; t.setAttribute("role", "status"); document.body.appendChild(t); }
        t.textContent = msg; t.hidden = false;
        clearTimeout(t._h); t._h = setTimeout(() => { t.hidden = true; }, 6000);
    }
    function setSpeaking(on) {
        if (!stopBtn) {
            stopBtn = document.createElement("button");
            stopBtn.type = "button"; stopBtn.className = "vc-stop no-print"; stopBtn.textContent = "⏹ Dừng đọc";
            stopBtn.addEventListener("click", stop); document.body.appendChild(stopBtn);
        }
        stopBtn.hidden = !on;
    }

    function plan(text, gapAfter) {
        const items = [];
        segment(text, base).forEach(seg => {
            if (seg.lang === "vi" && base !== "vi" && !store.readVi) return;
            const voice = bestVoice(seg.lang);
            if (voice === null) {
                if (!warned.has(seg.lang)) { warned.add(seg.lang); toast(`Máy này chưa có giọng đọc ${LANG_NAME[seg.lang]}. Mở "🔊 Giọng đọc" để xem cách cài.`); }
                if (seg.lang !== base) return;               // tiếng Việt đọc bằng giọng ngoại -> bỏ qua cho đỡ sai
            }
            // Câu dài đọc từng câu: tránh lỗi trình duyệt tự ngắt khi đọc quá ~15 giây
            seg.text.split(/(?<=[.!?。！？])\s*/).filter(s => /[\p{L}\p{N}]/u.test(s)).forEach(sentence =>
                items.push({ text: sentence, lang: LANG_TAG[seg.lang], voice, gap: 120 }));
        });
        if (items.length) items[items.length - 1].gap = gapAfter;
        return items;
    }
    function play(t) {
        if (t !== token) return;
        const it = queue.shift();
        if (!it) { setSpeaking(false); return; }
        const u = new SpeechSynthesisUtterance(it.text);
        u.lang = it.lang;
        if (it.voice) u.voice = it.voice;
        u.rate = RATES[store.rate] || 0.9;
        u.onend = u.onerror = () => setTimeout(() => play(t), it.gap);
        synth.speak(u);
    }
    function stop() { token++; queue = []; if (synth) synth.cancel(); setSpeaking(false); }
    /** Đọc 1 đoạn hoặc cả danh sách (mỗi mục cách nhau gapMs). */
    function speak(textOrList, gapMs = 700) {
        if (!synth) { toast("Trình duyệt này không hỗ trợ đọc to. Hãy thử Chrome, Edge hoặc Safari."); return; }
        stop();
        const list = Array.isArray(textOrList) ? textOrList : [textOrList];
        queue = list.flatMap(x => plan(x, gapMs));
        if (!queue.length) return;
        setSpeaking(true);
        play(token);
    }

    // ---------------------------------------------------------------- bảng cài đặt
    const HELP = "Máy tính Windows: dùng trình duyệt Edge (có sẵn giọng đọc nhiều thứ tiếng), hoặc vào Cài đặt → Thời gian & ngôn ngữ → Giọng nói để thêm giọng. " +
        "Điện thoại Android: Cài đặt → tìm \"Chuyển văn bản thành giọng nói\" → tải thêm dữ liệu giọng. iPhone: Cài đặt → Trợ năng → Nội dung được đọc → Giọng nói.";
    function mountSettings(el) {
        if (!el) return;
        const langs = [base].concat(base !== "vi" ? ["vi"] : []);
        const render = () => {
            const rows = langs.map(l => {
                const v = bestVoice(l);
                const st = v === undefined ? "⏳ đang kiểm tra…" : v ? `✅ ${v.name}` : "⚠️ Máy chưa có giọng đọc này";
                return `<li><b>${LANG_NAME[l]}</b> <span>${st}</span> <button type="button" class="vc-try" data-l="${l}">▶ Nghe thử</button></li>`;
            }).join("");
            el.innerHTML = `
                <div class="vc-row"><span>Tốc độ:</span>${Object.keys(RATES).map(k =>
                    `<button type="button" class="vc-rate${store.rate === k ? " is-on" : ""}" data-r="${k}">${{ slow: "🐢 Chậm", normal: "🙂 Vừa", fast: "🐇 Nhanh" }[k]}</button>`).join("")}</div>
                ${base !== "vi" ? `<label class="vc-row"><input type="checkbox" class="vc-vi" ${store.readVi ? "checked" : ""}> Đọc cả phần nghĩa tiếng Việt</label>` : ""}
                <ul class="vc-list">${rows}</ul>
                <details class="vc-help"><summary>Không nghe được tiếng? Xem cách cài giọng đọc</summary><p>${HELP}</p></details>`;
            el.querySelectorAll(".vc-rate").forEach(b => b.addEventListener("click", () => { store.rate = b.dataset.r; render(); }));
            el.querySelector(".vc-vi")?.addEventListener("change", e => { store.readVi = e.target.checked; });
            el.querySelectorAll(".vc-try").forEach(b => b.addEventListener("click", () => speak(SAMPLE[b.dataset.l])));
        };
        render();
        if (synth) synth.addEventListener?.("voiceschanged", render);
        setTimeout(render, 1500);
    }

    root.PBTVoice = {
        init(baseTag) { base = String(baseTag || "en").slice(0, 2).toLowerCase(); if (!LANG_TAG[base]) base = "en"; synth && synth.getVoices(); },
        speak, stop, segment, mountSettings, bestVoice,
    };
})(typeof window !== "undefined" ? window : globalThis);
