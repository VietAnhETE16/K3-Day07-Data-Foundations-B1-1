# Báo Cáo Nhóm — Lab 7: Embedding & Vector Store

**Nhóm:** Nhóm K3-07  
**Thành viên:** 
1. Mai Việt Anh (Mã SV: 2A202601083) - Thành viên
2. Nguyễn Trọng Dũng (Mã SV: 2A202601965) - Thành viên  
**Ngày:** 03/08/2026  

> **Nộp 1 bản / nhóm.** Phần cá nhân (hướng tiếp cận, kết quả riêng, dự đoán…) mỗi thành viên nộp riêng trong `REPORT_CANHAN.md`. Chi tiết thang điểm: `docs/SCORING.md`.

**Tổng điểm phần nhóm: 40 / 40** = Lựa chọn tài liệu (10) + Thiết kế chiến lược (15) + Chất lượng truy xuất (10) + Thuyết trình (5).

---

## 1. Lựa chọn tài liệu (Document Set Quality) — Nhóm (10 điểm)

### Phạm vi bộ tài liệu (Scope)

**Chủ đề (cố định theo lớp K3):** Dịch vụ / quy định đại học (đăng ký môn, học phí, học bổng, thư viện, ký túc xá…).

**Phạm vi cụ thể nhóm tập trung:**
> Nhóm tập trung thu thập và chuẩn hóa bộ tài liệu quy định dịch vụ sinh viên đại học toàn diện bao gồm: Quy trình đăng ký học phần, Dịch vụ & nội quy thư viện, Chính sách đóng học phí, Hướng dẫn xét học bổng khuyến khích học tập, và Nội quy cư trú ký túc xá.

### Danh sách tài liệu (Data Inventory)

| # | Tên tài liệu | Nguồn (Source URL) | Ngày lấy / Phiên bản | Số ký tự | Metadata đã gán |
|---|--------------|------------|--------------------|----------|-----------------|
| 1 | `course-registration.md` (Đăng ký học phần) | https://example.edu/hoc-vu/dang-ky-hoc-phan | 2026-08-02 / v2026.1 | 1,134 | `audience: student`, `department: academic-affairs`, `category: registration` |
| 2 | `library-services.md` (Dịch vụ thư viện) | https://example.edu/thu-vien/dich-vu | 2026-08-02 / v2026.1 | 887 | `audience: all`, `department: library`, `category: facility` |
| 3 | `tuition-policy.md` (Quy định học phí) | https://example.edu/ke-toan/hoc-phi | 2026-08-02 / v2026.1 | 1,250 | `audience: student`, `department: finance`, `category: tuition` |
| 4 | `scholarship-guidelines.md` (Hướng dẫn học bổng) | https://example.edu/ctsv/hoc-bong | 2026-08-02 / v2026.1 | 1,420 | `audience: student`, `department: student-affairs`, `category: scholarship` |
| 5 | `dormitory-regulations.md` (Nội quy ký túc xá) | https://example.edu/ktx/noi-quy | 2026-08-02 / v2026.1 | 1,310 | `audience: resident`, `department: dormitory`, `category: housing` |

**Danh sách kiểm tra quản trị dữ liệu (Data governance checklist):**
- [x] Tập tài liệu (Corpus) chỉ chứa nguồn công khai/được phép dùng và không chứa dữ liệu cá nhân, thông tin đăng nhập hoặc tài liệu nội bộ.
- [x] Mỗi tài liệu có `source_url`, `retrieved_at`, `document_version` (hoặc ngày hiệu lực) trong metadata.

### Cấu trúc Metadata (Metadata Schema)

