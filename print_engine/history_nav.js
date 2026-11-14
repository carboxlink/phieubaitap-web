/* =============================================================================
   QUAY LẠI ĐỀ TRƯỚC — nhớ các đề đã mở trên máy này (localStorage, không cần đăng nhập)
   - Mỗi lần trang mở với ?wid=... : thêm wid vào cuối danh sách (đã có thì chỉ cập nhật kiểu đề).
   - Nút #btn-prev-worksheet: mở đề đứng NGAY TRƯỚC đề đang xem trong danh sách.
     Bấm tiếp -> lùi tiếp. Tạo đề mới sau khi lùi -> đề mới nối vào cuối.
   ============================================================================= */
(function () {
    const KEY = "pbt_wid_history";
    const MAX = 30;

    function load() {
        try { const a = JSON.parse(localStorage.getItem(KEY) || "[]"); return Array.isArray(a) ? a : []; }
        catch (e) { return []; }
    }
    function save(list) {
        try { localStorage.setItem(KEY, JSON.stringify(list.slice(-MAX))); } catch (e) { /* chế độ ẩn danh */ }
    }

    /** Hàm thuần: ghi nhận đề đang mở, trả về danh sách mới. */
    function record(list, wid, style, title) {
        if (!wid) return list;
        const out = list.slice();
        const i = out.findIndex(x => x.wid === wid);
        if (i >= 0) { out[i] = { ...out[i], style: style || out[i].style, title: title || out[i].title }; return out; }
        out.push({ wid, style, title, ts: Date.now() });
        return out;
    }
    /** Hàm thuần: đề đứng ngay trước wid (null nếu không có). */
    function previousOf(list, wid) {
        const i = list.findIndex(x => x.wid === wid);
        if (i > 0) return list[i - 1];
        if (i < 0 && list.length) return list[list.length - 1];
        return null;
    }

    function init() {
        const params = new URLSearchParams(location.search);
        const wid = params.get("wid");
        const style = params.get("style") || "";
        const titleEl = document.querySelector(".sheet .ws-title");
        const title = titleEl ? titleEl.textContent.trim().slice(0, 80) : "";
        const list = record(load(), wid, style, title);
        save(list);

        const btn = document.getElementById("btn-prev-worksheet");
        if (!btn) return;
        const prev = previousOf(list, wid);
        if (!prev) {
            btn.disabled = true;
            btn.title = "Chưa có đề nào trước đề này";
            return;
        }
        btn.title = "Mở lại: " + (prev.title || prev.wid);
        btn.addEventListener("click", () => {
            location.href = "/?wid=" + encodeURIComponent(prev.wid) +
                (prev.style ? "&style=" + encodeURIComponent(prev.style) : "");
        });
    }

    window.PBTHistory = { record, previousOf };
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
    else init();
})();

