"""
bench.py — Script chạy benchmark 5 câu hỏi truy vấn HUST cho Lab 07 (K3 Variant).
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
    print("Using LocalEmbedder (sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2)")
except Exception:
    embedder = MockEmbedder()
    print("Using MockEmbedder fallback for benchmark")

data_dir = Path("data/k3_university")
chunker = RecursiveChunker(chunk_size=300)
store = build_knowledge_base(data_dir, embedding_fn=embedder, chunker=chunker)

total_chunks = store.get_collection_size()
print(f"\n==================================================")
print(f"BENCHMARK EXECUTION — Total Chunks Loaded: {total_chunks}")
print(f"==================================================\n")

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

def mock_llm(prompt: str) -> str:
    return "Câu trả lời RAG được sinh ra dựa trên ngữ cảnh HUST."

agent = KnowledgeBaseAgent(store=store, llm_fn=mock_llm)

for item in benchmark_queries:
    q_id = item["id"]
    query = item["query"]
    meta_filter = item["filter"]
    
    print(f"--------------------------------------------------")
    print(f"Query #{q_id}: {query}")
    print(f"Filter: {meta_filter}")
    
    results = store.search_with_filter(query, top_k=3, metadata_filter=meta_filter)
    print(f"Top-3 Retrieved Contexts ({len(results)} found):")
    
    for idx, res in enumerate(results, start=1):
        doc_id = res["metadata"].get("doc_id", "N/A")
        score = res.get("score", 0.0)
        snippet = res.get("content", "").replace("\n", " ")[:120]
        print(f"  [{idx}] Score: {score:.4f} | Doc: {doc_id} | Context: {snippet}...")
        
    answer = agent.answer(query, top_k=3)
    print(f"RAG Agent Answer: {answer}\n")

print("==================================================")
print("BENCHMARK EXECUTION COMPLETED SUCCESSFULLY!")
print("==================================================")
