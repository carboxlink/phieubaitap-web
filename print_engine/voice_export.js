(function () {
    "function" !== typeof window && (window = globalThis);

    function cleanName(value) {
        return String(value || "PhieuBaiTap")
            .normalize("NFKD")
            .replace(/[^\w\s.-]/g, "")
            .replace(/\s+/g, "_")
            .replace(/_{2,}/g, "_")
            .slice(0, 80) || "PhieuBaiTap";
    }

    function collectTexts() {
        const result = [];
        const seen = new Set();
        document.querySelectorAll("[data-text]").forEach((el, index) => {
            const text = String(el.dataset.text || "").trim();
            if (!text || seen.has(text)) return;
            seen.add(text);
            result.push({ index: index + 1, text });
        });
        return result;
    }

    function toast(title, message, isError = false) {
        let box = document.getElementById("pbt-audio-export-toast");
        if (!box) {
            box = document.createElement("div");
            box.id = "pbt-audio-export-toast";
            box.style.cssText = "position:fixed;z-index:10000;right:20px;bottom:20px;width:min(420px,calc(100vw - 40px));padding:16px;border-radius:12px;box-shadow:0 12px 36px rgba(15,23,42,.24);background:#fff;border-left:5px solid #2563eb;color:#0f172a;font-weight:700;";
            document.body.appendChild(box);
        }
        box.style.borderLeftColor = isError ? "#dc2626" : "#16a34a";
        box.innerHTML = `<div>${title}</div><div style="font-size:13px;font-weight:600;margin-top:6px;color:#475569">${message}</div>`;
    }

    async function downloadWithAnchor(url, filename) {
        const link = document.createElement("a");
        link.href = url;
        link.download = filename;
        document.body.appendChild(link);
        link.click();
        link.remove();
    }

    async function prepare() {
        if (!window.PBTVoice) return toast("Chưa sẵn sàng", "Giọng đọc chưa được khởi tạo.", true);
        const items = collectTexts();
        if (!items.length) return toast("Chưa tìm thấy âm thanh", "Đề hiện tại không có nội dung giọng đọc.", true);

        const title = cleanName(document.querySelector(".sheet .ws-title")?.textContent);
        let directory = null;
        if ("showDirectoryPicker" in window) {
            try {
                directory = await window.showDirectoryPicker({ mode: "readwrite" });
            } catch (error) {
                if (error?.name === "AbortError") return;
            }
        }

        toast("Đang tạo voice", `Máy đang tạo ${items.length} file âm thanh MP3. Khi hoàn tất, engine giọng đọc sẽ được giải phóng khỏi RAM để máy không tải tài nguyên.`);

        let saved = 0;
        try {
            for (let i = 0; i < items.length; i++) {
                const item = items[i];
                const lang = PBTVoice.getVoice().startsWith("vi_") ? "vi" : (rootLanguage() || "en");
                const data = await synthesize(item.text, lang);
                const response = await fetch(data.audio_url);
                const blob = await response.blob();
                const filename = `${String(i + 1).padStart(3, "0")}_${cleanName(item.text).slice(0, 45)}.mp3`;
                if (directory) {
                    const handle = await directory.getFileHandle(filename, { create: true });
                    const writable = await handle.createWritable();
                    await writable.write(blob);
                    await writable.close();
                } else {
                    const objectUrl = URL.createObjectURL(blob);
                    await downloadWithAnchor(objectUrl, `${title}_${filename}`);
                    setTimeout(() => URL.revokeObjectURL(objectUrl), 1500);
                    await new Promise(resolve => setTimeout(resolve, 180));
                }
                saved++;
            }
            await fetch("/api/tts/release", { method: "POST" });
            toast("Tạo voice hoàn tất", `${saved}/${items.length} file MP3 đã được lưu. Máy đã giải phóng engine giọng đọc khỏi RAM; bạn có thể yên tâm tiếp tục sử dụng.`);
        } catch (error) {
            await fetch("/api/tts/release", { method: "POST" }).catch(() => {});
            toast("Chưa thể lưu đủ voice", "Đã dừng an toàn và giải phóng tài nguyên máy. Vui lòng thử lại.", true);
        }
    }

    function rootLanguage() {
        const lang = window.SPEECH_LANG || window.CURRENT_LANG || "en-US";
        if (/vi|việt/i.test(lang)) return "vi";
        if (/ja|nhật/i.test(lang)) return "ja";
        if (/ko|hàn/i.test(lang)) return "ko";
        if (/zh|trung/i.test(lang)) return "zh";
        return "en";
    }

    async function synthesize(text, lang) {
        const voiceId = PBTVoice.getVoice();
        const response = await fetch("/api/tts/generate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                text,
                language: lang,
                voice_id: voiceId,
                grade: Number(window.CURRENT_GRADE || 3),
                speed: PBTVoice.getSpeed()
            })
        });
        if (!response.ok) throw new Error(`TTS HTTP ${response.status}`);
        return await response.json();
    }

    window.PBTVoiceExport = { prepare, collectTexts };
})();
