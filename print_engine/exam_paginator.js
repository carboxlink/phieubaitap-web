/* =============================================================================
   EXAM PAGINATOR — ENGINE DÀN TRANG ĐỀ 1 TRANG & ĐỀ NHIỀU TRANG CHUẨN A4
   - Chống mất nội dung (Anti-Truncation): Tự ngắt trang 2, 3, 4... không mất câu.
   - Đồng bộ đầy đủ Chân trang thương hiệu + Website + Watermark trên MỌI trang A4.
   ============================================================================= */

const SINGLE_PAGE_MIN_SCALE = 0.76;

function _sheetMaxBodyBottom(sheet, safetyPx = 12) {
    const cs = getComputedStyle(sheet);
    const rect = sheet.getBoundingClientRect();
    const scale = sheet.offsetHeight ? (rect.height / sheet.offsetHeight) : 1;
    const pageH = parseFloat(cs.minHeight) || (297 * 96 / 25.4);
    const padTop = parseFloat(cs.paddingTop) || 0;
    const padBottom = parseFloat(cs.paddingBottom) || 0;
    // Vừa cả giấy A4 lẫn Letter (vùng in Letter 279.4mm - 2 x 10mm lề = 259.4mm)
    const letterBottom = padTop + 259.4 * 96 / 25.4;
    const usableBottom = Math.min(pageH - padBottom, letterBottom);
    const footer = sheet.querySelector(":scope > .a4-footer-bar");
    const footerH = footer ? footer.offsetHeight + 4 : 0;
    return rect.top + (usableBottom - footerH - safetyPx) * scale;
}

function _bodyContentBottom(bodyEl) {
    const kids = Array.from(bodyEl.children).filter(c => getComputedStyle(c).display !== "none");
    return kids.length ? Math.max(...kids.map(c => c.getBoundingClientRect().bottom)) : bodyEl.getBoundingClientRect().top;
}

function fitSheetSinglePage(sheet, minScale = SINGLE_PAGE_MIN_SCALE) {
    const bodyEl = sheet?.querySelector(":scope > .a4-body");
    if (!bodyEl || getComputedStyle(sheet).display === "none") return { fits: true, scale: 1, overflow: 0 };
    bodyEl.style.setProperty("--fit-scale", "1");
    if (_bodyContentBottom(bodyEl) <= _sheetMaxBodyBottom(sheet)) {
        bodyEl.style.removeProperty("--fit-scale");
        return { fits: true, scale: 1, overflow: 0 };
    }
    let scale = 1;
    while (scale > minScale) {
        scale = Math.round((scale - 0.01) * 1000) / 1000;
        bodyEl.style.setProperty("--fit-scale", String(scale));
        if (_bodyContentBottom(bodyEl) <= _sheetMaxBodyBottom(sheet)) return { fits: true, scale, overflow: 0 };
    }
    const ov = Math.max(0, Math.round(_bodyContentBottom(bodyEl) - _sheetMaxBodyBottom(sheet)));
    return { fits: ov === 0, scale, overflow: ov };
}

