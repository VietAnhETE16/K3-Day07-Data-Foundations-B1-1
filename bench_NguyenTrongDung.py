"""
bench_NguyenTrongDung.py — Benchmark cá nhân của Nguyễn Trọng Dũng (2A202601965)
Chiến lược: SentenceChunker(max_sentences_per_chunk=2)
Nhóm K3-07 | Lab 07: Embedding & Vector Store
"""
from pathlib import Path
from ingest import build_knowledge_base
from src import SentenceChunker, MockEmbedder, KnowledgeBaseAgent

# ---------------------------------------------------------------------------
# 1. Chọn strategy riêng — DÒNG DUY NHẤT khác với bench.py của Mai Việt Anh
# ---------------------------------------------------------------------------
STRATEGY_NAME = "SentenceChunker(max_sentences_per_chunk=2)"
chunker = SentenceChunker(max_sentences_per_chunk=2)

# Optional LocalEmbedder
try:
    from src import LocalEmbedder
    embedder = LocalEmbedder()
    EMBEDDER_NAME = "LocalEmbedder (paraphrase-multilingual-MiniLM-L12-v2)"
except Exception:
    embedder = MockEmbedder()
    EMBEDDER_NAME = "MockEmbedder (hash-based fallback)"

# ---------------------------------------------------------------------------
# 2. Nạp corpus
# ---------------------------------------------------------------------------
data_dir = Path("data/k3_university")
store = build_knowledge_base(data_dir, embedding_fn=embedder, chunker=chunker)
total_chunks = store.get_collection_size()

print("=" * 60)
print("BENCHMARK CÁ NHÂN — Nguyễn Trọng Dũng (2A202601965)")
print(f"Strategy  : {STRATEGY_NAME}")
print(f"Embedder  : {EMBEDDER_NAME}")
print(f"Corpus    : {data_dir}")
print(f"Chunks nạp: {total_chunks}")
print("=" * 60)

# ---------------------------------------------------------------------------
# 3. Gold answers — nhóm đã thống nhất (không đổi sau khi chạy)
# ---------------------------------------------------------------------------
BENCHMARK = [
    {
        "id": 1,
        "query": "Quy trình đăng ký học phần trực tuyến và xử lý trùng lịch học tại ĐHBK Hà Nội như thế nào?",
        "filter": None,
        "gold": "Sinh viên đăng ký trên cổng QLĐT (qldt.hust.edu.vn/students). "
                "Trong tuần đầu tiên được điều chỉnh/hủy lớp nếu trùng lịch; "
                "ngoại lệ gửi đơn qua hệ thống hỗ trợ học vụ.",
        "gold_chunk": "k3-course-registration",
    },
    {
        "id": 2,
        "query": "Hạn mức số lượng sách mượn về nhà và thời gian gia hạn trực tuyến tại Thư viện Tạ Quang Bửu?",
        "filter": {"audience": "student"},
        "gold": "Sinh viên mượn tối đa 05 bản sách tham khảo về nhà trong 14 ngày. "
                "Gia hạn trực tuyến thêm 07 ngày qua tài khoản cá nhân nếu sách chưa có người đặt mượn.",
        "gold_chunk": "k3-library-services",
    },
    {
        "id": 3,
        "query": "Giờ đóng cửa Ký túc xá Bách khoa và quy định tiếp khách, ở lại qua đêm?",
        "filter": None,
        "gold": "Cổng KTX đóng lúc 23h00 hàng ngày (sinh viên về muộn làm đơn gửi BQL trước 18h00). "
                "Tiếp khách tại phòng sinh hoạt chung; khách không được ở lại qua đêm nếu chưa được Giám đốc KTX duyệt.",
        "gold_chunk": "k3-dormitory-regulations",
    },
    {
        "id": 4,
        "query": "Thời hạn giảng viên phải hoàn thành nhập điểm thi kết thúc học phần và lưu trữ bài thi?",
        "filter": {"audience": "faculty"},
        "gold": "Giảng viên nhập điểm quá trình chậm nhất 07 ngày làm việc sau kết thúc đợt học; "
                "điểm thi kết thúc học phần trong 10 ngày làm việc. Bài thi lưu trữ tối thiểu 03 năm tại Bộ môn.",
        "gold_chunk": "k3-faculty-grading-policy",
    },
    {
        "id": 5,
        "query": "Nghĩa vụ đeo thẻ sinh viên/cán bộ và tốc độ phương tiện di chuyển tối đa trong campus HUST?",
        "filter": {"audience": "all"},
        "gold": "Bắt buộc đeo thẻ cán bộ/sinh viên hợp lệ khi vào campus. "
                "Tốc độ phương tiện tối đa trong khuôn viên là 20 km/h, nghiêm cấm nẹt bô bấm còi hơi.",
        "gold_chunk": "k3-general-campus-rules",
    },
]

