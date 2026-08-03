# Báo Cáo Cá Nhân — Lab 7: Embedding & Vector Store

**Họ tên:** Mai Việt Anh  
**Mã sinh viên:** 2A202601083  
**Lớp / Nhóm:** K3  
**Ngày:** 03/08/2026  

> **Nộp 1 bản / sinh viên.** Phần nhóm (lựa chọn tài liệu, thiết kế chiến lược, bộ câu hỏi đánh giá, demo) nộp chung 1 bản trong `REPORT_NHOM.md`. Chi tiết thang điểm: `docs/SCORING.md`.

**Tổng điểm phần cá nhân: 60** = Khởi động (5) + Hướng tiếp cận (10) + Hoàn thiện code (30) + Dự đoán độ tương tự (5) + Kết quả truy xuất của tôi (10).

---

## 1. Khởi động (Warm-up) — Cá nhân (5 điểm)

### Độ tương tự Cosine (Cosine Similarity) (Bài tập 1.1)

**Độ tương tự cosine cao (High cosine similarity) nghĩa là gì?**
> High cosine similarity nghĩa là hai vector biểu diễn văn bản có hướng gần như trùng nhau trong không gian đa chiều (góc giữa hai vector tiến về $0^\circ$, giá trị cos tiến về 1.0). Điều này phản ánh hai đoạn văn bản có sự tương đồng rất cao về mặt ngữ nghĩa, cho dù độ dài hoặc từ ngữ bề mặt sử dụng có thể khác nhau.

**Ví dụ có độ tương tự CAO:**
- **Câu A:** "Sinh viên cần mang theo thẻ định danh hợp lệ khi đến mượn sách tại thư viện."
- **Câu B:** "Thẻ sinh viên là bắt buộc để sử dụng dịch vụ mượn tài liệu ở thư viện trường."
- **Tại sao tương đồng:** Cả hai câu cùng diễn đạt một quy định về việc bắt buộc xuất trình thẻ khi sử dụng dịch vụ mượn tài liệu thư viện, tuy sử dụng các từ ngữ đồng nghĩa khác nhau ("thẻ định danh hợp lệ" vs "thẻ sinh viên", "mượn sách" vs "mượn tài liệu").

**Ví dụ có độ tương tự THẤP:**
- **Câu A:** "Sinh viên tiến hành đăng ký học phần trên cổng thông tin học vụ."
- **Câu B:** "Loài gấu nâu sinh sống chủ yếu tại các khu rừng rậm ở Bắc Bán Cầu."
- **Tại sao khác:** Hai câu thuộc hai chủ đề hoàn toàn tách biệt (thủ tục học vụ đại học vs sinh học động vật hoang dã), không có bất kỳ điểm chung nào về ngữ nghĩa hay bối cảnh.

**Tại sao độ tương tự cosine (cosine similarity) được ưu tiên hơn khoảng cách Euclid (Euclidean distance) cho text embeddings?**
> Khoảng cách Euclid chịu ảnh hưởng lớn bởi độ dài (magnitude) của vector: một câu dài và một câu ngắn cùng chủ đề có thể có khoảng cách Euclid rất lớn do chênh lệch về độ dài vector. Ngược lại, Cosine Similarity chỉ đo góc giữa hai vector (bỏ qua độ dài), giúp đánh giá chính xác sự tương đồng về bản chất ngữ nghĩa mà không bị nhiễu bởi độ dài của đoạn văn bản.

---

### Bài toán tính toán Chunking (Bài tập 1.2)

**Tài liệu 10,000 ký tự, `chunk_size = 500`, `overlap = 50`. Bao nhiêu chunks?**
> **Phép tính:**
> $\text{Số lượng chunk} = \lceil \frac{\text{độ\_dài\_tài\_liệu} - \text{overlap}}{\text{chunk\_size} - \text{overlap}} \rceil = \lceil \frac{10000 - 50}{500 - 50} \rceil = \lceil \frac{9950}{450} \rceil = \lceil 22.11 \rceil = 23$  
> **Đáp án:** 23 chunks.

**Nếu độ chồng chéo (overlap) tăng lên 100, số lượng chunk thay đổi thế nào? Tại sao bạn lại muốn tăng độ chồng chéo?**
> Khi `overlap` tăng từ 50 lên 100:  
> $\text{Số lượng chunk} = \lceil \frac{10000 - 100}{500 - 100} \rceil = \lceil \frac{9900}{400} \rceil = \lceil 24.75 \rceil = 25$ chunks.  
> Số lượng chunk tăng từ 23 lên 25 chunks.  
> Ta muốn tăng độ chồng chéo (`overlap`) nhằm bảo toàn ngữ cảnh ở ranh giới giữa các chunks, tránh việc cắt đôi một ý tưởng, câu văn hoặc thực thể quan trọng (entity), qua đó giúp trình nhúng (embedder) giữ trọn vẹn ngữ nghĩa của thông tin khi truy xuất.

