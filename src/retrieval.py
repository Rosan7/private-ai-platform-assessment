
import json
import re
from pathlib import Path
from typing import Any

import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "documents.json"

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

RRF_K = 60


def tokenize(text: str) -> list[str]:
    """Convert text into lowercase word tokens."""
    return re.findall(r"\b[\w-]+\b", text.lower())


def load_documents() -> list[dict[str, Any]]:
    """Load the synthetic knowledge-base documents."""
    with DATA_PATH.open("r", encoding="utf-8") as file:
        documents = json.load(file)

    return documents


def detect_query_scope(
    query: str,
    documents: list[dict[str, Any]]
) -> tuple[str, list[str]]:
    """
    Detect whether the user asks about:
    - all colleges
    - specific colleges
    - a state-level subset
    """

    query_lower = query.lower()

    college_names = sorted(
        {
            document["college"]
            for document in documents
            if document.get("college")
        },
        key=len,
        reverse=True
    )

    mentioned_colleges = [
        college
        for college in college_names
        if college.lower() in query_lower
    ]

    all_keywords = [
        "all colleges",
        "every college",
        "all medical colleges",
        "each college",
        "compare all",
        "sabhi colleges",
        "saare colleges"
    ]

    if any(keyword in query_lower for keyword in all_keywords):
        return "all", college_names

    if mentioned_colleges:
        return "specific", mentioned_colleges

    # State-level queries
    states = sorted(
        {
            document["state"]
            for document in documents
            if document.get("state")
        },
        key=len,
        reverse=True
    )

    mentioned_states = [
        state for state in states
        if state.lower() in query_lower
    ]

    if mentioned_states:
        return "filtered", mentioned_states

    return "normal", []



class HybridRetriever:
    """BM25 + dense retrieval combined using Reciprocal Rank Fusion."""

    def __init__(self) -> None:
        self.documents = load_documents()

        if not self.documents:
            raise ValueError("Knowledge base is empty.")

        self.model = SentenceTransformer(MODEL_NAME)

        self.document_texts = [
            document["text"] for document in self.documents
        ]

        tokenized_corpus = [
            tokenize(text) for text in self.document_texts
        ]

        self.bm25 = BM25Okapi(tokenized_corpus)

        self.document_embeddings = self.model.encode(
            self.document_texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        print(f"Loaded {len(self.documents)} documents.")
        print("Hybrid retrieval engine initialized.")
    

    def retrieve_for_query(
        self,
        query: str,
        session_year: str | None = None,
        doc_type: str | None = None,
        top_k: int = 5
    ) -> list[dict[str, Any]]:

        scope, entities = detect_query_scope(
            query,
            self.documents
        )

        # First apply academic session, document type and status.
        eligible = [
            document for document in self.documents
            if (
                session_year is None
                or document.get("session_year") == session_year
            )
            and (
                doc_type is None
                or document.get("doc_type") == doc_type
            )
            and document.get("status") == "active"
        ]

        # Select all relevant colleges or a specific subset.
        if scope == "all":
            eligible = [
                document for document in eligible
                if document.get("college") is not None
            ]

        elif scope == "specific":
            eligible = [
                document for document in eligible
                if document.get("college") in entities
            ]

        elif scope == "filtered":
            eligible = [
                document for document in eligible
                if document.get("state") in entities
            ]

        # All-college and entity queries should not be truncated
        # to five records.
        if scope in ("all", "specific", "filtered"):
            result_limit = len(eligible)
        else:
            result_limit = top_k

        if not eligible:
            return []

        # Reuse the existing hybrid ranking, restricted to eligible docs.
        allowed_ids = {document["doc_id"] for document in eligible}

        results = self.retrieve(
            query=query,
            session_year=session_year,
            doc_type=doc_type,
            top_k=len(self.documents)
        )

        results = [
            result for result in results
            if result["doc_id"] in allowed_ids
        ]

        return results[:result_limit]


    def retrieve(
        self,
        query: str,
        session_year: str | None = None,
        doc_type: str | None = None,
        top_k: int = 5
    ) -> list[dict[str, Any]]:
        """
        Retrieve relevant documents.

        Filters are applied before ranking so documents from
        another academic session cannot enter the result set.
        """

        allowed_indices = [
            index
            for index, document in enumerate(self.documents)
            if (
                session_year is None
                or document.get("session_year") == session_year
            )
            and (
                doc_type is None
                or document.get("doc_type") == doc_type
            )
            and document.get("status") == "active"
        ]

        if not allowed_indices:
            return []

        # BM25 keyword ranking
        query_tokens = tokenize(query)
        bm25_scores = self.bm25.get_scores(query_tokens)

        bm25_ranking = sorted(
            allowed_indices,
            key=lambda index: bm25_scores[index],
            reverse=True
        )

        # Dense semantic ranking
        query_embedding = self.model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True
        )[0]

        dense_scores = np.dot(
            self.document_embeddings,
            query_embedding
        )

        dense_ranking = sorted(
            allowed_indices,
            key=lambda index: dense_scores[index],
            reverse=True
        )

        # Reciprocal Rank Fusion
        rrf_scores: dict[int, float] = {}

        for ranking in (bm25_ranking, dense_ranking):
            for rank, document_index in enumerate(ranking, start=1):
                rrf_scores[document_index] = (
                    rrf_scores.get(document_index, 0.0)
                    + 1.0 / (RRF_K + rank)
                )

        final_ranking = sorted(
            rrf_scores,
            key=rrf_scores.get,
            reverse=True
        )

        results = []

        for index in final_ranking[:top_k]:
            document = self.documents[index]

            results.append({
                **document,
                "bm25_score": float(bm25_scores[index]),
                "dense_score": float(dense_scores[index]),
                "rrf_score": float(rrf_scores[index])
            })

        return results


if __name__ == "__main__":
    retriever = HybridRetriever()

    question = (
        "What is the annual MBBS tuition fee at "
        "North Valley Medical College?"
    )

    results = retriever.retrieve_for_query(
        query=question,
        session_year="2025-26",
        doc_type="fee",
        top_k=5
    )

    print("\nQuestion:", question)
    print("\nRetrieved documents:")

    for result in results:
        print(
            f"\nDocument: {result['doc_id']}"
            f"\nCollege: {result['college']}"
            f"\nSession: {result['session_year']}"
            f"\nRRF score: {result['rrf_score']:.5f}"
            f"\nText: {result['text']}"
        )
