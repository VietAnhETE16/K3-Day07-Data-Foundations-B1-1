from typing import Callable

from .store import EmbeddingStore


class KnowledgeBaseAgent:
    """
    An agent that answers questions using a vector knowledge base.

    Retrieval-augmented generation (RAG) pattern:
        1. Retrieve top-k relevant chunks from the store.
        2. Build a prompt with the chunks as context.
        3. Call the LLM to generate an answer.
    """

    def __init__(self, store: EmbeddingStore, llm_fn: Callable[[str], str]) -> None:
        """
        Initialize the agent with a knowledge base store and an LLM generation function.
        """
        self.store = store
        self.llm_fn = llm_fn

    def answer(self, question: str, top_k: int = 3) -> str:
        """
        Answer a question using retrieved context chunks from the vector store.

        Steps:
            1. Retrieve top-k relevant chunks from self.store.
            2. Construct a prompt combining the retrieved context and question.
            3. Pass the prompt to self.llm_fn and return the resulting text response.
        """
        results = self.store.search(question, top_k=top_k)
        context_blocks = [res["content"] for res in results if isinstance(res, dict) and "content" in res]
        context_text = "\n\n".join(context_blocks)

        prompt = (
            f"Context information is below.\n"
            f"---------------------\n"
            f"{context_text}\n"
            f"---------------------\n"
            f"Given the context information and not prior knowledge, answer the question: {question}"
        )

        return self.llm_fn(prompt)

