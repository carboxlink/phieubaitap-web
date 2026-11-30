function switchExamCode(codeLetter) {
    if (typeof unpaginateExamSheets === "function") unpaginateExamSheets();
    const codeLabel = (typeof window.examCodeLabel === "string") ? window.examCodeLabel : "MÃ ĐỀ: ";
    const examBadge = document.getElementById("exam-code-label");
    const akBadge = document.getElementById("ak-code-label");
    if (examBadge) examBadge.innerText = codeLabel + codeLetter;
    if (akBadge) akBadge.innerText = "MÃ ĐỀ: " + codeLetter;
    const containers = [
        { listId: "match-mcq-container", akId: "" },
        { listId: "mcq-container", akId: "ak-mcq-list" },
        { listId: "fill-container", akId: "ak-fill-list" },
        { listId: "scramble-container", akId: "ak-scramble-list" }
    ];
    containers.forEach(group => {
        const container = document.getElementById(group.listId);
        if (!container) return;
        const items = Array.from(container.children);
        items.sort((a, b) => {
            const idA = parseInt(a.getAttribute("data-orig-id") || "0", 10);
            const idB = parseInt(b.getAttribute("data-orig-id") || "0", 10);
            if (codeLetter === "A") return idA - idB;
            if (codeLetter === "B") return idB - idA;
            return (idA % 2) - (idB % 2) || idA - idB;
        });
        const akAnswers = [];
        items.forEach((item, index) => {
            const numSpan = item.querySelector(".q-num");
            if (numSpan) numSpan.innerText = (index + 1) + ". ";
            container.appendChild(item);
            akAnswers.push((index + 1) + ": " + item.getAttribute("data-ans"));
        });
        const akBox = group.akId ? document.getElementById(group.akId) : null;
        if (akBox) akBox.innerText = akAnswers.join("  |  ");
    });
}
function toggleWordBank(checked) { document.body.classList.toggle("hide-wordbank", !checked); if (typeof scheduleFit === "function") scheduleFit(40); }
function toggleFirstLetterHint(checked) { document.body.classList.toggle("show-first-letter", checked); if (typeof scheduleFit === "function") scheduleFit(40); }
function toggleAnswerKey(checked) {
    document.body.classList.toggle("hide-answer-key", !checked);
    document.querySelectorAll(".ak-cont-sheet").forEach(el => { el.style.display = checked ? "" : "none"; });
    if (typeof syncLastVisibleSheet === "function") syncLastVisibleSheet();
}
function toggleEcoPrint(checked) { document.body.classList.toggle("eco-print-mode", checked); }

/* ==========================================================================
   HÌNH CHÌM A4 THÔNG MINH: THỬ VIP TRÊN MÀN HÌNH — KHÔI PHỤC FREE KHI IN/PDF
   ========================================================================== */
const FREE_WM_FALLBACK = Object.freeze({
    isVip: false,
    isPreviewVip: false,
    enabled: true,
    text: "PhieuBaiTap.net",
    subtext: "Hệ thống tạo phiếu bài tập tự động chuẩn A4",
    parallelVip: "👑 Bấm thử cột trái để xem Đề Trắng Sạch 100% hoặc Đóng dấu Tên Trường VIP",
    opacity: 0.08,
    style: "diagonal"
});

let __wmRestoring = false;
let __wmObserver = null;

function _wmEsc(str) {
    return String(str || "").replace(/[&<>"']/g, ch => (
        { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]
    ));
}

function _isPrintOrPdfContext(forPrint) {
    if (forPrint) return true;
    if (!document.body) return false;
    return document.body.classList.contains("is-exporting-pdf")
        || document.body.classList.contains("is-printing-now");
}

function getFreeVipPreviewSummary() {
    const p = window.__FREE_WM_PREVIEW || {};
    const rawTxt = String(p.text || "").trim();
    const hasCustomText = Boolean(rawTxt && rawTxt.toLowerCase() !== "phieubaitap.net");
    if (p.enabled === false) {
        return { isCustom: true, screenLabel: "✨ Tắt sạch 100% hình chìm (Đề trắng tinh không logo)" };
    }
    if (hasCustomText) {
        return { isCustom: true, screenLabel: `🏫 Đóng dấu riêng: "${rawTxt.slice(0, 48)}"` };
    }
    if (p.style === "tiled") {
        return { isCustom: true, screenLabel: "🛡️ Lưới 15 ô chống sao chép VIP" };
    }
    if (p.style === "footer_brand") {
        return { isCustom: true, screenLabel: "📌 Khung thương hiệu cuối trang VIP" };
    }
    if (p.opacity && Math.abs(parseFloat(p.opacity) - 0.08) > 0.005) {
        return { isCustom: true, screenLabel: `🎨 Độ mờ tùy chỉnh VIP (${Math.round(parseFloat(p.opacity) * 100)}%)` };
    }
    return { isCustom: false, screenLabel: "✨ Tắt sạch logo hoặc Đóng dấu Tên Trường/GV riêng" };
}

