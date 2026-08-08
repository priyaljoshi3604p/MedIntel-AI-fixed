"""Retrieves grounded medical guideline snippets relevant to the case."""
from services.rag_service import search


class KnowledgeAgent:
    def __init__(self):
        self.name = "KnowledgeAgent"

    def process(self, query: str) -> dict:
        if not query.strip():
            return {"status": "skipped", "message": "No query terms available", "snippets": []}

        snippets = search(query, top_k=3)
        return {
            "status": "ok",
            "message": f"Retrieved {len(snippets)} guideline snippet(s)",
            "snippets": snippets,
        }