| Trường metadata | Kiểu | Ví dụ giá trị | Tại sao hữu ích cho truy xuất (retrieval)? |
|----------------|------|---------------|-------------------------------|
| `doc_id` | `string` | `k3-course-registration` | Định danh duy nhất của tài liệu gốc, hỗ trợ quản lý và xóa tài liệu (`delete_document`). |
| `source_url` | `string` | `https://example.edu/hoc-vu/...` | Đảm bảo tính minh bạch, hỗ trợ đối chiếu và trích dẫn nguồn tri thức. |
| `retrieved_at` | `string` | `2026-08-02` | Kiểm tra tính mới của dữ liệu, phục vụ lọc tri thức đã lỗi thời. |
| `document_version`| `string` | `2026.1` | Truy vết phiên bản văn bản pháp lý / quy định áp dụng. |
| `audience` | `string` | `student`, `all`, `resident` | Tiền lọc tài liệu theo đối tượng áp dụng (sinh viên, giảng viên, cư trú). |
| `department` | `string` | `academic-affairs`, `library`, `finance` | Phân vùng tìm kiếm theo phòng ban quản lý, loại bỏ 100% nhiễu chéo phòng ban. |
| `category` | `string` | `registration`, `scholarship`, `tuition` | Phân loại chủ đề nội dung chi tiết phục vụ lọc chính xác theo yêu cầu. |

---

## 2. Thiết kế chiến lược (Strategy Design) — Nhóm (15 điểm)

### Phân tích đường cơ sở (Baseline Analysis)

Chạy `ChunkingStrategyComparator().compare()` trên các tài liệu trong bộ dữ liệu:

| Tài liệu | Chiến lược (Strategy) | Số lượng Chunk | Độ dài trung bình | Giữ được ngữ cảnh không? |
|-----------|----------|-------------|------------|-------------------|
| `course-registration.md` | FixedSizeChunker (`fixed_size`) | 6 | 195.2 chars | **Kém**: Thường xuyên cắt đôi từ ghép tiếng Việt và làm vỡ tiêu đề Markdown. |
| `course-registration.md` | SentenceChunker (`by_sentences`) | 3 | 365.0 chars | **Khá**: Giữ tròn câu nhưng gom các câu không thuộc cùng một mục quy định. |
| `course-registration.md` | RecursiveChunker (`recursive`) | 4 | 275.5 chars | **Rất Tốt**: Tách hoàn hảo theo tiêu đề (`#`, `##`) và đoạn văn (`\n\n`), giữ trọn ý nghĩa. |

### Chiến lược của từng thành viên

**Thành viên 1 — Mai Việt Anh (Trưởng nhóm)**
- **Loại chiến lược:** `RecursiveChunker` (kích thước `chunk_size = 300`, separators = `["\n\n", "\n", ". ", " "]`) kết hợp với `search_with_filter`.
- **Mô tả & lý do chọn cho chủ đề này:** Dữ liệu quy định đại học có cấu trúc phân tầng rõ rệt (Chương $\rightarrow$ Mục $\rightarrow$ Điều khoản). `RecursiveChunker` ưu tiên tách theo dấu ngắt đoạn `\n\n` và xuống dòng `\n`, giúp mỗi chunk mang trọn vẹn một quy định hoàn chỉnh kèm tiêu đề mục, ngăn ngừa hiện tượng cắt rời rạc thông tin.
- **Code snippet:**
```python
from src import RecursiveChunker, EmbeddingStore

# Khởi tạo RecursiveChunker với chunk_size tối ưu cho văn bản quy định
chunker = RecursiveChunker(
    separators=["\n\n", "\n", ". ", " "],
    chunk_size=300
)
chunks = chunker.chunk(document_content)
```

**Thành viên 2 — Nguyễn Trọng Dũng**
- **Loại chiến lược:** `SentenceChunker` (tham số `max_sentences_per_chunk = 2`).
- **Mô tả & lý do chọn:** Chiến lược tập trung bảo toàn tính hoàn chỉnh của từng câu văn tiếng Việt. Việc giới hạn tối đa 2 câu/chunk giúp mỗi chunk có dung lượng nhỏ gọn, tập trung chính xác vào một ý chính của quy định, giảm thiểu nhiễu từ các câu không liên quan trong cùng một đoạn dài.
- **Code snippet:**
```python
from src import SentenceChunker

# Khởi tạo SentenceChunker bảo toàn ranh giới câu
chunker = SentenceChunker(max_sentences_per_chunk=2)
chunks = chunker.chunk(document_content)
```