function getActiveWatermarkConfig(forPrint) {
    const isOutput = _isPrintOrPdfContext(forPrint);
    if (!window.__IS_VIP_USER) {
        if (isOutput) return { ...FREE_WM_FALLBACK, parallelVip: "", isPreviewVip: false };
        const p = window.__FREE_WM_PREVIEW || {};
        const op = Math.min(0.20, Math.max(0.04, parseFloat(p.opacity) || 0.08));
        const st = ["diagonal", "tiled", "footer_brand"].includes(p.style) ? p.style : "diagonal";
        const rawTxt = String(p.text || "").trim();
        const hasCustomText = Boolean(rawTxt && rawTxt.toLowerCase() !== "phieubaitap.net");
        const hasCustomOpt = hasCustomText || st !== "diagonal" || Math.abs(op - 0.08) > 0.005;
        if (p.enabled === false) {
            return {
                isVip: false,
                isPreviewVip: true,
                enabled: false,
                text: "",
                subtext: "",
                parallelVip: "",
                opacity: 0,
                style: "diagonal"
            };
        }
        if (hasCustomOpt) {
            const customBrand = hasCustomText ? rawTxt.slice(0, 90) : "TRƯỜNG THCS NGUYỄN DU — CÔ LAN";
            return {
                isVip: false,
                isPreviewVip: true,
                enabled: true,
                text: customBrand,
                subtext: "✨ Bản xem thử VIP trên màn hình (Khi In / Xuất PDF sẽ về dấu PhieuBaiTap.net)",
                parallelVip: "",
                opacity: Math.round(op * 100) / 100,
                style: st
            };
        }
        return { ...FREE_WM_FALLBACK };
    }
    const raw = window.__WM_CONFIG || {};
    const op = Math.min(0.20, Math.max(0.04, parseFloat(raw.opacity) || 0.08));
    const st = ["diagonal", "tiled", "footer_brand"].includes(raw.style) ? raw.style : "diagonal";
    const txt = String(raw.text || "").trim() || "PhieuBaiTap.net";
    return {
        isVip: true,
        isPreviewVip: false,
        enabled: raw.enabled !== false,
        text: txt.slice(0, 120),
        subtext: "",
        parallelVip: "",
        opacity: Math.round(op * 100) / 100,
        style: st
    };
}

function buildWatermarkInnerHtml(cfg) {
    const safeText = _wmEsc(cfg.text || "PhieuBaiTap.net");
    const vipLine = cfg.parallelVip ? _wmEsc(cfg.parallelVip) : "";
    if (cfg.style === "tiled") {
        const cells = Array.from({ length: 15 }, () => `<span class="wm-tile-item">${safeText}</span>`).join("");
        return `<div class="wm-tiled-grid">${cells}</div>`;
    }
    if (cfg.style === "footer_brand") {
        return `<div class="wm-footer-pill">${safeText}</div>`;
    }
    const subHtml = cfg.subtext ? `<span class="wm-diagonal-sub">${_wmEsc(cfg.subtext)}</span>` : "";
    const vipHtml = vipLine ? `<div class="no-print d-print-none"><span class="wm-diagonal-vip-parallel">${vipLine}</span></div>` : "";
    return `<div class="wm-diagonal-wrap"><div class="wm-diagonal-main">${safeText}</div>${subHtml}${vipHtml}</div>`;
}

function syncSheetWatermark(sheet, cfg) {
    if (!sheet) return;
    let layer = sheet.querySelector(":scope > .a4-watermark-layer");
    if (!layer) {
        layer = document.createElement("div");
        layer.className = "a4-watermark-layer";
        layer.setAttribute("aria-hidden", "true");
        layer.setAttribute("contenteditable", "false");
        sheet.insertBefore(layer, sheet.firstChild);
    }
    if (!cfg.enabled && (cfg.isVip || cfg.isPreviewVip)) {
        layer.classList.add("is-wm-off");
        layer.removeAttribute("data-wm-style");
        layer.innerHTML = "";
        return;
    }
    layer.classList.remove("is-wm-off");
    layer.dataset.wmStyle = cfg.style || "diagonal";
    layer.style.removeProperty("display");
    layer.style.removeProperty("visibility");
    layer.style.removeProperty("opacity");
    layer.style.setProperty("--wm-opacity", String(cfg.opacity || 0.08));
    layer.innerHTML = buildWatermarkInnerHtml(cfg);
}

