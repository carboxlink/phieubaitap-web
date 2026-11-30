/* ==========================================================================
   PHIEUBAITAP.NET — MULTI-LAYERED ANTI-COPY, PRINT TOKEN & WATERMARK GUARD
   - Không cần bước build NPM; tương thích 100% FastAPI + Jinja2 + Paper-CSS.
   - Cho phép gõ/chọn/copy bình thường trong <input>, <textarea>, [contenteditable].
   - Tự động mở DevTools Bypass trên localhost / 127.0.0.1 / ?debug_guard=off / Admin.
   ========================================================================== */
(function () {
    "use strict";

    const CLIPBOARD_NOTICE =
        "Nội dung bài tập thuộc bản quyền PhieuBaiTap.net. Vui lòng truy cập https://phieubaitap.net để tạo và tải đề chuẩn A4 miễn phí.";
    const PRINT_WARNING_TEXT =
        "Tài liệu thuộc bản quyền của PhieuBaiTap.net. Vui lòng sử dụng nút 'In Đề / Tải PDF' chính thức trên giao diện để xuất bản in chuẩn A4!";
    const INTERACTIVE_SEL =
        'input, textarea, select, option, [contenteditable="true"], .student-ans-input, .allow-user-select';

    const cfg = Object.assign({
        is_dev: false, is_admin: false, is_vip: false, allow_print: true,
        allow_direct_print: false, wm_enabled: true, wm_text: "PhieuBaiTap.net",
        user_watermark: "", session_tag: "A4",
    }, window.__PBT_SECURITY_CONFIG__ || {});

    const urlParams = new URLSearchParams(window.location.search || "");
    const debugGuardOff = urlParams.get("debug_guard") === "off";
    const host = (window.location.hostname || "").toLowerCase();
    const isLocalHost = host === "localhost" || host === "127.0.0.1";
    const isDevtoolsBypass = Boolean(debugGuardOff || isLocalHost || cfg.is_admin || cfg.is_dev);
    const hasStandingPrintToken = Boolean(debugGuardOff || cfg.allow_direct_print || cfg.is_admin);

    let __wmDataUrl = "";
    let __wmPatching = false;
    let __printRevokeTimer = null;

    function formatTodayVN() {
        const d = new Date();
        return `${String(d.getDate()).padStart(2, "0")}/${String(d.getMonth() + 1).padStart(2, "0")}/${d.getFullYear()}`;
    }

    function isInteractiveTarget(el) {
        if (!el) return false;
        const node = el.nodeType === 3 ? el.parentElement : el;
        if (node && typeof node.closest === "function" && node.closest(INTERACTIVE_SEL)) return true;
        const active = document.activeElement;
        if (active && active !== document.body && typeof active.matches === "function" && active.matches(INTERACTIVE_SEL)) {
            return Boolean(!node || active.contains(node) || node === active);
        }
        return false;
    }

    function initDevtoolsProtection() {
        if (isDevtoolsBypass) return;
        const s = document.createElement("script");
        s.src = "https://cdn.jsdelivr.net/npm/disable-devtool@latest";
        s.async = true;
        s.onload = function () {
            if (typeof window.DisableDevtool === "function") {
                try { window.DisableDevtool({ clearLog: false, disableSelect: false, disableCopy: false, disableCut: false, disableMenu: false }); } catch (_err) { }
            }
        };
        document.head.appendChild(s);
    }

    function attachDomGuards() {
        document.addEventListener("contextmenu", function (e) {
            if (!debugGuardOff && !isInteractiveTarget(e.target)) e.preventDefault();
        }, true);
        document.addEventListener("dragstart", function (e) {
            if (!debugGuardOff && !isInteractiveTarget(e.target)) e.preventDefault();
        }, true);
        function handleCopyOrCut(e) {
            if (debugGuardOff || isInteractiveTarget(e.target)) return;
            e.preventDefault();
            if (e.clipboardData && typeof e.clipboardData.setData === "function") {
                e.clipboardData.setData("text/plain", CLIPBOARD_NOTICE);
            }
        }
        document.addEventListener("copy", handleCopyOrCut, true);
        document.addEventListener("cut", handleCopyOrCut, true);
        document.addEventListener("keydown", function (e) {
            if (debugGuardOff) return;
            const key = (e.key || "").toLowerCase();
            const ctrlOrCmd = Boolean(e.ctrlKey || e.metaKey);
            if (!isDevtoolsBypass && (e.key === "F12" || (ctrlOrCmd && e.shiftKey && (key === "i" || key === "j" || key === "c")))) {
                e.preventDefault(); e.stopPropagation(); return;
            }
            if (ctrlOrCmd && !e.shiftKey && (key === "u" || key === "s")) {
                e.preventDefault(); e.stopPropagation(); return;
            }
            if (ctrlOrCmd && key === "p") {
                e.preventDefault(); e.stopPropagation();
                if (typeof window.triggerSmartPrint === "function") window.triggerSmartPrint(Boolean(window.__IS_VIP_USER));
                else authorizeAndPrint();
            }
        }, true);
    }

    function ensurePrintWarningBanner() {
        if (!document.body || document.querySelector(".unauthorized-print-warning")) return;
        const box = document.createElement("div");
        box.className = "unauthorized-print-warning";
        box.setAttribute("aria-hidden", "true");
        box.innerHTML = '<h2>🔒 BẢN IN CHƯA ĐƯỢC CẤP PHÉP</h2><p>' + PRINT_WARNING_TEXT + '</p>' +
            '<small>🌐 https://phieubaitap.net — Hệ thống tạo Phiếu Bài Tập &amp; Đề Thi chuẩn A4</small>';
        document.body.appendChild(box);
    }

    function isOutputContext() {
        return Boolean(document.body && (
            document.body.classList.contains("is-printing-now") ||
            document.body.classList.contains("is-exporting-pdf")
        ));
    }

    function authorizePrint() {
        if (!document.body) return;
        clearTimeout(__printRevokeTimer);
        document.body.classList.add("authorized-print", "is-printing-now");
        syncSheetWatermarks(true);
    }

    function revokePrint() {
        if (!document.body) return;
        document.body.classList.remove("is-printing-now");
        if (!hasStandingPrintToken) document.body.classList.remove("authorized-print");
        syncSheetWatermarks(true);
    }

    function authorizeAndPrint() {
        authorizePrint();
        setTimeout(function () { window.print(); }, 40);
    }

    window.addEventListener("beforeprint", function () {
        if (document.body) document.body.classList.add("is-printing-now");
        syncSheetWatermarks(true);
    });
    window.addEventListener("afterprint", function () {
        clearTimeout(__printRevokeTimer);
        revokePrint();
    });

    // ---------- 4. ANTI-TAMPER CANVAS WATERMARK + MUTATION OBSERVER ----------
    function isWatermarkActive() {
        const isOutput = isOutputContext();
        if (cfg.is_vip) {
            const liveCfg = window.__WM_CONFIG || {};
            if ((document.body && document.body.classList.contains("wm-disabled")) || cfg.wm_enabled === false || liveCfg.enabled === false) {
                return false;
            }
            return true;
        }
        if (isOutput) return true;
        const fp = window.__FREE_WM_PREVIEW || {};
        const rawTxt = String(fp.text || "").trim();
        const hasPreview = fp.enabled === false ||
            (rawTxt && rawTxt.toLowerCase() !== "phieubaitap.net") ||
            (fp.style && fp.style !== "diagonal") ||
            (fp.opacity && Math.abs(parseFloat(fp.opacity) - 0.08) > 0.005);
        return !hasPreview;
    }

    function buildCanvasTileUrl() {
        const liveCfg = window.__WM_CONFIG || {};
        const isOutput = isOutputContext();
        const line1 = !cfg.is_vip
            ? "PhieuBaiTap.net"
            : String(liveCfg.text || cfg.wm_text || "PhieuBaiTap.net").trim().slice(0, 48);
        const line2 = !cfg.is_vip
            ? (isOutput ? "Hệ thống tạo phiếu bài tập tự động chuẩn A4" : "👑 Dùng thử VIP ở cột trái · Mở VIP để xóa logo khi In")
            : String(cfg.user_watermark || liveCfg.subtext || `${formatTodayVN()} · Mã phiên ${cfg.session_tag || "A4"}`).trim().slice(0, 64);

        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        const w = 360, h = 210;
        const canvas = document.createElement("canvas");
        canvas.width = w * dpr;
        canvas.height = h * dpr;
        const ctx = canvas.getContext("2d");
        if (!ctx) return "";

        ctx.scale(dpr, dpr);
        ctx.clearRect(0, 0, w, h);
        ctx.save();
        ctx.translate(w / 2, h / 2);
        ctx.rotate((-25 * Math.PI) / 180);
        ctx.globalAlpha = 0.055;
        ctx.fillStyle = "#0f172a";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.font = "800 20px 'Plus Jakarta Sans', 'Lexend', Arial, sans-serif";
        ctx.fillText(line1, 0, -10);
        if (line2) {
            ctx.fillStyle = (!cfg.is_vip && !isOutput) ? "#b45309" : "#0f172a";
            ctx.font = "700 11.5px 'Plus Jakarta Sans', 'Lexend', Arial, sans-serif";
            ctx.fillText(line2, 0, 12);
        }
        ctx.restore();
        return canvas.toDataURL("image/png");
    }

    function applyGuardStyles(overlay, dataUrl) {
        overlay.setAttribute("aria-hidden", "true");
        overlay.setAttribute("contenteditable", "false");
        overlay.style.cssText =
            "position:absolute!important;inset:0!important;width:100%!important;height:100%!important;" +
            "pointer-events:none!important;user-select:none!important;z-index:2!important;display:block!important;" +
            "visibility:visible!important;opacity:1!important;background-repeat:repeat!important;" +
            "background-size:360px 210px!important;-webkit-print-color-adjust:exact!important;print-color-adjust:exact!important;";
        overlay.style.backgroundImage = `url("${dataUrl}")`;
    }

    function syncSheetWatermarks(forceRebuild) {
        if (__wmPatching || !document.body) return;
        __wmPatching = true;
        try {
            const sheets = document.querySelectorAll(".sheet");
            if (!isWatermarkActive()) {
                document.body.classList.remove("pbt-canvas-wm-active");
                sheets.forEach(function (sh) {
                    sh.querySelectorAll(":scope > .pbt-wm-guard").forEach(function (n) { n.remove(); });
                });
                return;
            }
            if (!__wmDataUrl || forceRebuild) __wmDataUrl = buildCanvasTileUrl();
            if (!__wmDataUrl) return;
            document.body.classList.add("pbt-canvas-wm-active");

            sheets.forEach(function (sheet) {
                let guard = sheet.querySelector(":scope > .pbt-wm-guard");
                if (!guard) {
                    guard = document.createElement("div");
                    guard.className = "pbt-wm-guard";
                    sheet.insertBefore(guard, sheet.firstChild);
                }
                const bg = guard.style.backgroundImage || "";
                const cs = window.getComputedStyle(guard);
                if (forceRebuild || !bg.includes("data:image/png") || cs.display === "none" || cs.visibility === "hidden" || parseFloat(cs.opacity || "1") < 0.9) {
                    applyGuardStyles(guard, __wmDataUrl);
                }
            });
        } finally {
            __wmPatching = false;
        }
    }

    function startWatermarkObserver() {
        if (typeof MutationObserver === "undefined" || !document.body) return;
        let rafPending = false;
        const observer = new MutationObserver(function (mutations) {
            if (__wmPatching || rafPending) return;
            const relevant = mutations.some(function (m) {
                if (m.type === "attributes") {
                    return m.target && m.target.classList && (m.target.classList.contains("pbt-wm-guard") || m.target === document.body);
                }
                return m.type === "childList";
            });
            if (!relevant) return;
            rafPending = true;
            requestAnimationFrame(function () {
                rafPending = false;
                syncSheetWatermarks(false);
            });
        });
        observer.observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ["style", "class", "hidden"] });
    }

    function boot() {
        ensurePrintWarningBanner();
        if (hasStandingPrintToken && document.body) document.body.classList.add("authorized-print");
        syncSheetWatermarks(true);
        startWatermarkObserver();
    }

    initDevtoolsProtection();
    attachDomGuards();
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
    else boot();

    window.PBTGuard = {
        isDevtoolsBypass: isDevtoolsBypass,
        authorizePrint: authorizePrint,
        revokePrint: revokePrint,
        authorizeAndPrint: authorizeAndPrint,
        refreshWatermark: function () { syncSheetWatermarks(true); },
    };
})();