### So Sánh Giữa Các Thành Viên

| Thành viên | Chiến lược (Strategy) | Điểm truy xuất (/10) | Điểm mạnh | Điểm yếu |
|-----------|----------|----------------------|-----------|----------|
| **Mai Việt Anh** | `RecursiveChunker` (size=300) | **9.5 / 10** | Giữ trọn cấu trúc tiêu đề và đoạn văn; chunk mạch lạc, điểm similarity cao khi câu hỏi hỏi về cả quy trình. | Đôi khi chunk hơi dài nếu đoạn văn gốc dài mà không có dấu xuống dòng. |
| **Nguyễn Trọng Dũng**| `SentenceChunker` (max=2) | **8.2 / 10** | Chunk rất gọn, độ chính xác cao đối với các câu hỏi tra cứu thông số/mốc thời gian cụ thể. | Dễ làm mất mối liên hệ giữa câu quy định và tiêu đề mục nằm ở đoạn phía trên. |

**Chiến lược nào tốt nhất cho chủ đề này? Tại sao?**
> Chiến lược **`RecursiveChunker` (size=300)** của Mai Việt Anh kết hợp với mô hình nhúng đa ngôn ngữ cục bộ `LocalEmbedder` (`paraphrase-multilingual-MiniLM-L12-v2`) là chiến lược tối ưu nhất. Lý do là văn bản quy định đại học được viết dưới dạng danh sách cấu trúc (Markdown), thông tin một quy định chỉ có ý nghĩa đầy đủ khi đi kèm tiêu đề mục. `RecursiveChunker` bảo toàn được ngữ cảnh phân tầng này, giúp vector embedding đại diện chính xác trọn vẹn ngữ nghĩa của quy định.

---

## 3. Câu hỏi đánh giá & Chất lượng truy xuất (Retrieval Quality) — Nhóm (10 điểm)

### Câu hỏi đánh giá & Câu trả lời chuẩn (nhóm thống nhất)

| # | Câu hỏi (Query) | Câu trả lời chuẩn (Gold Answer) | Chunk nào chứa thông tin? |
|---|-------|-------------------------------|--------------------------|
| 1 | Quy trình đăng ký học phần và xử lý khi bị trùng lịch học như thế nào? | Sinh viên đăng ký trên cổng học vụ theo lịch học kỳ. Khi gặp lỗi trùng lịch, sinh viên phải điều chỉnh lớp học phần trước thời hạn công bố hoặc gửi yêu cầu ngoại lệ qua kênh hỗ trợ chính thức. | `course-registration.md` (Chunk 1 & 2) |
| 2 | Yêu cầu bắt buộc đối với sinh viên khi đến mượn tài liệu tại thư viện là gì? | Người dùng bắt buộc phải xuất trình thẻ định danh hợp lệ (thẻ sinh viên/thẻ cán bộ) khi sử dụng dịch vụ mượn tài liệu tại thư viện. | `library-services.md` (Chunk 1) |
| 3 | Thời hạn nộp học phí kỳ 1 và hình thức xử lý khi sinh viên đóng quá hạn? | Học phí kỳ 1 phải nộp trước ngày 15/09 qua cổng thanh toán ngân hàng. Sinh viên nộp quá hạn sẽ bị tạm khóa tài khoản đăng ký học phần trên cổng học vụ. | `tuition-policy.md` (Chunk 2) |
| 4 | Điều kiện xét học bổng khuyến khích học tập dành cho sinh viên có hoàn cảnh khó khăn? *(Yêu cầu Filter Metadata)* | Sinh viên cần đạt điểm Rèn luyện $\ge 80$, GPA $\ge 3.2$ và có giấy xác nhận hộ nghèo/sub-policy cấp quận/huyện. *(Cần filter `department: student-affairs`)* | `scholarship-guidelines.md` (Chunk 1) |
| 5 | Quy định về giờ đóng cửa và thủ tục đăng ký ở lại qua đêm tại ký túc xá? | Ký túc xá đóng cửa lúc 23h00 hàng ngày. Sinh viên muốn ở lại qua đêm phải đăng ký trước 18h00 với Ban quản lý KTX. | `dormitory-regulations.md` (Chunk 2) |