function syncAllWatermarks(overrideCfg) {
    if (overrideCfg && typeof overrideCfg === "object") {
        if (window.__IS_VIP_USER) {
            window.__WM_CONFIG = { ...(window.__WM_CONFIG || {}), ...overrideCfg, isVip: true };
        } else {
            window.__FREE_WM_PREVIEW = { ...(window.__FREE_WM_PREVIEW || {}), ...overrideCfg };
        }
    }
    const cfg = getActiveWatermarkConfig(false);
    document.body.classList.toggle("wm-disabled", Boolean(!cfg.enabled && (cfg.isVip || cfg.isPreviewVip)));
    document.body.classList.toggle("free-vip-preview-active", Boolean(!cfg.isVip && cfg.isPreviewVip));
    __wmRestoring = true;
    try {
        document.querySelectorAll("#a4-sheets-wrapper > .sheet").forEach(sh => syncSheetWatermark(sh, cfg));
        if (window.PBTGuard && typeof window.PBTGuard.refreshWatermark === "function") {
            window.PBTGuard.refreshWatermark();
        }
    } finally {
        setTimeout(() => { __wmRestoring = false; }, 0);
    }
}

function ensureFreeWatermarkIntegrity(forPrint) {
    if (window.__IS_VIP_USER) {
        syncAllWatermarks();
        return;
    }
    const isOutput = _isPrintOrPdfContext(forPrint);
    if (isOutput && document.body) {
        document.body.classList.remove("wm-disabled", "free-vip-preview-active");
    }
    const targetCfg = getActiveWatermarkConfig(isOutput);
    __wmRestoring = true;
    try {
        document.querySelectorAll("#a4-sheets-wrapper > .sheet").forEach(sh => {
            if (!targetCfg.enabled && targetCfg.isPreviewVip && !isOutput) {
                syncSheetWatermark(sh, targetCfg);
                return;
            }
            const layer = sh.querySelector(":scope > .a4-watermark-layer");
            const cs = layer ? getComputedStyle(layer) : null;
            const expectedText = targetCfg.text || "PhieuBaiTap.net";
            const tampered = isOutput
                || !layer
                || layer.classList.contains("is-wm-off")
                || !layer.textContent.includes(expectedText)
                || cs.display === "none"
                || cs.visibility === "hidden"
                || parseFloat(cs.opacity || "1") < 0.5;
            if (tampered) syncSheetWatermark(sh, targetCfg);
        });
    } finally {
        setTimeout(() => { __wmRestoring = false; }, 0);
    }
}

function initWatermarkProtection() {
    syncAllWatermarks();
    window.addEventListener("beforeprint", () => {
        if (document.body) document.body.classList.add("is-printing-now");
        ensureFreeWatermarkIntegrity(true);
    });
    window.addEventListener("afterprint", () => {
        if (document.body) document.body.classList.remove("is-printing-now");
        syncAllWatermarks();
    });
    if (!window.__IS_VIP_USER && typeof MutationObserver !== "undefined") {
        const wrapper = document.getElementById("a4-sheets-wrapper");
        if (wrapper && !__wmObserver) {
            __wmObserver = new MutationObserver(() => {
                if (!__wmRestoring) ensureFreeWatermarkIntegrity(false);
            });
            __wmObserver.observe(wrapper, { childList: true, subtree: true, attributes: true, attributeFilter: ["style", "class", "hidden"] });
        }
    }
}

function openVipWatermarkModal() {
    const el = document.getElementById("modal-vip-watermark");
    if (!el) return;
    if (window.tabler?.bootstrap?.Modal) {
        window.tabler.bootstrap.Modal.getOrCreateInstance(el).show();
    } else if (window.bootstrap?.Modal) {
        window.bootstrap.Modal.getOrCreateInstance(el).show();
    } else {
        el.style.display = "block";
        el.classList.add("show");
        el.removeAttribute("aria-hidden");
    }
}

function closeVipWatermarkModal() {
    const el = document.getElementById("modal-vip-watermark");
    if (!el) return;
    const api = window.tabler?.bootstrap?.Modal || window.bootstrap?.Modal;
    const inst = api ? api.getInstance(el) : null;
    if (inst) { inst.hide(); return; }
    el.classList.remove("show");
    el.style.display = "none";
    el.setAttribute("aria-hidden", "true");
}

window.getFreeVipPreviewSummary = getFreeVipPreviewSummary;
window.addEventListener("DOMContentLoaded", initWatermarkProtection);