function unpaginateExamSheets() {
    const mainSheet = document.querySelector(".sheet:not(#answer-key-sheet):not(.a4-cont-sheet):not(.ak-cont-sheet)");
    const mainBody = mainSheet?.querySelector(":scope > .a4-body");
    if (mainBody) {
        document.querySelectorAll(".a4-cont-sheet").forEach(cont => {
            const cBody = cont.querySelector(":scope > .a4-body");
            if (cBody) {
                Array.from(cBody.children).forEach(node => {
                    if (node.classList.contains("a4-cont-header")) return;
                    if (node.classList.contains("ws-sec-cont")) {
                        const cUid = node.dataset.contOf || "";
                        const origSec = (cUid && cUid !== "undefined")
                            ? mainBody.querySelector(`.ws-section[data-sec-uid="${cUid}"]`)
                            : (node.dataset.sec ? mainBody.querySelector(`.ws-section[data-sec="${node.dataset.sec}"]:not(.ws-sec-cont)`) : null);
                        const origList = origSec?.querySelector(":scope > .ex-mcq-list, :scope > .ex-fill-grid, :scope > #scramble-container, :scope > .ex-trace-grid, :scope > .exam-tf-grid, :scope > .ws-list-cont, :scope > ul, :scope > ol");
                        const contList = node.querySelector(":scope > .ws-list-cont");
                        if (origList && contList) {
                            while (contList.firstChild) origList.appendChild(contList.firstChild);
                            node.remove();
                        } else if (origSec) {
                            const src = contList || node;
                            while (src.firstChild) origSec.appendChild(src.firstChild);
                            node.remove();
                        } else {
                            node.classList.remove("ws-sec-cont");
                            mainBody.appendChild(node);
                        }
                    } else {
                        mainBody.appendChild(node);
                    }
                });
            }
            cont.remove();
        });
        const endMark = mainBody.querySelector(".exam-end-mark");
        if (endMark) mainBody.appendChild(endMark);
    }

    const akSheet = document.getElementById("answer-key-sheet");
    const akBody = akSheet?.querySelector(":scope > .a4-body");
    if (akBody) {
        document.querySelectorAll(".ak-cont-sheet").forEach(cont => {
            const cBody = cont.querySelector(":scope > .a4-body");
            if (cBody) {
                Array.from(cBody.children).forEach(node => {
                    if (node.classList.contains("a4-cont-header")) return;
                    if (node.classList.contains("ws-sec-cont")) {
                        const cUid = node.dataset.contOf || "";
                        const origSec = (cUid && cUid !== "undefined") ? akBody.querySelector(`.ws-section[data-sec-uid="${cUid}"]`) : null;
                        const origUl = origSec?.querySelector(":scope > ul, :scope > ol");
                        const contUl = node.querySelector(":scope > ul, :scope > ol");
                        if (origUl && contUl) {
                            while (contUl.firstChild) origUl.appendChild(contUl.firstChild);
                            node.remove();
                        } else if (origSec) {
                            while (node.firstChild) origSec.appendChild(node.firstChild);
                            node.remove();
                        } else {
                            node.classList.remove("ws-sec-cont");
                            akBody.appendChild(node);
                        }
                    } else {
                        akBody.appendChild(node);
                    }
                });
            }
            cont.remove();
        });
    }
    mainSheet?.querySelector(":scope > .a4-footer-bar .a4-page-badge")?.remove();
    akSheet?.querySelector(":scope > .a4-footer-bar .a4-page-badge")?.remove();
    syncLastVisibleSheet();
}

function _createContSheet(baseSheet, isAk, prevSheet) {
    const sec = document.createElement("section");
    sec.className = baseSheet.className.replace(/\bexam-official\b/g, "").trim() + (isAk ? " ak-cont-sheet" : " a4-cont-sheet");
    const fontScale = getComputedStyle(baseSheet).getPropertyValue("--sheet-font-scale").trim();
    if (fontScale) sec.style.setProperty("--sheet-font-scale", fontScale);
    if (isAk && document.body.classList.contains("hide-answer-key")) sec.style.display = "none";
    const isIntl = baseSheet.classList.contains("exam-intl-paper");
    const brandFoot = baseSheet.querySelector(":scope > .a4-footer-bar > div:first-child")?.innerHTML || "";
    const siteBox = baseSheet.querySelector(":scope > .a4-footer-bar > .footer-site-box") || document.querySelector(".sheet .a4-footer-bar > .footer-site-box");
    const siteBoxHtml = siteBox ? siteBox.outerHTML : "";
    const leftHtml = (window.__IS_VIP_USER && isIntl && !brandFoot.trim()) ? "Official Practice Test Paper" : brandFoot;
    sec.innerHTML = `<div class="a4-watermark-layer" aria-hidden="true" contenteditable="false"></div>
        <div class="a4-body"><div class="a4-cont-header" contenteditable="false"><span class="a4-cont-title">&nbsp;</span><span class="a4-cont-code">&nbsp;</span></div></div>
        <footer class="a4-footer-bar"><div>${leftHtml}</div><span class="a4-page-badge"></span>${siteBoxHtml}</footer>`;
    prevSheet.insertAdjacentElement("afterend", sec);
    return sec;
}

function _isHeaderNode(el) {
    return el.matches(".ws-header, .exam-official-header, #vn-exam-box, .a4-cont-header");
}