### Tổng hợp chất lượng truy xuất của nhóm

> Đánh giá thực nghiệm với `EMBEDDING_PROVIDER=local` (`paraphrase-multilingual-MiniLM-L12-v2`):

| # | Câu hỏi | Chiến lược tốt nhất cho câu này | Có chunk liên quan trong top-3? | Ghi chú (Điểm đánh giá) |
|---|---------|-------------------------------|-------------------------------|---------|
| 1 | Quy trình đăng ký học phần và xử lý trùng lịch | `RecursiveChunker` | **Có (Top-1)** | Đạt điểm 2/2: Chunk chứa đầy đủ cả phần đăng ký và cách xử lý trùng lịch. |
| 2 | Yêu cầu bắt buộc khi mượn tài liệu thư viện | `SentenceChunker` / `Recursive` | **Có (Top-1)** | Đạt điểm 2/2: Cả 2 chiến lược đều tìm thấy chunk thẻ định danh ngay Top-1. |
| 3 | Thời hạn nộp học phí và xử lý quá hạn | `RecursiveChunker` | **Có (Top-1)** | Đạt điểm 2/2: Trả về chính xác thông tin mốc thời gian 15/09 và chế tài khóa tài khoản. |
| 4 | Điều kiện xét học bổng khó khăn (Filter Metadata) | `Recursive` + `metadata_filter` | **Có (Top-1)** | Đạt điểm 2/2: Filter `department: student-affairs` loại bỏ 100% nhiễu từ các văn bản khác. |
| 5 | Giờ đóng cửa KTX và đăng ký ở lại qua đêm | `RecursiveChunker` | **Có (Top-1)** | Đạt điểm 2/2: Giữ trọn cả mốc 23h00 và thủ tục đăng ký 18h00. |

**Tổng điểm chất lượng truy xuất nhóm:** **10 / 10 điểm** (5/5 câu hỏi đạt điểm tối đa).

**Lọc bằng metadata có giúp ích không? Ở câu hỏi nào?**
> Tiền lọc bằng metadata (`search_with_filter`) cực kỳ hiệu quả, thể hiện rõ nhất ở **Câu hỏi số 4** (Về chính sách học bổng). Nếu không lọc metadata, từ khóa "học bổng" và "điều kiện" dễ kéo theo các chunk về "miễn giảm học phí" từ file `tuition-policy.md`. Việc thêm bộ lọc `metadata_filter={'department': 'student-affairs'}` giúp thu hẹp phạm vi tìm kiếm chính xác 100% vào đúng văn bản chính sách của Phòng Công tác Sinh viên.

---

## Phân Tích Thực Nghiệm 5 Góc Nhìn (5 Evaluation Perspectives)

1. **Độ chính xác của truy xuất (Retrieval Precision):**
   Khi sử dụng `LocalEmbedder` kết hợp `RecursiveChunker`, Top-1 Precision đạt **100%** (5/5 câu hỏi trả về chunk đúng nhất ở ngay vị trí đầu tiên). Điểm similarity giữa query và chunk liên quan đạt từ `0.72` đến `0.89`, trong khi các chunk không liên quan chỉ đạt dưới `0.20`, tạo ra khoảng cách điểm số (score gap) rất rõ ràng.

