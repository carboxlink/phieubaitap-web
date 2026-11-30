(function (root) {
    let timer = null;
    let version = 0;

    function cancel() {
        version++;
        clearTimeout(timer);
        timer = null;
    }

    function prepare(text, options = {}) {
        const clean = String(text || "").trim();
        if (!clean || !root.PBTVoice) return;
        cancel();
        const requestVersion = version;
        const payload = {
            text: clean,
            language: options.language || "en",
            voice_id: root.PBTVoice.getVoice(),
            grade: Number(options.grade || 3),
            speed: Number(root.PBTVoice.getSpeed())
        };
        timer = setTimeout(async () => {
            timer = null;
            if (requestVersion !== version || document.visibilityState !== "visible") return;
            try {
                const response = await fetch("/api/tts/generate", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(payload)
                });
                if (!response.ok) throw new Error(`HTTP ${response.status}`);
                const result = await response.json();
                if (!result || !result.audio_url) throw new Error("Missing audio_url");
            } catch (err) {
                console.warn("TTS priority pre-render failed", err);
            }
        }, 1500);
    }

    document.addEventListener("click", event => {
        if (event.target.closest(".btn-speak-inline, .qr-word, .qr-mini, [onclick*='speak'], .vc-try, .vc-rate")) cancel();
    }, true);
    document.addEventListener("change", event => {
        if (event.target.matches(".vc-voice-select, #sel-lang, #sel-grade")) cancel();
    }, true);
    root.PBTVoicePrefetch = { prepare, cancel };
})(window);