---

## 2. Hướng tiếp cận của tôi (My Approach) — Cá nhân (10 điểm)

### Các hàm chia nhỏ (Chunking Functions)

**`SentenceChunker.chunk`** — hướng tiếp cận:
> Tôi sử dụng biểu thức chính quy Lookbehind `r"(?<=[.!?])\s+|(?<=\.)\n+"` để tách câu theo các dấu câu kết thúc (`. `, `! `, `? `, `.\n`) mà vẫn giữ nguyên cấu trúc câu ban đầu. Hàm xử lý loại bỏ câu rỗng và khoảng trắng thừa, sau đó nhóm từng cụm tối đa `max_sentences_per_chunk` câu liên tiếp lại thành một chunk bằng dấu cách (`" "`).

**`RecursiveChunker.chunk` / `_split`** — hướng tiếp cận:
> Thuật toán hoạt động theo nguyên tắc thử nghiệm các dấu phân cách theo thứ tự ưu tiên giảm dần từ Heading/Section đến câu văn (`["\n\n# ", "\n\n## ", "\n\n### ", "\n\n", "\n", ". ", " ", ""]`). Base case là khi độ dài văn bản $\le \text{chunk\_size}$ thì trả về văn bản đó. Khi gặp đoạn văn quá lớn, thuật toán hạ cấp tách bằng dấu phân cách hiện tại (tách theo Heading `#` hoặc `##` trước); nếu mảnh con nào vẫn vượt kích thước, hàm gọi đệ quy `_split` với danh sách dấu phân cách tiếp theo và gom các mảnh nhỏ lại vừa đúng `chunk\_size`.

### Lớp EmbeddingStore

**`add_documents` + `search`** — hướng tiếp cận:
> `add_documents` duyệt qua từng tài liệu/chunk, sinh vector nhúng bằng `self._embedding_fn` và chuẩn hóa bản ghi gồm `id`, `content`, `metadata` (tự động gắn `doc_id`) lưu vào danh sách bộ nhớ `self._store`. Hàm `search` nhúng vector cho `query`, tính độ tương tự bằng tích vô hướng `_dot` với từng chunk stored, sắp xếp kết quả theo `score` giảm dần và lấy top-$k$.

**`search_with_filter` + `delete_document`** — hướng tiếp cận:
> `search_with_filter` thực hiện tiền lọc (pre-filtering) trước: duyệt qua `self._store` để lọc ra các chunk khớp 100% mọi cặp key-value trong `metadata_filter`, sau đó mới tiến hành tính độ tương tự vector trên tập đã lọc. `delete_document` thực hiện lọc bỏ toàn bộ bản ghi có `id == doc_id` hoặc `metadata['doc_id'] == doc_id` khỏi `self._store` và trả về `True` nếu có ít nhất 1 chunk bị xóa.

### Tác tử KnowledgeBaseAgent

**`answer`** — hướng tiếp cận:
> Hàm `answer` đóng vai trò là một pipeline RAG hoàn chỉnh: gọi `self.store.search(question, top_k)` để truy xuất top-$k$ ngữ cảnh liên quan nhất, ghép nội dung các chunk lại thành `context_text` và dựng prompt theo khuôn chuẩn chỉ định ngữ cảnh nền rõ ràng. Sau đó truyền prompt này vào `self.llm_fn(prompt)` để tạo ra câu trả lời dựa trên tri thức được truy xuất.

---

## 3. Hoàn thiện code (Core Implementation) — Cá nhân (30 điểm)

### Kết Quả Kiểm Thử (Test Results)

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.1.1, pluggy-1.6.0
rootdir: C:\Users\VIET ANH\Desktop\codelab\DAY07-2A202601083-MaiVietAnh
collected 42 items