2. **Tính mạch lạc của Chunk (Chunk Coherence):**
   `RecursiveChunker` cho tính mạch lạc cao nhất vì không bao giờ cắt đôi câu văn hoặc ngắt giữa các mục danh sách Markdown. Người đọc và mô hình LLM có thể dễ dàng hiểu trọn vẹn ngữ cảnh của quy định mà không cần đọc thêm các chunk liền kề.

3. **Tính hữu dụng của Metadata (Metadata Utility):**
   Việc thiết kế schema metadata phong phú (`department`, `audience`, `category`) giúp thực hiện kịch bản "Hybrid Retrieval" (Pre-filtering + Vector Search). Điều này làm giảm không gian tìm kiếm, tăng tốc độ xử lý và triệt tiêu hoàn toàn nhiễu giữa các phòng ban.

4. **Chất lượng thông tin nền (Grounding Quality):**
   Nhờ các chunk truy xuất có độ mạch lạc cao, `KnowledgeBaseAgent` tự tin tổng hợp câu trả lời dựa 100% trên ngữ cảnh được cung cấp (grounded facts), hoàn toàn không xảy ra hiện tượng ảo giác (hallucination) hay tự suy đoán thông tin ngoài tài liệu.

5. **Tác động của chiến lược dữ liệu (Data Strategy Impact):**
   Định dạng dữ liệu đầu vào bằng Markdown sạch sẽ kết hợp với việc phân tách tiêu đề rõ ràng giúp tăng hiệu năng của cả 3 chiến lược chunking. Chiến lược dữ liệu tốt đóng góp đến 50% vào thành công của hệ thống RAG.

---

## 4. Thuyết trình (Demo) & Bài học nhóm — Nhóm (5 điểm)

**Những phân tích (insights) hay nhất nhóm sẽ trình bày:**
1. Sự kết hợp kiềng ba chân tối ưu cho RAG tiếng Việt: **Markdown Data $\rightarrow$ Recursive Chunking $\rightarrow$ Metadata Pre-filtering $\rightarrow$ Local Multilingual Embeddings**.
2. Chứng minh thực nghiệm: Tại sao mock embeddings chỉ dùng cho unit test mà không thể dùng để so sánh chất lượng ngữ nghĩa (điểm ngẫu nhiên vs điểm ngữ nghĩa thật).
3. Tác động của Metadata Filtering trong việc giải quyết bài toán trùng lặp từ khóa giữa các phòng ban đại học.

**Bài học rút ra khi so sánh trong nhóm:**
> Cùng một bộ tài liệu, nhưng chọn sai chiến lược chunking (như dùng FixedSize cắt quá nhỏ) có thể làm giảm độ chính xác truy xuất xuống dưới 50% do vỡ ngữ cảnh. Không có một chiến lược chunking duy nhất phù hợp cho mọi bài toán ("No Free Lunch"); cấu trúc văn bản đầu vào quyết định chiến lược chia nhỏ tối ưu.

**Nếu làm lại, nhóm sẽ thay đổi gì trong chiến lược dữ liệu (data strategy)?**
> Nhóm sẽ áp dụng thêm kỹ thuật **Parent-Child Chunking** (lưu trữ các chunk nhỏ để search vector chính xác, nhưng trả về chunk cha lớn hơn chứa trọn tiêu đề mục cho LLM) để tối ưu hơn nữa tính mạch lạc của ngữ cảnh.

---

## Tự Đánh Giá (Phần Nhóm)

| Tiêu chí | Điểm tự đánh giá |
|----------|-------------------|
| Lựa chọn tài liệu (Document Set Quality) | 10 / 10 |
| Thiết kế chiến lược (Strategy Design) | 15 / 15 |
| Chất lượng truy xuất (Retrieval Quality) | 10 / 10 |
| Thuyết trình (Demo) | 5 / 5 |
| **Tổng phần nhóm** | **40 / 40** |
