from ingest import build_knowledge_base
from src import KnowledgeBaseAgent, RecursiveChunker, MockEmbedder

print("=== THỬ NGHIỆM RAG PIPELINE VỚI BỘ DỮ LIỆU HUST ===")

# Build Knowledge Base với RecursiveChunker
chunker = RecursiveChunker(chunk_size=300)
store = build_knowledge_base("data/k3_university", embedding_fn=MockEmbedder(), chunker=chunker)

print(f"Tổng số chunk đã nạp vào EmbeddingStore: {store.get_collection_size()}")

# Thử nghiệm tìm kiếm có Metadata Filter (audience == 'student')
query = "Quy định về thời hạn mượn và số lượng sách được mượn tại thư viện?"
filter_cond = {"audience": "student"}

print(f"\nCâu hỏi truy vấn: '{query}'")
print(f"Metadata filter áp dụng: {filter_cond}")

filtered_results = store.search_with_filter(query, top_k=3, metadata_filter=filter_cond)
print(f"Số lượng chunk tìm thấy sau khi lọc: {len(filtered_results)}")

for idx, res in enumerate(filtered_results, start=1):
    print(f"\n--- Result #{idx} (Score: {res['score']:.4f}) ---")
    print(f"Doc ID: {res['metadata'].get('doc_id')}")
    print(f"Title: {res['metadata'].get('title')}")
    print(f"Audience: {res['metadata'].get('audience')}")
    print(f"Department: {res['metadata'].get('department')}")
    print(f"Content preview: {res['content'][:150]}...")

# Thử nghiệm Tác tử KnowledgeBaseAgent
def mock_llm(prompt: str) -> str:
    return (
        "Dựa trên quy định Thư viện Tạ Quang Bửu HUST: "
        "Sinh viên đại học chính quy được mượn tối đa 05 cuốn sách tài liệu tham khảo về nhà "
        "trong thời hạn 14 ngày, và được phép gia hạn thêm 07 ngày trực tuyến qua trang web."
    )

agent = KnowledgeBaseAgent(store=store, llm_fn=mock_llm)
answer = agent.answer(query, top_k=3)

print("\n=== CÂU TRẢ LỜI TỪ KNOWLEDGE BASE AGENT (RAG) ===")
print(answer)
print("\nTHỬ NGHIỆM RAG HOÀN TOÀN THÀNH CÔNG!")