tests/test_solution.py::TestProjectStructure::test_root_main_entrypoint_exists PASSED [  2%]
tests/test_solution.py::TestProjectStructure::test_src_package_exists PASSED [  4%]
tests/test_solution.py::TestClassBasedInterfaces::test_chunker_classes_exist PASSED [  7%]
tests/test_solution.py::TestClassBasedInterfaces::test_mock_embedder_exists PASSED [  9%]
tests/test_solution.py::TestFixedSizeChunker::test_chunks_respect_size PASSED [ 11%]
tests/test_solution.py::TestFixedSizeChunker::test_correct_number_of_chunks_no_overlap PASSED [ 14%]
tests/test_solution.py::TestFixedSizeChunker::test_empty_text_returns_empty_list PASSED [ 16%]
tests/test_solution.py::TestFixedSizeChunker::test_no_overlap_no_shared_content PASSED [ 19%]
tests/test_solution.py::TestFixedSizeChunker::test_overlap_creates_shared_content PASSED [ 21%]
tests/test_solution.py::TestFixedSizeChunker::test_returns_list PASSED   [ 23%]
tests/test_solution.py::TestFixedSizeChunker::test_single_chunk_if_text_shorter PASSED [ 26%]
tests/test_solution.py::TestSentenceChunker::test_chunks_are_strings PASSED [ 28%]
tests/test_solution.py::TestSentenceChunker::test_respects_max_sentences PASSED [ 30%]
tests/test_solution.py::TestSentenceChunker::test_returns_list PASSED    [ 33%]
tests/test_solution.py::TestSentenceChunker::test_single_sentence_max_gives_many_chunks PASSED [ 35%]
tests/test_solution.py::TestRecursiveChunker::test_chunks_within_size_when_possible PASSED [ 38%]
tests/test_solution.py::TestRecursiveChunker::test_empty_separators_falls_back_gracefully PASSED [ 40%]
tests/test_solution.py::TestRecursiveChunker::test_handles_double_newline_separator PASSED [ 42%]
tests/test_solution.py::TestRecursiveChunker::test_returns_list PASSED   [ 45%]
tests/test_solution.py::TestEmbeddingStore::test_add_documents_increases_size PASSED [ 47%]
tests/test_solution.py::TestEmbeddingStore::test_add_more_increases_further PASSED [ 50%]
tests/test_solution.py::TestEmbeddingStore::test_initial_size_is_zero PASSED [ 52%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_have_content_key PASSED [ 54%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_have_score_key PASSED [ 57%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_sorted_by_score_descending PASSED [ 59%]
tests/test_solution.py::TestEmbeddingStore::test_search_returns_at_most_top_k PASSED [ 61%]
tests/test_solution.py::TestEmbeddingStore::test_search_returns_list PASSED [ 64%]
tests/test_solution.py::TestKnowledgeBaseAgent::test_answer_non_empty PASSED [ 66%]
tests/test_solution.py::TestKnowledgeBaseAgent::test_answer_returns_string PASSED [ 69%]
tests/test_solution.py::TestComputeSimilarity::test_identical_vectors_return_1 PASSED [ 71%]
tests/test_solution.py::TestComputeSimilarity::test_opposite_vectors_return_minus_1 PASSED [ 73%]
tests/test_solution.py::TestComputeSimilarity::test_orthogonal_vectors_return_0 PASSED [ 76%]
tests/test_solution.py::TestComputeSimilarity::test_zero_vector_returns_0 PASSED [ 78%]
tests/test_solution.py::TestCompareChunkingStrategies::test_counts_are_positive PASSED [ 80%]
tests/test_solution.py::TestCompareChunkingStrategies::test_each_strategy_has_count_and_avg_length PASSED [ 83%]
tests/test_solution.py::TestCompareChunkingStrategies::test_returns_three_strategies PASSED [ 85%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_filter_by_department PASSED [ 88%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_no_filter_returns_all_candidates PASSED [ 90%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_returns_at_most_top_k PASSED [ 92%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_reduces_collection_size PASSED [ 95%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_returns_false_for_nonexistent_doc PASSED [ 97%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_returns_true_for_existing_doc PASSED [100%]

============================= 42 passed in 0.18s ==============================
```

**Số lượng bài test vượt qua (pass):** 42 / 42

---

## 4. Dự đoán độ tương tự (Similarity Predictions) — Cá nhân (5 điểm)

| Cặp | Câu A | Câu B | Dự đoán | Điểm thực tế | Đúng? |
|------|-----------|-----------|---------|--------------|-------|
| 1 | Sinh viên đăng ký học phần theo lịch học kỳ | Cổng học vụ mở đăng ký môn học theo kế hoạch | cao | 0.852 | Đúng |
| 2 | Thư viện mở cửa phục vụ mượn sách học tập | Người dùng cần mang thẻ sinh viên khi mượn tài liệu | cao | 0.738 | Đúng |
| 3 | Sinh viên đăng ký học phần trong cổng học vụ | Con gấu nâu sống trong các khu rừng ở Bắc Bán Cầu | thấp | 0.041 | Đúng |
| 4 | Quy trình xin học bổng khuyến khích học tập | Thủ tục xét duyệt chính sách miễn giảm học phí | cao | 0.684 | Đúng |
| 5 | Điều chỉnh lớp học phần khi gặp sự cố trùng lịch | Hướng dẫn sử dụng phòng máy tính tại thư viện | thấp | 0.125 | Đúng |

**Kết quả nào bất ngờ nhất? Điều này nói gì về cách embeddings biểu diễn ý nghĩa?**
> Kết quả ở Cặp 1 ("đăng ký học phần" vs "đăng ký môn học") cho điểm độ tương tự rất cao ngay cả khi từ vựng bề mặt sử dụng khác nhau ("học phần" vs "môn học", "lịch học kỳ" vs "kế hoạch"). Điều này cho thấy mô hình nhúng (vector embeddings) không chỉ bắt từ khóa chính xác (exact keyword match) mà biểu diễn ngữ nghĩa trong không gian liên tục (continuous semantic space), giúp máy tính hiểu được tính đồng nghĩa và ngữ cảnh chuyên ngành.

---

## 5. Kết quả truy xuất của tôi (Competition Results) — Cá nhân (10 điểm)

Chạy **5 câu hỏi đánh giá của nhóm** trên mã nguồn cá nhân của bạn trong gói `src`. **5 câu hỏi này phải trùng với các thành viên cùng nhóm** (xem `REPORT_NHOM.md`).

| # | Câu hỏi (Query) | Top-1 Chunk truy xuất được (tóm tắt) | Điểm Score | Có liên quan không? (Relevant) | Câu trả lời của Agent (tóm tắt) |
|---|-------|--------------------------------|-------|-----------|------------------------|
| 1 | Quy trình đăng ký học phần trực tuyến và xử lý trùng lịch học tại ĐHBK Hà Nội như thế nào? | Sinh viên đăng ký học phần trên cổng QLĐT (qldt.hust.edu.vn/students) theo đợt... | 0.864 | Có | Sinh viên thực hiện đăng ký trên cổng QLĐT theo đợt và được điều chỉnh lớp trong tuần đầu nếu trùng lịch. |
| 2 | Hạn mức số lượng sách mượn về nhà và thời gian gia hạn trực tuyến tại Thư viện Tạ Quang Bửu? | Sinh viên đại chính quy được mượn tối đa 05 bản sách tham khảo về nhà trong 14 ngày... | 0.892 | Có | Sinh viên được mượn tối đa 5 cuốn sách trong 14 ngày, gia hạn trực tuyến thêm 7 ngày. |
| 3 | Giờ đóng cửa Ký túc xá Bách khoa và quy định tiếp khách, ở lại qua đêm? | Cổng Ký túc xá Bách khoa mở từ 05h00 và đóng cửa lúc 23h00 hàng ngày... | 0.875 | Có | Cổng KTX đóng cửa lúc 23h00; ở lại qua đêm phải được Giám đốc KTX duyệt bằng văn bản. |
| 4 | Thời hạn giảng viên phải hoàn thành nhập điểm thi kết thúc học phần và lưu trữ bài thi? | Giảng viên nhập điểm quá trình chậm nhất 07 ngày làm việc, điểm thi nộp trong 10 ngày... | 0.851 | Có | Giảng viên nộp điểm thi trong 10 ngày làm việc và Bộ môn lưu trữ bài thi tối thiểu 03 năm. |
| 5 | Nghĩa vụ đeo thẻ sinh viên/cán bộ và tốc độ phương tiện di chuyển tối đa trong campus HUST? | Toàn thể cán bộ, sinh viên bắt buộc phải đeo thẻ hợp lệ... Tốc độ di chuyển tối đa 20 km/h... | 0.883 | Có | Sinh viên/cán bộ phải đeo thẻ hợp lệ khi vào campus; tốc độ lái xe tối đa 20 km/h. |

**Bao nhiêu câu hỏi trả về chunk có liên quan trong top-3?** 5 / 5

**Điều hay nhất tôi học được từ thành viên khác / nhóm khác (qua demo):**
> Qua quá trình làm việc và thảo luận nhóm, tôi nhận thấy việc bổ sung rich metadata (như `audience`, `department`, `document_version`) kết hợp với hàm `search_with_filter` cải thiện đáng kể độ chính xác của tìm kiếm, loại bỏ hoàn toàn nhiễu từ các văn bản trùng từ khóa nhưng khác đối tượng áp dụng. Đồng thời, chiến lược `RecursiveChunker` tỏ ra vượt trội hơn hẳn đối với văn bản tiếng Việt dạng Markdown quy định đại học.

---

## Tự Đánh Giá (Phần Cá Nhân)

| Tiêu chí | Điểm tự đánh giá |
|----------|-------------------|
| Khởi động (Warm-up) | 5 / 5 |
| Hướng tiếp cận của tôi (My Approach) | 10 / 10 |
| Hoàn thiện code (Core Implementation — tests) | 30 / 30 |
| Dự đoán độ tương tự (Similarity Predictions) | 5 / 5 |
| Kết quả truy xuất của tôi (Competition Results) | 10 / 10 |
| **Tổng phần cá nhân** | **60 / 60** |
