# tools/legacy_json — Công cụ cũ làm việc trên FILE JSON

Từ 12/11/2026 **database (`databases/{lang}/*.db`) là nguồn chính của kho đề**.
`data/question_pool.json` đã được lưu trữ tại `data/archive/question_pool_2026-11-12_snapshot.json`
và **không còn được web đọc**.

Các script trong thư mục này (`clean_and_fix_pool.py`, `patch_final_edge_cases.py`,
`pool_builder.py`, `reorganize_pools.py`) vẫn chỉ biết đọc/ghi `data/question_pool.json`.
Chạy thẳng chúng **không làm thay đổi gì trên web**.

## Muốn dùng lại một script cũ để sửa hàng loạt

```powershell
# 1. Xuất kho đề hiện tại từ database ra đúng chỗ script cũ đang đọc
python scripts/question_bank.py export --out data/question_pool.json

# 2. Chạy script cũ (nó sửa file JSON)
python tools/legacy_json/clean_and_fix_pool.py

# 3. Xem trước rồi nhập ngược vào database (tự sao lưu từng shard trước khi ghi)
python scripts/question_bank.py import data/question_pool.json --dry-run
python scripts/question_bank.py import data/question_pool.json

# 4. Xóa file tạm để không ai nhầm nó là nguồn chính
del data\question_pool.json
```

Hằng ngày chỉ cần: `python scripts/question_bank.py stats | export | import | backup`.

