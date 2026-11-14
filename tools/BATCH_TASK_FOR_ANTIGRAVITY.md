# KỊCH BẢN TỰ ĐỘNG XÂY KHO ĐỀ GỐC (DÀNH CHO AGENT ANTIGRAVITY)

Hãy thực hiện tuần tự từng Lô (Batch) dưới đây dựa trên từ vựng/ngữ pháp trong `data/curriculum_blueprint.json` và cấu trúc chuẩn trong `data/raw_pools/grade3_unit4.json`.

## Quy chuẩn số lượng cho MỖI Unit:
- `tracing_pool`: 8 từ vựng (có `word`, `phonetic`, `meaning_vi`, `image_keyword`).
- `matching_pool`: 8 cặp câu hỏi `q` và đáp án `a`.
- `mcq_pool`: 10 câu trắc nghiệm (`question_stem`, 4 `options`, `correct_option_index` 0-3, `explanation_vi`).
- `fill_pool`: 8 câu điền từ (câu có `_________`, `correct_word`, `first_letter_hint`).
- `scramble_pool`: 6 câu sắp xếp từ (ngăn cách bằng dấu ` / `).
- `reading_pool`: 3 đoạn văn ngắn (mỗi đoạn có 2 câu hỏi đọc hiểu).

## Danh sách các Lô cần tạo:
- [x] **Batch 1**: Tạo file `data/raw_pools/gs_grade3_u5_u7.json` cho `Global Success|3|Unit 5: My Hobbies`, `Global Success|3|Unit 6: Our School`, `Global Success|3|Unit 7: Classroom Instructions`.
- [x] **Batch 2**: Tạo file `data/raw_pools/gs_grade3_u8_u10.json` cho `Global Success|3|Unit 8: My School Things`, `Global Success|3|Unit 9: Colours`, `Global Success|3|Unit 10: Break Time Activities`.
- [x] **Batch 3**: Tạo file `data/raw_pools/gs_grade4_u1_u3.json` cho `Global Success|4|Unit 1: My Friends`, `Global Success|4|Unit 2: Time and Daily Routines`, `Global Success|4|Unit 3: My Week`.
- [x] **Batch 4**: Tạo file `data/raw_pools/gs_grade4_u4_u6.json` cho `Global Success|4|Unit 4: My Birthday Party`, `Global Success|4|Unit 5: Things We Can Do`, `Global Success|4|Unit 6: Our School Facilities`.
- [x] **Batch 5**: Tạo file `data/raw_pools/gs_grade5_u1_u4.json` cho `Global Success|5|Unit 1: All About Me!`, `Global Success|5|Unit 2: Our Homes`, `Global Success|5|Unit 3: My Foreign Friends`, `Global Success|5|Unit 4: Our Free-time Activities`.

Sau mỗi Batch, hãy chạy lệnh `python tools/pool_builder.py` để kiểm duyệt Pydantic và gộp vào `data/question_pool.json`.