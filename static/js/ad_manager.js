/* SMART AD & MONETIZATION MANAGER (Vanilla JS + Alpine.js + Zero CLS + Print-Safe) */
(function () {
    "use strict";
    let __adSenseScriptPromise = null;
    let __adBlockDetected = null;

    function checkDomBaitBlocked() {
        if (!document.body) return false;
        const bait = document.createElement("div");
        bait.className = "adsbox pub_300x250 ad-banner textads banner-ads";
        bait.setAttribute("aria-hidden", "true");
        bait.style.cssText = "position:fixed;left:-9999px;top:-9999px;width:10px;height:10px;pointer-events:none;";
        bait.innerHTML = "&nbsp;";
        document.body.appendChild(bait);
        const cs = window.getComputedStyle(bait);
        const blocked = (bait.offsetParent === null && cs.position !== "fixed") || bait.offsetHeight === 0 || cs.display === "none" || cs.visibility === "hidden";
        bait.remove();
        return blocked;
    }

    function ensureAdSenseScript(clientId) {
        if (!clientId) return Promise.resolve(false);
        if (__adBlockDetected === true) return Promise.resolve(false);
        if (checkDomBaitBlocked()) {
            __adBlockDetected = true;
            return Promise.resolve(false);
        }
        if (__adSenseScriptPromise) return __adSenseScriptPromise;

        __adSenseScriptPromise = new Promise(resolve => {
            const existing = document.querySelector('script[data-smart-adsense="1"]');
            if (existing && window.adsbygoogle) {
                __adBlockDetected = false;
                resolve(true);
                return;
            }
            const s = document.createElement("script");
            s.async = true;
            s.crossOrigin = "anonymous";
            s.dataset.smartAdsense = "1";
            s.src = "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=" + encodeURIComponent(clientId);
            const failTimer = setTimeout(() => {
                __adBlockDetected = true;
                resolve(false);
            }, 3500);
            s.onload = () => {
                clearTimeout(failTimer);
                __adBlockDetected = false;
                resolve(true);
            };
            s.onerror = () => {
                clearTimeout(failTimer);
                __adBlockDetected = true;
                resolve(false);
            };
            document.head.appendChild(s);
        });
        return __adSenseScriptPromise;
    }

    function createSmartAdComponent(position) {
        return {
            position: position || "sidebar_right",
            state: "loading",
            showFallback: false,
            _activated: false,
            _observer: null,

            init() {
                const el = this.$el;
                if (!el) return;

                const onForce = () => this.activate(el);
                el.addEventListener("smart-ad:force-visible", onForce, { once: true });

                if (!("IntersectionObserver" in window)) {
                    this.activate(el);
                    return;
                }
                const scrollRoot = el.closest(".edtech-sidebar") || null;
                this._observer = new IntersectionObserver(entries => {
                    for (const entry of entries) {
                        if (entry.isIntersecting) {
                            if (this._observer) this._observer.disconnect();
                            this.activate(el);
                            break;
                        }
                    }
                }, { root: scrollRoot, rootMargin: "200px" });
                this._observer.observe(el);
            },

            async activate(el) {
                if (this._activated) return;
                this._activated = true;

                const adsenseEnabled = el?.dataset?.adsenseEnabled === "true";
                const clientId = (el?.dataset?.adsenseClient || "").trim();

                if (!adsenseEnabled || !clientId) {
                    this.showFallback = true;
                    this.state = "fallback_house_ad";
                    return;
                }

                const scriptReady = await ensureAdSenseScript(clientId);
                if (!scriptReady) {
                    this.showFallback = true;
                    this.state = "fallback_house_ad";
                    return;
                }

                this.state = "adsense";
                this.$nextTick(() => {
                    const ins = el.querySelector("ins.adsbygoogle");
                    if (!ins) {
                        this.showFallback = true;
                        this.state = "fallback_house_ad";
                        return;
                    }
                    try {
                        (window.adsbygoogle = window.adsbygoogle || []).push({});
                        setTimeout(() => {
                            if (ins.getAttribute("data-ad-status") === "unfilled") {
                                this.showFallback = true;
                                this.state = "fallback_house_ad";
                            }
                        }, 2200);
                    } catch (_err) {
                        this.showFallback = true;
                        this.state = "fallback_house_ad";
                    }
                });
            }
        };
    }

    let __pendingActionType = "print";

    function executeActualOutput(actionType) {
        if (window.PBTGuard && typeof window.PBTGuard.authorizePrint === "function") {
            window.PBTGuard.authorizePrint();
        }
        if (typeof window.ensureFreeWatermarkIntegrity === "function") {
            window.ensureFreeWatermarkIntegrity(true);
        }
        if (typeof window.triggerNativePrint === "function") {
            window.triggerNativePrint();
        } else {
            window.print();
        }
    }

    let __printCountdownTimer = null;
    let __printCountdownLeft = 0;

    function clearPrintCountdown() {
        if (__printCountdownTimer) {
            clearInterval(__printCountdownTimer);
            __printCountdownTimer = null;
        }
        __printCountdownLeft = 0;
    }

    function startPrintCountdown(seconds) {
        clearPrintCountdown();
        const total = Math.max(1, Number(seconds) || 5);
        __printCountdownLeft = total;
        const btn = document.getElementById("btn-proceed-print-countdown");
        const bar = document.getElementById("print-countdown-bar");
        const sync = () => {
            if (bar) {
                const pct = Math.round(((total - __printCountdownLeft) / total) * 100);
                bar.style.width = `${pct}%`;
            }
            if (!btn) return;
            if (__printCountdownLeft > 0) {
                btn.disabled = true;
                btn.innerHTML = `<i class="ti ti-clock me-1"></i>Đang chuẩn bị bản in / PDF... (${__printCountdownLeft}s)`;
            } else {
                btn.disabled = false;
                btn.innerHTML = /pdf$/.test(__pendingActionType) && __pendingActionType !== "pdf"
                    ? '<i class="ti ti-download me-1"></i>Đang tạo file PDF để tải về...'
                    : '<i class="ti ti-printer me-1"></i>Đang mở In / Lưu PDF...';
            }
        };
        sync();
        __printCountdownTimer = setInterval(() => {
            __printCountdownLeft = Math.max(0, __printCountdownLeft - 1);
            sync();
            if (__printCountdownLeft <= 0) {
                clearPrintCountdown();
                proceedFreeOutputNow();
            }
        }, 1000);
    }

    function closeSmartPrintModal() {
        clearPrintCountdown();
        const modal = document.getElementById("modal-print-interstitial");
        if (modal) {
            modal.classList.remove("show");
            modal.style.display = "none";
            modal.setAttribute("aria-hidden", "true");
        }
        document.querySelectorAll(".smart-print-backdrop").forEach(b => b.remove());
        document.body.classList.remove("modal-open");
    }

    function proceedFreeOutputNow() {
        if (__printCountdownLeft > 0) return;
        const act = __pendingActionType || "print";
        closeSmartPrintModal();
        if ((act === "batch" || act === "batchpdf") && typeof window.printBatchExamPackNow === "function") {
            window.printBatchExamPackNow(undefined, act === "batchpdf" ? "pdf" : "print");
            return;
        }
        if (act === "quickpdf" && window.PBTQuickPdf) {
            window.PBTQuickPdf.downloadCurrent().catch(() => {});
            return;
        }
        executeActualOutput(act);
    }

    function triggerSmartPrint(isVip, actionType) {
        const act = ["pdf", "batch", "quickpdf", "batchpdf"].includes(actionType) ? actionType : "print";
        __pendingActionType = act;
        closeSmartPrintModal();
        const modal = document.getElementById("modal-print-interstitial");
        if (!modal) {
            executeActualOutput(act);
            return;
        }
        modal.style.display = "block";
        modal.classList.add("show");
        modal.setAttribute("aria-hidden", "false");
        document.body.classList.add("modal-open");
        startPrintCountdown(5);

        const backdrop = document.createElement("div");
        backdrop.className = "modal-backdrop fade show smart-print-backdrop";
        document.body.appendChild(backdrop);
        modal.querySelectorAll(".ad-slot-container").forEach(slot => {
            slot.dispatchEvent(new Event("smart-ad:force-visible"));
        });
    }

    window.smartAdSlot = createSmartAdComponent;
    window.triggerSmartPrint = triggerSmartPrint;
    window.triggerSmartExportPDF = function (isVip) { triggerSmartPrint(isVip, "pdf"); };
    window.triggerQuickPdf = function () { triggerSmartPrint(Boolean(window.__IS_VIP_USER), "quickpdf"); };
    window.triggerQuickBatchPdf = function (count) {
        if (typeof window.triggerBatchExamPack === "function") window.triggerBatchExamPack(Number(count) || 5, "pdf");
    };
    window.proceedFreeOutputNow = proceedFreeOutputNow;
    window.cancelSmartPrint = closeSmartPrintModal;

    document.addEventListener("alpine:init", () => {
        if (window.Alpine && typeof window.Alpine.data === "function") {
            window.Alpine.data("smartAdSlot", createSmartAdComponent);
        }
    });

    // Fallback thuần Vanilla JS nếu mạng nội bộ chặn CDN Alpine.js
    window.addEventListener("load", () => {
        setTimeout(() => {
            if (window.Alpine) return;
            document.querySelectorAll(".ad-slot-container").forEach(el => {
                const applyVanillaState = st => {
                    const skel = el.querySelector(".smart-ad-skeleton");
                    const live = el.querySelector(".smart-ad-live");
                    const house = el.querySelector(".smart-house-card");
                    if (skel) skel.style.display = st === "loading" ? "" : "none";
                    if (live) { live.removeAttribute("x-cloak"); live.style.display = st === "adsense" ? "" : "none"; }
                    if (house) { house.removeAttribute("x-cloak"); house.style.display = st === "fallback_house_ad" ? "" : "none"; }
                };
                const comp = createSmartAdComponent(el.dataset.slotPosition);
                comp.$el = el;
                comp.$nextTick = fn => setTimeout(fn, 0);
                let curState = "loading";
                Object.defineProperty(comp, "state", {
                    get: () => curState,
                    set: v => { curState = v; applyVanillaState(v); }
                });
                comp.init();
            });
        }, 350);
    });
})();
