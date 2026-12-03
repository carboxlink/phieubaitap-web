/* ==========================================================================
   BATCH EXAM PACK (101 - 104) — XUẤT TRỌN BỘ 4 MÃ ĐỀ + BẢNG CHẤM 4 CỘT
   - 100% xử lý phía trình duyệt (0% tải CPU/RAM máy chủ FastAPI).
   - Miễn phí cho mọi người dùng.
   ========================================================================== */
(function () {
    "use strict";

    let _pendingBatchCount = 4;

    function _codesFor(n) {
        const cnt = Math.max(2, Math.min(10, Number(n) || 4));
        return Array.from({ length: cnt }, function (_, i) { return String(101 + i); });
    }

    function _esc(s) {
        return String(s ?? "").replace(/[&<>"]/g, function (c) {
            return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
        });
    }

    function openBatchVipModal() {
        const modal = document.getElementById("modal-vip-batch-pack") || document.getElementById("modal-vip-watermark");
        if (!modal) {
            return;
        }
        document.querySelectorAll(".vip-batch-backdrop").forEach(function (b) { b.remove(); });
        const backdrop = document.createElement("div");
        backdrop.className = "modal-backdrop fade show vip-batch-backdrop d-print-none no-print";
        backdrop.onclick = closeBatchVipModal;
        document.body.appendChild(backdrop);
        document.body.classList.add("modal-open");
        modal.style.display = "block";
        modal.removeAttribute("aria-hidden");
        requestAnimationFrame(function () { modal.classList.add("show"); });
    }

    function closeBatchVipModal() {
        const modal = document.getElementById("modal-vip-batch-pack");
        if (modal) {
            modal.classList.remove("show");
            modal.style.display = "none";
            modal.setAttribute("aria-hidden", "true");
        }
        document.querySelectorAll(".vip-batch-backdrop").forEach(function (b) { b.remove(); });
        document.body.classList.remove("modal-open");
    }

    function cleanupBatchExamPack() {
        document.querySelectorAll("#a4-sheets-wrapper > .batch-pack-sheet").forEach(function (el) {
            el.remove();
        });
        document.body.classList.remove("is-batch-pack-printing", "is-exporting-pdf", "is-printing-now");
        if (window.PBTGuard && typeof window.PBTGuard.revokePrint === "function") {
            window.PBTGuard.revokePrint();
        }
        if (typeof window.scaleA4ForMobile === "function") {
            setTimeout(window.scaleA4ForMobile, 50);
        }
    }

    function buildMasterKeySheet(ansByCode, codes, titleText, fontClass, fontScale) {
        const sec = document.createElement("section");
        sec.className = "sheet padding-10mm batch-pack-sheet " + (fontClass || "text-sheet-normal");
        sec.style.setProperty("--sheet-font-scale", fontScale || "1");
        const baseList = ansByCode[codes[0]] || [];
        const compact = codes.length > 4;
        let rowsHtml = "";
        baseList.forEach(function (row, idx) {
            const qLabel = row.num || String(idx + 1);
            const cells = codes.map(function (c) {
                return `<td>${_esc(((ansByCode[c] || [])[idx] || {}).ans || "")}</td>`;
            }).join("");
            rowsHtml += `<tr><td style="font-weight:700;text-align:center;">${_esc(qLabel)}</td>${cells}</tr>`;
        });
        const headCols = codes.map(function (c) {
            return `<th>${compact ? _esc(c) : "Mã " + _esc(c)}</th>`;
        }).join("");
        const tableStyle = compact ? ' style="font-size:10px;"' : "";

        sec.innerHTML =
            '<div class="a4-body">' +
            '  <header class="ws-header">' +
            "    <div>" +
            `      <div class="ws-title">BẢNG ĐÁP ÁN TỔNG HỢP ${codes.length} MÃ ĐỀ (${codes[0]} – ${codes[codes.length - 1]})</div>` +
            `      <div style="font-size:12px;font-weight:600;">Đề: ${_esc(titleText)} — Dành cho Giáo viên chấm nhanh</div>` +
            "    </div>" +
            `    <div class="ws-code-badge">${codes.length} MÃ ĐỀ</div>` +
            "  </header>" +
            `  <table class="batch-master-key-table"${tableStyle}>` +
            `    <thead><tr><th style="width:10%;">Câu</th>${headCols}</tr></thead>` +
            `    <tbody>${rowsHtml}</tbody>` +
            "  </table>" +
            "</div>";
        return sec;
    }

    function triggerBatchExamPack(count) {
        _pendingBatchCount = (Number(count) === 10) ? 10 : 4;
        if (typeof window.triggerSmartPrint === "function") {
            window.triggerSmartPrint(true, "batch");
            return;
        }
        printBatchExamPackNow(_pendingBatchCount);
    }

    function printBatchExamPackNow(count) {
        const wrapper = document.getElementById("a4-sheets-wrapper");
        if (!wrapper || typeof window.shuffleExamVariant !== "function") {
            if (typeof window.triggerNativePrint === "function") window.triggerNativePrint();
            else window.print();
            return;
        }

        cleanupBatchExamPack();
        const codes = _codesFor(count || _pendingBatchCount);
        const origCode = String(window.__activeExamCode || "101");
        const firstLive = wrapper.querySelector(".sheet:not(#answer-key-sheet)");
        const fontClass = firstLive && firstLive.classList.contains("text-sheet-lg")
            ? "text-sheet-lg"
            : (firstLive && firstLive.classList.contains("text-sheet-sm") ? "text-sheet-sm" : "text-sheet-normal");
        const fontScale = firstLive
            ? getComputedStyle(firstLive).getPropertyValue("--sheet-font-scale").trim() || "1"
            : "1";
        const titleText = (wrapper.querySelector(".ws-title")?.innerText || "Phiếu bài tập chuẩn A4").trim();

        const clones = [];
        const ansByCode = {};

        codes.forEach(function (code) {
            window.shuffleExamVariant(code);
            const examSheets = Array.from(
                wrapper.querySelectorAll(":scope > .sheet:not(#answer-key-sheet):not(.ak-cont-sheet):not(.batch-pack-sheet)")
            ).filter(function (s) { return window.getComputedStyle(s).display !== "none"; });

            const items = [];
            examSheets.forEach(function (sh) {
                sh.querySelectorAll("[data-ans]").forEach(function (it, i) {
                    const rawNum = (it.dataset.num || it.querySelector(".q-num")?.textContent || String(i + 1))
                        .replace(/[.\s]+$/, "");
                    items.push({ num: rawNum, ans: (it.dataset.ans || "").trim() });
                });
                const cloned = sh.cloneNode(true);
                cloned.removeAttribute("id");
                cloned.querySelectorAll("[id]").forEach(function (n) { n.removeAttribute("id"); });
                cloned.classList.add("batch-pack-sheet");
                clones.push(cloned);
            });
            ansByCode[code] = items;
        });

        // Khôi phục lại mã đề đang xem trên bàn làm việc
        window.shuffleExamVariant(origCode);

        clones.forEach(function (c) { wrapper.appendChild(c); });
        wrapper.appendChild(buildMasterKeySheet(ansByCode, codes, titleText, fontClass, fontScale));
        document.body.classList.add("is-batch-pack-printing");

        if (typeof window.resetA4ScaleForPrint === "function") window.resetA4ScaleForPrint();
        if (window.PBTGuard) {
            window.PBTGuard.refreshWatermark();
            window.PBTGuard.authorizePrint();
        }

        if (typeof html2pdf !== "undefined") {
            document.body.classList.add("is-exporting-pdf");
            const opt = {
                margin: [10, 10, 10, 10],
                filename: `PhieuBaiTap_Bo_${codes.length}_De_${codes[0]}-${codes[codes.length - 1]}.pdf`,
                image: { type: "jpeg", quality: 0.92 },
                html2canvas: { scale: 1.5, useCORS: true, logging: false },
                jsPDF: { unit: "mm", format: "a4", orientation: "portrait" },
                pagebreak: { mode: ["css", "legacy"] },
            };
            html2pdf().set(opt).from(wrapper).save().then(cleanupBatchExamPack).catch(cleanupBatchExamPack);
            return;
        }

        window.addEventListener("afterprint", cleanupBatchExamPack, { once: true });
        setTimeout(function () {
            window.print();
        }, 60);
    }

    window.triggerBatchExamPack = triggerBatchExamPack;
    window.printBatchExamPackNow = printBatchExamPackNow;
    window.closeBatchVipModal = closeBatchVipModal;
    window.cleanupBatchExamPack = cleanupBatchExamPack;
})();