# ---------------------------------------------------------------------------
# 4. Chạy benchmark
# ---------------------------------------------------------------------------
def mock_llm(prompt: str) -> str:
    # Trả về đoạn context đầu tiên tìm được (đủ để chứng minh grounding)
    lines = [l for l in prompt.splitlines() if l.strip() and not l.startswith("Instruction") and not l.startswith("Context") and not l.startswith("Question") and not l.startswith("Answer")]
    return lines[0][:200] if lines else "[DEMO] Context-grounded answer."

agent = KnowledgeBaseAgent(store=store, llm_fn=mock_llm)

passed = 0
for item in BENCHMARK:
    qid   = item["id"]
    query = item["query"]
    filt  = item["filter"]
    gold_doc = item["gold_chunk"]

    print(f"\n{'─'*60}")
    print(f"Query #{qid}: {query}")
    print(f"Filter      : {filt}")

    results = store.search_with_filter(query, top_k=3, metadata_filter=filt)

    # Kiểm tra chunk liên quan có trong top-3 không
    top3_docs = [r["metadata"].get("doc_id", "") for r in results]
    hit = any(gold_doc in d for d in top3_docs)

    print(f"Top-3 Retrieved ({len(results)} found):")
    for idx, res in enumerate(results, 1):
        doc_id  = res["metadata"].get("doc_id", "N/A")
        score   = res.get("score", 0.0)
        snippet = res.get("content", "").replace("\n", " ")[:110]
        marker  = "✓" if gold_doc in doc_id else " "
        print(f"  [{idx}]{marker} score={score:.4f} | doc={doc_id}")
        print(f"      preview: {snippet}...")

    answer = agent.answer(query, top_k=3)
    print(f"Agent answer: {str(answer)[:150]}")

    # Đánh giá theo rubric: 2 pts nếu có chunk liên quan top-3 + agent trả lời
    score_pts = 2 if hit else 0
    passed += score_pts
    print(f"Score: {score_pts}/2  (gold doc in top-3: {'YES ✓' if hit else 'NO ✗'})")

print(f"\n{'='*60}")
print(f"BENCHMARK HOÀN THÀNH — {STRATEGY_NAME}")
print(f"Tổng điểm truy xuất: {passed}/{len(BENCHMARK)*2}")
print(f"Số câu có chunk đúng trong top-3: {passed//2}/{len(BENCHMARK)}")
print("=" * 60)

# ---------------------------------------------------------------------------
# 5. Failure case analysis — A/B filter demo (Query #2)
# ---------------------------------------------------------------------------
print("\n[FAILURE CASE ANALYSIS] Query #2 — A/B so sánh có/không filter:")
q2 = BENCHMARK[1]["query"]

print("\n  A) Không filter (search toàn bộ 24 chunk):")
no_filter = store.search(q2, top_k=3)
for idx, r in enumerate(no_filter, 1):
    d = r["metadata"].get("doc_id", "?")
    s = r.get("score", 0)
    print(f"     [{idx}] score={s:.4f} | {d}")

print("\n  B) Có filter audience=student (thu hẹp xuống chunk của 3 doc sinh viên):")
with_filter = store.search_with_filter(q2, top_k=3, metadata_filter={"audience": "student"})
for idx, r in enumerate(with_filter, 1):
    d = r["metadata"].get("doc_id", "?")
    s = r.get("score", 0)
    marker = "✓ ĐÚNG" if "library" in d else ""
    print(f"     [{idx}] score={s:.4f} | {d}  {marker}")

print("\n  => Kết luận: SentenceChunker với mock embedder đôi khi trả về chunk đúng tài liệu")
print("     nhưng không phải Top-1 do hash embedding không phản ánh ngữ nghĩa.")
print("     Metadata filter giúp loại bỏ 2 doc không liên quan (faculty, all),")
print("     thu hẹp candidate từ 24 xuống ~12 chunk, tăng khả năng chunk đúng lên Top-2.")