function _splitSectionItems(sec, limit) {
    const uid = sec.dataset.secUid || sec.dataset.contOf || "";
    const listEl = sec.querySelector(":scope > .ex-mcq-list, :scope > .ex-fill-grid, :scope > #scramble-container, :scope > .ex-trace-grid, :scope > .exam-tf-grid, :scope > .ws-list-cont, :scope > ul, :scope > ol");
    if (listEl) {
        const items = Array.from(listEl.children);
        const firstOver = items.findIndex(it => it.getBoundingClientRect().bottom > limit);
        const fitCount = firstOver === -1 ? items.length : firstOver;
        const preBox = sec.querySelector(":scope > .ex-read-passage, :scope > #wordbank-box");
        const canSplitAfterPre = fitCount === 0 && items.length > 0 && preBox && getComputedStyle(preBox).display !== "none" && preBox.getBoundingClientRect().bottom <= limit;
        if ((fitCount >= 1 && fitCount < items.length) || canSplitAfterPre) {
            const wrap = document.createElement("div");
            wrap.className = "ws-section ws-sec-cont";
            if (uid) wrap.dataset.contOf = uid;
            if (sec.dataset.sec) wrap.dataset.sec = sec.dataset.sec;
            const tag = (listEl.tagName === "UL" || listEl.tagName === "OL") ? listEl.tagName.toLowerCase() : "div";
            const sub = document.createElement(tag);
            sub.className = `${listEl.className} ws-list-cont`.trim();
            if (listEl.style.gridTemplateColumns) sub.style.gridTemplateColumns = listEl.style.gridTemplateColumns;
            items.slice(fitCount).forEach(it => sub.appendChild(it));
            wrap.appendChild(sub);
            return wrap;
        }
        return null;
    }
    const readBoxes = Array.from(sec.querySelectorAll(":scope > .ex-read-box"));
    if (readBoxes.length > 1) {
        const passage = sec.querySelector(":scope > .ex-read-passage");
        if (passage && passage.getBoundingClientRect().bottom > limit) return null;
        const fitCount = readBoxes.filter(b => b.getBoundingClientRect().bottom <= limit).length;
        if (fitCount >= 1 && fitCount < readBoxes.length) {
            const wrap = document.createElement("div");
            wrap.className = "ws-section ws-sec-cont";
            if (uid) wrap.dataset.contOf = uid;
            wrap.dataset.sec = "reading";
            readBoxes.slice(fitCount).forEach(b => wrap.appendChild(b));
            return wrap;
        }
    }
    return null;
}

function paginateSingleGroup(baseSheet, isAk) {
    if (!baseSheet || getComputedStyle(baseSheet).display === "none") return [baseSheet];
    const baseBody = baseSheet.querySelector(":scope > .a4-body");
    if (!baseBody) return [baseSheet];
    baseBody.style.removeProperty("--fit-scale");
    Array.from(baseBody.querySelectorAll(":scope > .ws-section")).forEach((s, i) => { s.dataset.secUid = `${isAk ? "ak" : "ex"}_${i}`; });

    const sheets = [baseSheet];
    // Use the same compact physical-page clearance for all sheet sizes.
    // A 48 px gap is too conservative and prematurely creates a nearly empty continuation sheet.
    const safety = baseSheet.classList.contains("text-sheet-lg") ? 16 : 10;
    let curSheet = baseSheet;
    for (let guard = 0; guard < 16; guard++) {
        const curBody = curSheet.querySelector(":scope > .a4-body");
        const limit = _sheetMaxBodyBottom(curSheet, safety);
        const kids = Array.from(curBody.children);
        const overIdx = kids.findIndex(el => !_isHeaderNode(el) && el.getBoundingClientRect().bottom > limit);
        if (overIdx === -1) break;

        const overEl = kids[overIdx];
        const nextSheet = _createContSheet(baseSheet, isAk, curSheet);
        const nextBody = nextSheet.querySelector(":scope > .a4-body");
        sheets.push(nextSheet);

        const partial = overEl.classList.contains("ws-section") ? _splitSectionItems(overEl, limit) : null;
        if (partial) {
            nextBody.appendChild(partial);
            kids.slice(overIdx + 1).forEach(sib => nextBody.appendChild(sib));
        } else {
            let moveStart = overIdx;
            if (moveStart > 0 && kids[moveStart - 1].classList.contains("exam-group-heading")) moveStart--;
            const contentBefore = kids.slice(0, moveStart).filter(el => !_isHeaderNode(el));
            if (contentBefore.length === 0) {
                if (overIdx + 1 >= kids.length) { nextSheet.remove(); sheets.pop(); break; }
                kids.slice(overIdx + 1).forEach(sib => nextBody.appendChild(sib));
            } else {
                kids.slice(moveStart).forEach(sib => nextBody.appendChild(sib));
            }
        }
        curSheet = nextSheet;
    }
    return sheets;
}

