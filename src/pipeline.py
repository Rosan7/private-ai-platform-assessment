
from typing import Any

from src.retrieval import HybridRetriever
from src.query_understanding import understand_query
from src.answer_generator import generate_answer


class PrivateAIPlatform:
    def __init__(self) -> None:
        self.retriever = HybridRetriever()
        self.documents = self.retriever.documents

    def answer_question(self, query: str) -> dict[str, Any]:

        # 1. Understand the query
        parsed = understand_query(query, self.documents)

        # 2. Ask for session when fee data could be ambiguous
        if (
            parsed.get("doc_type") == "fee"
            and parsed.get("session_year") is None
        ):
            return {
                "query": query,
                "parsed": parsed,
                "sources": [],
                "answer": (
                    "Please specify the academic session "
                    "(2025-26 or 2026-27)."
                )
            }

        # 3. Retrieve documents
        scope = parsed.get("scope")
        top_k = len(self.documents) if scope in ("all", "specific", "filtered") else 5

        results = self.retriever.retrieve(
            query=query,
            session_year=parsed.get("session_year"),
            doc_type=parsed.get("doc_type"),
            top_k=top_k
        )

        # 4. Enforce entity scope before generating an answer
        colleges = parsed.get("colleges", [])
        states = parsed.get("states", [])

        if colleges:
            results = [
                doc for doc in results
                if doc.get("college") in colleges
            ]

        elif states:
            results = [
                doc for doc in results
                if doc.get("state") in states
            ]

        # 5. Generate a grounded answer
        answer = generate_answer(query, parsed, results)

        return {
            "query": query,
            "parsed": parsed,
            "sources": [doc.get("doc_id") for doc in results],
            "answer": answer
        }


if __name__ == "__main__":
    platform = PrivateAIPlatform()

    while True:
        question = input("\nAsk a question (or type 'exit'): ").strip()

        if question.lower() == "exit":
            break

        result = platform.answer_question(question)

        print("\nANSWER:")
        print(result["answer"])

        print("\nCITED SOURCE IDS:")
        print(result["sources"])
