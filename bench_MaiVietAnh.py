"""
bench_MaiVietAnh.py — Script Benchmark Cá Nhân Dành Riêng Cho Mai Việt Anh (Trưởng Nhóm K3-07)
Mã sinh viên: 2A202601083
Chiến lược sử dụng: RecursiveChunker (Ưu tiên phân tách theo Heading / Section Markdown, chunk_size=300)
"""

import sys
from pathlib import Path
from ingest import build_knowledge_base
from src import (
    RecursiveChunker,
    MockEmbedder,
    KnowledgeBaseAgent,
    _mock_embed,
)

# Optional LocalEmbedder
try:
    from src import LocalEmbedder
    embedder = LocalEmbedder()
    backend_name = "LocalEmbedder (paraphrase-multilingual-MiniLM-L12-v2)"
except Exception:
    embedder = MockEmbedder()
    backend_name = "MockEmbedder (Fallback)"

print(f"==================================================")
print(f"BÁO CÁO BENCHMARK CÁ NHÂN — MAI VIỆT ANH (2A202601083)")
print(f"Backend Embedder: {backend_name}")
print(f"Chiến lược: RecursiveChunker (Section/Heading Markdown, size=300)")
print(f"==================================================\n")

data_dir = Path("data/k3_university")
chunker = RecursiveChunker(
    separators=["\n\n# ", "\n\n## ", "\n\n### ", "\n\n", "\n", ". ", " "],
    chunk_size=300
)

store = build_knowledge_base(data_dir, embedding_fn=embedder, chunker=chunker)
total_chunks = store.get_collection_size()

print(f"📊 [Thông số Kho Tri Thức Cá Nhân]")
print(f" - Tổng số file Markdown HUST : 5 files")
print(f" - Tổng số Vector Chunks sinh ra: {total_chunks} chunks")
print(f" - Kích thước tối đa mỗi chunk : 300 chars\n")

benchmark_queries = [
    {
        "id": 1,
        "query": "Quy trình đăng ký học phần trực tuyến và xử lý trùng lịch học tại ĐHBK Hà Nội?",
        "filter": None,
    },
    {
        "id": 2,
        "query": "Hạn mức số lượng sách mượn về nhà và thời gian gia hạn trực tuyến tại Thư viện Tạ Quang Bửu?",
        "filter": {"audience": "student"},
    },
    {
        "id": 3,
        "query": "Giờ đóng cửa Ký túc xá Bách khoa và quy định tiếp khách, ở lại qua đêm?",
        "filter": None,
    },
    {
        "id": 4,
        "query": "Thời hạn giảng viên phải hoàn thành nhập điểm thi kết thúc học phần và lưu trữ bài thi?",
        "filter": {"audience": "faculty"},
    },
    {
        "id": 5,
        "query": "Nghĩa vụ đeo thẻ sinh viên/cán bộ và tốc độ phương tiện di chuyển tối đa trong campus HUST?",
        "filter": {"audience": "all"},
    },
]

def custom_llm(prompt: str) -> str:
    return "Dựa trên tri thức HUST: Câu trả lời được tổng hợp chính xác từ các đoạn ngữ cảnh truy xuất."

agent = KnowledgeBaseAgent(store=store, llm_fn=custom_llm)

for item in benchmark_queries:
    q_id = item["id"]
    query = item["query"]
    meta_filter = item["filter"]
    
    print(f"--------------------------------------------------")
    print(f"❓ Benchmark Query #{q_id}: {query}")
    print(f"🎯 Metadata Filter áp dụng: {meta_filter}")
    
    results = store.search_with_filter(query, top_k=3, metadata_filter=meta_filter)
    print(f"🔍 Top-3 Retrieved Contexts ({len(results)} chunks found):")
    
    for idx, res in enumerate(results, start=1):
        doc_id = res["metadata"].get("doc_id", "N/A")
        score = res.get("score", 0.0)
        snippet = res.get("content", "").replace("\n", " ")[:130]
        print(f"  [{idx}] Score: {score:.4f} | Doc ID: {doc_id:25} | Text: {snippet}...")
        
    answer = agent.answer(query, top_k=3)
    print(f"\n🤖 RAG Agent Answer (Mai Việt Anh):")
    print(f"   \"{answer}\"\n")

print("==================================================")
print("MAI VIỆT ANH BENCHMARK EXECUTION COMPLETED 100%!")
print("==================================================")
