
import re
from typing import Any


def normalize_query(query: str) -> str:
    """Normalize text without removing meaningful numbers or names."""
    query = query.lower().strip()
    query = re.sub(r"[\t\n]+", " ", query)
    query = re.sub(r"\s+", " ", query)
    return query


def extract_session(query: str) -> str | None:
    """Extract an academic session such as 2026-27."""

    match = re.search(
        r"\b(20\d{2})\s*[-/]\s*(\d{2}|20\d{2})\b",
        query
    )

    if not match:
        return None

    start = int(match.group(1))
    end_text = match.group(2)

    if len(end_text) == 2:
        end = start // 100 * 100 + int(end_text)
        if end <= start:
            end += 100
    else:
        end = int(end_text)

    if end != start + 1:
        return None

    return f"{start}-{str(end)[-2:]}"


def extract_entities(
    query: str,
    documents: list[dict[str, Any]]
) -> dict[str, list[str]]:
    """Identify college and state entities from document metadata."""

    query = normalize_query(query)

    colleges = sorted(
        {
            doc["college"]
            for doc in documents
            if doc.get("college")
        },
        key=len,
        reverse=True
    )

    states = sorted(
        {
            doc["state"]
            for doc in documents
            if doc.get("state")
        },
        key=len,
        reverse=True
    )

    found_colleges = [
        college for college in colleges
        if college.lower() in query
    ]

    found_states = [
        state for state in states
        if state.lower() in query
    ]

    return {
        "colleges": found_colleges,
        "states": found_states
    }


def detect_document_type(query: str) -> str | None:
    """Infer whether the user is asking about fees or bonds."""

    query = normalize_query(query)

    fee_terms = [
        "fee", "fees", "tuition", "hostel",
        "cost", "tuition fee", "mbbs fees"
    ]

    bond_terms = [
        "bond", "service bond", "bond amount",
        "compulsory service", "bond period"
    ]

    has_fee = any(term in query for term in fee_terms)
    has_bond = any(term in query for term in bond_terms)

    if has_fee and has_bond:
        return None

    if has_fee:
        return "fee"

    if has_bond:
        return "bond"

    return None


def detect_scope(
    query: str,
    entities: dict[str, list[str]]
) -> str:

    query = normalize_query(query)

    all_terms = [
        "all colleges", "every college",
        "all medical colleges", "each college",
        "sabhi colleges", "saare colleges"
    ]

    if any(term in query for term in all_terms):
        return "all"

    if entities["colleges"]:
        return "specific"

    if entities["states"]:
        return "filtered"

    return "normal"


def understand_query(
    query: str,
    documents: list[dict[str, Any]]
) -> dict[str, Any]:
    """Convert natural language into structured retrieval metadata."""

    normalized = normalize_query(query)
    entities = extract_entities(normalized, documents)

    return {
        "original_query": query,
        "normalized_query": normalized,
        "session_year": extract_session(normalized),
        "doc_type": detect_document_type(normalized),
        "colleges": entities["colleges"],
        "states": entities["states"],
        "scope": detect_scope(normalized, entities)
    }
