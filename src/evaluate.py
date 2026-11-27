
import json
import re
import sys
from typing import Any
from pathlib import Path

# Allow imports from the src directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from retrieval import HybridRetriever
from query_understanding import understand_query
from answer_generator import generate_answer, numeric_guard


DATASET_PATH = PROJECT_ROOT / "data" / "evaluation_questions.json"
DOCUMENTS_PATH = PROJECT_ROOT / "data" / "documents.json"

REFUSAL_PHRASES = [
    "i cannot provide",
    "i could not find",
    "i cannot find",
    "not enough information",
    "not explicitly state",
    "please specify",
    "cannot give",
    "unable to provide",
]


def load_json(path: Path) -> Any:
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def is_refusal(answer: str) -> bool:
    text = answer.lower()
    return any(phrase in text for phrase in REFUSAL_PHRASES)


def get_citations(answer: str) -> list[str]:
    return re.findall(
        r"\[Source:\s*([A-Za-z0-9_-]+)\]",
        answer,
        flags=re.IGNORECASE
    )


def retrieve_for_question(
    retriever: HybridRetriever,
    query: str
) -> tuple[dict, list[dict]]:

    parsed = understand_query(query, retriever.documents)

    results = retriever.retrieve(
        query=query,
        session_year=parsed.get("session_year"),
        doc_type=parsed.get("doc_type"),
        top_k=len(retriever.documents)
    )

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

    return parsed, results[:5]


def calculate_recall_at_5(retrieved_ids, expected_ids) -> float | None:
    if not expected_ids:
        return None

    relevant_found = set(retrieved_ids) & set(expected_ids)
    return len(relevant_found) / len(set(expected_ids))


def calculate_reciprocal_rank(retrieved_ids, expected_ids) -> float | None:
    if not expected_ids:
        return None

    for rank, doc_id in enumerate(retrieved_ids, start=1):
        if doc_id in expected_ids:
            return 1 / rank

    return 0.0


def main() -> None:
    questions = load_json(DATASET_PATH)
    documents = load_json(DOCUMENTS_PATH)

    documents_by_id = {
        doc["doc_id"]: doc for doc in documents
    }

    retriever = HybridRetriever()

    recall_scores = []
    reciprocal_ranks = []

    total_citations = 0
    relevant_citations = 0

    numeric_checks = 0
    numeric_passes = 0

    refusal_correct = 0
    refusal_total = 0

    failures = []

    for item in questions:
        query = item["query"]
        expected_ids = item["expected_doc_ids"]
        answerable = item["answerable"]

        parsed, retrieved_docs = retrieve_for_question(
            retriever, query
        )

        retrieved_ids = [
            doc["doc_id"] for doc in retrieved_docs
        ]

        # Retrieval metrics are calculated only for answerable questions.
        if answerable:
            recall = calculate_recall_at_5(
                retrieved_ids, expected_ids
            )
            reciprocal_rank = calculate_reciprocal_rank(
                retrieved_ids, expected_ids
            )

            recall_scores.append(recall)
            reciprocal_ranks.append(reciprocal_rank)

        answer = generate_answer(
            query,
            parsed,
            retrieved_docs
        )

        refused = is_refusal(answer)

        # Refusal accuracy: correct decision for both classes.
        refusal_total += 1
        if refused == (not answerable):
            refusal_correct += 1

        # Citation precision: every citation should be relevant
        # to the expected answer for this question.
        citations = get_citations(answer)

        total_citations += len(citations)
        relevant_citations += sum(
            citation in expected_ids for citation in citations
        )

        # Numeric faithfulness: check answers containing numbers.
        # Citation IDs are removed before extracting numbers.
        clean_answer = re.sub(
            r"\[Source:\s*[A-Za-z0-9_-]+\]",
            "",
            answer,
            flags=re.IGNORECASE
        )

        answer_numbers = re.findall(
            r"\d[\d,]*(?:\.\d+)?",
            clean_answer
        )

        if answer_numbers:
            numeric_checks += 1

            cited_docs = [
                documents_by_id[citation]
                for citation in citations
                if citation in documents_by_id
            ]

            if cited_docs and numeric_guard(answer, cited_docs):
                numeric_passes += 1

        # Record useful failures for later inspection.
        retrieval_failed = (
            answerable
            and not (set(retrieved_ids) & set(expected_ids))
        )

        wrong_refusal = refused != (not answerable)

        if retrieval_failed or wrong_refusal:
            failures.append({
                "id": item["id"],
                "query": query,
                "expected_doc_ids": expected_ids,
                "retrieved_doc_ids": retrieved_ids,
                "refused": refused,
                "answerable": answerable,
                "answer": answer[:250]
            })

    recall_at_5 = (
        sum(recall_scores) / len(recall_scores)
        if recall_scores else 0.0
    )

    mrr = (
        sum(reciprocal_ranks) / len(reciprocal_ranks)
        if reciprocal_ranks else 0.0
    )

    citation_precision = (
        relevant_citations / total_citations
        if total_citations else 0.0
    )

    numeric_faithfulness = (
        numeric_passes / numeric_checks
        if numeric_checks else 0.0
    )

    refusal_accuracy = (
        refusal_correct / refusal_total
        if refusal_total else 0.0
    )

    print("\n========== E2 EVALUATION RESULTS ==========\n")
    print(f"{'Metric':<28} {'Score':>12}")
    print("-" * 42)
    print(f"{'Recall@5':<28} {recall_at_5:>11.2%}")
    print(f"{'MRR':<28} {mrr:>11.2%}")
    print(f"{'Citation Precision':<28} {citation_precision:>11.2%}")
    print(f"{'Numeric Faithfulness':<28} {numeric_faithfulness:>11.2%}")
    print(f"{'Refusal Accuracy':<28} {refusal_accuracy:>11.2%}")

    print("\nMetric sample sizes:")
    print(f"Retrieval questions: {len(recall_scores)}")
    print(f"Citations evaluated: {total_citations}")
    print(f"Answers with numbers: {numeric_checks}")
    print(f"Refusal decisions: {refusal_total}")

    print("\n========== FAILURE ANALYSIS ==========\n")

    for failure in failures[:10]:
        print(f"Question ID: {failure['id']}")
        print(f"Query: {failure['query']}")
        print(f"Expected: {failure['expected_doc_ids']}")
        print(f"Retrieved: {failure['retrieved_doc_ids']}")
        print(f"Expected answerable: {failure['answerable']}")
        print(f"System refused: {failure['refused']}")
        print(f"Answer preview: {failure['answer']}")
        print("-" * 60)

    print(f"\nTotal flagged failures: {len(failures)}")

    report = {
        "metrics": {
            "recall_at_5": round(recall_at_5, 4),
            "mrr": round(mrr, 4),
            "citation_precision": round(citation_precision, 4),
            "numeric_faithfulness": round(numeric_faithfulness, 4),
            "refusal_accuracy": round(refusal_accuracy, 4)
        },
        "sample_sizes": {
            "retrieval_questions": len(recall_scores),
            "citations_evaluated": total_citations,
            "answers_with_numbers": numeric_checks,
            "refusal_decisions": refusal_total
        },
        "failure_count": len(failures),
        "failures": failures
    }

    report_path = PROJECT_ROOT / "reports" / "evaluation_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    print(f"\nEvaluation report saved to: {report_path}")


if __name__ == "__main__":
    main()
