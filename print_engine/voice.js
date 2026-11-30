/* =============================================================================
   PBT HYBRID VOICE ENGINE — KOKORO v1.0 (EN/JA/KO/ZH) + VIENEU-TTS (VI)
   -----------------------------------------------------------------------------
   - Thay thế hoàn toàn giọng đọc robot của trình duyệt bằng Hybrid Neural TTS
     chạy cục bộ trên Server (/api/tts/generate) xuất MP3 96kbps chuẩn Loudnorm.
   - Hỗ trợ đúng 5 ngôn ngữ: Tiếng Anh (en), Tiếng Nhật (ja), Tiếng Hàn (ko),
     Tiếng Việt (vi), Tiếng Trung (zh) & tự động đọc song ngữ Việt – Ngoại.
   ============================================================================= */
(function (root) {
    const SUPPORTED_LANGS = ["en", "ja", "ko", "vi", "zh"];
    const LANG_NAME = {
        en: "Tiếng Anh (English)",
        ja: "Tiếng Nhật (日本語)",
        ko: "Tiếng Hàn (한국어)",
        vi: "Tiếng Việt",
        zh: "Tiếng Trung (中文)"
    };

    const VOICE_CATALOG = {
        en: [
            { id: "en_female_warm", label: "Cô giáo giọng Mỹ (Ấm áp, chuẩn bản xứ)", sample: "Number 1. Listen carefully and circle the word: elephant." },
            { id: "en_female_uk", label: "Cô giáo giọng Anh – Anh (Chuẩn SGK / Cambridge)", sample: "Hello class! Today we are learning Unit 4: Our Bodies." },
            { id: "en_male_clear", label: "Thầy giáo giọng Mỹ – Anh (Trầm rõ)", sample: "Good morning! Please listen to the dialogue and choose the correct answer." }
        ],
        ja: [
            { id: "jf_alpha", label: "Cô giáo giọng Nhật chuẩn Tokyo", sample: "こんにちは。次の文を読んで、正しい答えを選んでください。" },
            { id: "jm_kumo", label: "Thầy giáo giọng Nhật trầm rõ", sample: "はじめまして。わたしはベトナムから来ました。" }
        ],
        ko: [
            { id: "kf_sarah", label: "Cô giáo giọng Hàn chuẩn Seoul", sample: "안녕하세요? 다음을 잘 듣고 알맞은 것을 고르십시오." },
            { id: "km_kevin", label: "Thầy giáo giọng Hàn rõ chữ", sample: "반갑습니다. 오늘 한국어 발음을 연습해 봅시다." }
        ],
        vi: [
            { id: "vi_female_north", label: "Cô giáo Tiếng Việt (Giọng Miền Bắc)", sample: "Các em hãy lắng nghe thật kỹ và khoanh tròn vào đáp án đúng nhé." },
            { id: "vi_female_south", label: "Cô giáo Tiếng Việt (Giọng Miền Nam)", sample: "Chào các em, hôm nay cô trò mình cùng luyện đọc bài tập tiếng Việt nhé." },
            { id: "vi_male_north", label: "Thầy giáo Tiếng Việt (Giọng Miền Bắc)", sample: "Đọc đoạn văn sau và trả lời các câu hỏi bên dưới." }
        ],
        zh: [
            { id: "zf_xiaobei", label: "Cô giáo giọng Bắc Kinh chuẩn", sample: "你好！请听录音，选择正确的答案。" },
            { id: "zm_yunjian", label: "Thầy giáo giọng Phổ thông chuẩn", sample: "千里之行，始于足下。我们一起学习汉语吧。" }
        ]
    };

    const SPEED_PRESETS = [
        { value: "0.88", label: "🐢 Chậm rãi — Tiểu học" },
        { value: "0.96", label: "🙂 Tốc độ chuẩn — THCS / THPT / Luyện thi" }
    ];

    function normalizeLang(rawTag) {
        const s = String(rawTag || "en").toLowerCase();
        if (s.startsWith("ja") || s.includes("nhật") || s.includes("日本")) return "ja";
        if (s.startsWith("ko") || s.includes("hàn") || s.includes("한국")) return "ko";
        if (s.startsWith("vi") || s.includes("việt")) return "vi";
        if (s.startsWith("zh") || s.startsWith("cmn") || s.includes("trung") || s.includes("中文")) return "zh";
        return "en";
    }

    if (typeof window === "undefined") {
        root.PBTVoiceCore = { normalizeLang, VOICE_CATALOG };
        return;
    }

    let currentLang = "en";
    let currentGrade = 3;
    let activeAudio = null;
    let playToken = 0;
    let stopBtn = null;
    const urlMemoryCache = new Map();

    const store = {
        getVoice(lang) {
            const lg = normalizeLang(lang || currentLang);
            if (lg === "en") return "en_female_warm";
            const saved = localStorage.getItem(`pbt_tts_voice_${lg}`);
            const list = VOICE_CATALOG[lg] || VOICE_CATALOG.en;
            return (saved && list.some(v => v.id === saved)) ? saved : list[0].id;
        },
        setVoice(lang, voiceId) {
            localStorage.setItem(`pbt_tts_voice_${normalizeLang(lang || currentLang)}`, voiceId);
        },
        getSpeed(gradeOverride) {
            const g = Number(gradeOverride || currentGrade || 3);
            return g <= 5 ? 0.88 : 0.96;
        },
        setSpeed(val) {
            localStorage.setItem("pbt_tts_playback_rate", String(val));
        },
        getPlaybackRate() {
            const saved = parseFloat(localStorage.getItem("pbt_tts_playback_rate") || "1.0");
            return (saved === 0.85 || saved === 1.0) ? saved : 1.0;
        },
        setPlaybackRate(val) {
            const r = parseFloat(val);
            const safe = (r === 0.85 || r === 1.0) ? r : 1.0;
            localStorage.setItem("pbt_tts_playback_rate", safe.toFixed(2));
            if (activeAudio) activeAudio.playbackRate = safe;
        }
    };

    function toast(msg) {
        let t = document.getElementById("vc-toast");
        if (!t) {
            t = document.createElement("div");
            t.id = "vc-toast";
            t.className = "vc-toast no-print d-print-none";
            t.setAttribute("role", "status");
            document.body.appendChild(t);
        }
        t.textContent = msg;
        t.hidden = false;
        clearTimeout(t._h);
        t._h = setTimeout(() => { t.hidden = true; }, 4500);
    }

    function setSpeakingState(on, statusLabel) {
        if (!stopBtn) {
            stopBtn = document.createElement("button");
            stopBtn.type = "button";
            stopBtn.className = "vc-stop no-print d-print-none";
            stopBtn.textContent = "⏹ Dừng đọc";
            stopBtn.addEventListener("click", stop);
            document.body.appendChild(stopBtn);
        }
        stopBtn.hidden = !on;
        document.querySelectorAll("[data-tts-preview-btn]").forEach(btn => {
            btn.disabled = Boolean(on && statusLabel === "loading");
            const lbl = btn.querySelector("[data-tts-preview-label]");
            if (lbl) lbl.textContent = on ? (statusLabel === "loading" ? "Đang tạo giọng..." : "Đang phát...") : "Nghe thử giọng";
        });
    }

    function stop() {
        playToken++;
        if (activeAudio) {
            try { activeAudio.pause(); activeAudio.currentTime = 0; } catch (e) { }
            activeAudio = null;
        }
        if ("speechSynthesis" in window) {
            try { window.speechSynthesis.cancel(); } catch (e) { }
        }
        setSpeakingState(false);
    }

    async function requestSynthesizedUrl(text, opts = {}) {
        const lang = normalizeLang(opts.language || currentLang);
        const voiceId = lang === "en" ? "en_female_warm" : (opts.voice_id || store.getVoice(lang));
        const grade = Number(opts.grade || currentGrade || 3);
        const speed = Number(opts.speed || store.getSpeed(grade));
        const cacheKey = `${text.trim()}|${lang}|${voiceId}|${speed.toFixed(2)}|${grade}`;
        if (urlMemoryCache.has(cacheKey)) return urlMemoryCache.get(cacheKey);
        const resp = await fetch("/api/tts/generate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text: text.trim(), language: lang, voice_id: voiceId, grade, speed })
        });
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        const data = await resp.json();
        if (data && data.audio_url) {
            urlMemoryCache.set(cacheKey, data.audio_url);
            return data.audio_url;
        }
        throw new Error("Missing audio_url");
    }

    function playSingleAudioUrl(url, token) {
        return new Promise((resolve, reject) => {
            if (token !== playToken) { resolve(); return; }
            const audio = new Audio(url);
            audio.playbackRate = store.getPlaybackRate();
            activeAudio = audio;
            setSpeakingState(true, "playing");
            audio.onended = () => { activeAudio = null; resolve(); };
            audio.onerror = (err) => { activeAudio = null; reject(err); };
            const p = audio.play();
            if (p && typeof p.catch === "function") p.catch(reject);
        });
    }
    async function speak(textOrList, gapMs = 550, opts = {}) {
        const list = (Array.isArray(textOrList) ? textOrList : [textOrList])
            .map(x => String(x || "").trim()).filter(Boolean);
        if (!list.length) return;
        stop();
        const myToken = playToken;
        setSpeakingState(true, "loading");
        try {
            for (let i = 0; i < list.length; i++) {
                if (myToken !== playToken) break;
                const url = await requestSynthesizedUrl(list[i], opts);
                if (myToken !== playToken) break;
                await playSingleAudioUrl(url, myToken);
                if (i < list.length - 1 && myToken === playToken) {
                    await new Promise(r => setTimeout(r, gapMs));
                }
            }
        } catch (err) {
            if ("speechSynthesis" in window && list.length) {
                try {
                    window.speechSynthesis.cancel();
                    const u = new SpeechSynthesisUtterance(list.join(". "));
                    u.lang = currentLang === "vi" ? "vi-VN" : (currentLang === "ja" ? "ja-JP" : (currentLang === "ko" ? "ko-KR" : (currentLang === "zh" ? "zh-CN" : "en-US")));
                    u.rate = Number(opts.speed || store.getSpeed() || 0.92);
                    window.speechSynthesis.speak(u);
                } catch (_e) {
                    toast("Không thể phát âm thanh từ máy chủ, vui lòng thử lại.");
                }
            } else {
                toast("Không thể phát âm thanh từ máy chủ, vui lòng thử lại.");
            }
        } finally {
            if (myToken === playToken) setSpeakingState(false);
        }
    }

    function previewVoice(customLang, customVoiceId, customSpeed) {
        const lg = normalizeLang(customLang || currentLang);
        const vid = customVoiceId || store.getVoice(lg);
        const spd = customSpeed || store.getSpeed();
        const allVoices = Object.values(VOICE_CATALOG).flat();
        const found = allVoices.find(v => v.id === vid) || (VOICE_CATALOG[lg] || VOICE_CATALOG.en)[0];
        const sampleLang = vid.startsWith("vi_") ? "vi" : lg;
        return speak(found.sample, 400, { language: sampleLang, voice_id: vid, speed: spd });
    }

    function syncSidebarVoiceControls() {
        const selSpeed = document.getElementById("sel-tts-speed");
        if (selSpeed) selSpeed.value = store.getPlaybackRate().toFixed(2);
    }

    function mountSettings(el) {
        if (!el) return;
        const curRate = store.getPlaybackRate().toFixed(2);
        const ratePresets = [
            { value: "1.00", label: "🙂 Chuẩn (1.0x)" },
            { value: "0.85", label: "🐢 Chậm rãi (0.85x)" }
        ];
        el.innerHTML = `
            <div class="vc-row">
                <span class="small fw-bold me-1">🎧 Giọng đọc chuẩn bản xứ (đã tạo sẵn)</span>
                <button type="button" class="vc-try" data-tts-preview-btn>▶ <span data-tts-preview-label>Nghe thử giọng</span></button>
            </div>
            <div class="vc-row mb-0">
                <label class="small fw-bold me-1">Tốc độ phát:</label>
                ${ratePresets.map(s => `<button type="button" class="vc-rate${curRate === s.value ? " is-on" : ""}" data-spd="${s.value}">${s.label}</button>`).join("")}
            </div>`;
        el.querySelectorAll(".vc-rate").forEach(btn => btn.addEventListener("click", () => {
            store.setPlaybackRate(btn.dataset.spd);
            syncSidebarVoiceControls();
            mountSettings(el);
        }));
        el.querySelector("[data-tts-preview-btn]")?.addEventListener("click", () => {
            previewVoice("en", "en_female_warm", store.getSpeed());
        });
    }

    root.PBTVoice = {
        init(baseTag, gradeVal) {
            currentLang = normalizeLang(baseTag);
            if (gradeVal !== undefined && gradeVal !== null && String(gradeVal).trim() !== "") {
                const g = parseInt(String(gradeVal), 10);
                if (!isNaN(g)) currentGrade = g;
            }
            if (!SUPPORTED_LANGS.includes(currentLang)) currentLang = "en";
            syncSidebarVoiceControls();
        },
        speak, stop, previewVoice, mountSettings,
        setVoice(vId) { store.setVoice(currentLang, vId); },
        setSpeed(spd) { store.setPlaybackRate(spd); },
        setPlaybackRate(r) { store.setPlaybackRate(r); },
        getVoice() { return store.getVoice(currentLang); },
        getSpeed() { return store.getSpeed(); },
        syncSidebarVoiceControls
    };
    root.speakWord = function (text) {
        const lg = root.SPEECH_LANG || root.CURRENT_LANG || "en-US";
        root.PBTVoice.init(lg, root.CURRENT_GRADE);
        return root.PBTVoice.speak(text);
    };
    root.speakText = root.speakWord;
})(typeof window !== "undefined" ? window : globalThis);