function _insertOrUpdatePageBadge(foot, pLabel) {
    if (!foot) return;
    let badge = foot.querySelector(".a4-page-badge");
    if (!badge) {
        badge = document.createElement("span");
        badge.className = "a4-page-badge";
        const siteBox = foot.querySelector(".footer-site-box");
        if (siteBox) foot.insertBefore(badge, siteBox);
        else foot.appendChild(badge);
    }
    badge.textContent = pLabel;
}

function stampExamPageNumbers() {
    const mainSheet = document.querySelector(".sheet:not(#answer-key-sheet):not(.a4-cont-sheet):not(.ak-cont-sheet)");
    if (!mainSheet) return 1;
    const examSheets = [mainSheet, ...Array.from(document.querySelectorAll(".a4-cont-sheet"))];
    const totalPages = examSheets.length;
    const isIntl = mainSheet.classList.contains("exam-intl-paper");
    const codeText = (document.getElementById("exam-code-label")?.textContent || "MÃ ĐỀ: 101").trim();
    const pageNote = document.getElementById("exam-page-count-note");
    if (pageNote) pageNote.textContent = `(Đề thi gồm có ${String(totalPages).padStart(2, "0")} trang)`;

    examSheets.forEach((sh, idx) => {
        const pLabel = isIntl ? `Page ${idx + 1} / ${totalPages}` : `Trang ${idx + 1} / ${totalPages}`;
        if (idx > 0) {
            const cTitle = sh.querySelector(".a4-cont-title");
            const cCode = sh.querySelector(".a4-cont-code");
            if (cTitle) cTitle.textContent = isIntl ? `Practice Test — Continued` : `Đề thi tiếp theo trang trước (${String(totalPages).padStart(2, "0")} trang)`;
            if (cCode) cCode.textContent = isIntl ? `Code ${codeText} · ${pLabel}` : `${codeText} · ${pLabel}`;
        }
        const foot = sh.querySelector(":scope > .a4-footer-bar");
        if (foot && (totalPages > 1 || document.getElementById("exam-official-header"))) _insertOrUpdatePageBadge(foot, pLabel);
    });

    const akBase = document.getElementById("answer-key-sheet");
    const akSheets = akBase ? [akBase, ...Array.from(document.querySelectorAll(".ak-cont-sheet"))] : [];
    if (akSheets.length > 1) {
        const akCode = (document.getElementById("ak-code-label")?.textContent || "MÃ ĐỀ: 101").trim();
        akSheets.forEach((sh, idx) => {
            if (idx > 0) {
                const cTitle = sh.querySelector(".a4-cont-title");
                const cCode = sh.querySelector(".a4-cont-code");
                if (cTitle) cTitle.textContent = "ĐÁP ÁN & HƯỚNG DẪN CHẤM (Tiếp theo)";
                if (cCode) cCode.textContent = `${akCode} · Trang ${idx + 1}/${akSheets.length}`;
            }
            _insertOrUpdatePageBadge(sh.querySelector(":scope > .a4-footer-bar"), `Đáp án — Trang ${idx + 1} / ${akSheets.length}`);
        });
    }
    syncLastVisibleSheet();
    if (typeof syncAllWatermarks === "function") syncAllWatermarks();
    return totalPages;
}

function syncLastVisibleSheet() {
    const all = Array.from(document.querySelectorAll("#a4-sheets-wrapper > .sheet"));
    all.forEach(s => s.classList.remove("is-last-visible-sheet"));
    const vis = all.filter(s => getComputedStyle(s).display !== "none");
    if (vis.length) vis[vis.length - 1].classList.add("is-last-visible-sheet");
}
