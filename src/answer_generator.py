
import re
from typing import Any


# Topics that are not covered by the synthetic knowledge base.
UNSUPPORTED_TOPIC_PATTERNS = [
    r"\bscholarship\b",
    r"\bscholarships\b",
    r"\bchhatravritti\b",
    r"\bbritti\b",
    r"\bneet cutoff\b",
    r"\badmission cutoff\b",
    r"\bcutoff\b",
    r"\bcut off\b",
    r"\bclosing rank\b",
    r"\bseat count\b",
    r"\bnumber of seats\b",
    r"\bseats available\b",
    r"\bmess charge\b",
    r"\bmess charges\b",
    r"\bmess fee\b",
    r"\bfood charge\b",
    r"\bcanteen charge\b",
    r"\bseats?\b",
]


# Used to detect a state even if it is not present in our documents.
INDIAN_STATES = [
    "andhra pradesh", "arunachal pradesh", "assam", "bihar",
    "chhattisgarh", "goa", "gujarat", "haryana", "himachal pradesh",
    "jharkhand", "karnataka", "kerala", "madhya pradesh",
    "maharashtra", "manipur", "meghalaya", "mizoram", "nagaland",
    "odisha", "punjab", "rajasthan", "sikkim", "tamil nadu",
    "telangana", "tripura", "uttar pradesh", "uttarakhand",
    "west bengal"
]


def normalize_number(value: str) -> str:
    """Normalize numbers by removing commas."""
    return value.replace(",", "").strip()


def extract_numbers(text: str) -> set[str]:
    """Extract numeric values, including comma-formatted values."""
    matches = re.findall(r"\d[\d,]*(?:\.\d+)?", text)
    return {normalize_number(value) for value in matches}


def extract_field_numbers(text: str) -> dict[str, set[str]]:
    """Extract numerical values associated with known fields."""

    patterns = {
        "tuition": (
            r"(?:tuition fee|tuition)"
            r"[^.\n]{0,120}?"
            r"(?:INR|Rs\.?|₹)\s*([\d,]+)"
        ),
        "hostel": (
            r"(?:hostel fee|hostel charges)"
            r"[^.\n]{0,120}?"
            r"(?:INR|Rs\.?|₹)\s*([\d,]+)"
        ),
        "bond_amount": (
            r"(?:bond amount|bond penalty|penalty amount)"
            r"[^.\n]{0,120}?"
            r"(?:INR|Rs\.?|₹)\s*([\d,]+)"
        ),
        "bond_duration": (
            r"(?:bond duration|service period|bond period)"
            r"[^.\n]{0,80}?"
            r"(\d+)\s*(years?|months?)"
        )
    }

    extracted = {}

    for field, pattern in patterns.items():
        matches = re.findall(pattern, text, flags=re.IGNORECASE)
        values = set()

        for match in matches:
            if isinstance(match, tuple):
                value = normalize_number(match[0])
                unit = match[1].lower()
                values.add(value + unit)
            else:
                values.add(normalize_number(match))

        extracted[field] = values

    return extracted


def numeric_guard(
    answer: str,
    cited_documents: list[dict[str, Any]]
) -> bool:
    """
    Check numerical claims against cited evidence.
    Includes general and known-field numerical validation.
    """

    clean_answer = re.sub(
        r"\[Source:\s*[A-Za-z0-9_-]+\]",
        "",
        answer,
        flags=re.IGNORECASE
    )

    evidence = " ".join(
        doc.get("text", "")
        for doc in cited_documents
    )

    # General numerical validation.
    answer_numbers = extract_numbers(clean_answer)
    evidence_numbers = extract_numbers(evidence)

    if not answer_numbers.issubset(evidence_numbers):
        return False

    # Field-aware validation.
    answer_fields = extract_field_numbers(clean_answer)
    evidence_fields = extract_field_numbers(evidence)

    for field, answer_values in answer_fields.items():
        if not answer_values.issubset(evidence_fields[field]):
            return False

    return True


def find_requested_state(query: str) -> str | None:
    """Find an explicitly mentioned Indian state in the query."""

    normalized_query = query.lower()

    for state in INDIAN_STATES:
        pattern = r"\b" + re.escape(state) + r"\b"

        if re.search(pattern, normalized_query):
            return state

    return None


def is_unsupported_topic(query: str) -> bool:
    """Identify requests for information outside the dataset."""

    normalized_query = query.lower()

    return any(
        re.search(pattern, normalized_query)
        for pattern in UNSUPPORTED_TOPIC_PATTERNS
    )


def generate_answer(
    query: str,
    parsed_query: dict[str, Any],
    retrieved_documents: list[dict[str, Any]]
) -> str:

    # 1. Refuse topics not covered by the knowledge base.
    if is_unsupported_topic(query):
        return (
            "I could not find this information in the available "
            "documents. The knowledge base currently does not "
            "contain the requested scholarship, cutoff, seat-count "
            "or mess-charge details."
        )

    # 2. Fee questions require an academic session.
    if (
        parsed_query.get("doc_type") == "fee"
        and parsed_query.get("session_year") is None
    ):
        return (
            "Please specify the academic session "
            "(2025-26 or 2026-27)."
        )

    # 3. Refuse when retrieval found no evidence.
    if not retrieved_documents:
        return (
            "I could not find sufficient supporting "
            "information in the available documents."
        )

    documents = list(retrieved_documents)

    # 4. Enforce the requested document type.
    doc_type = parsed_query.get("doc_type")

    if doc_type:
        documents = [
            doc for doc in documents
            if doc.get("doc_type") == doc_type
        ]

    # 5. Enforce the requested academic session.
    session = parsed_query.get("session_year")

    if session:
        documents = [
            doc for doc in documents
            if doc.get("session_year") == session
        ]

    # 6. Enforce the requested college.
    colleges = parsed_query.get("colleges", [])

    if colleges:
        documents = [
            doc for doc in documents
            if doc.get("college") in colleges
        ]

    # 7. Enforce the requested state.
    requested_state = find_requested_state(query)

    if requested_state:
        documents = [
            doc for doc in documents
            if doc.get("state", "").lower() == requested_state
        ]

    else:
        states = parsed_query.get("states", [])

        if states:
            documents = [
                doc for doc in documents
                if doc.get("state") in states
            ]

    # 8. Ignore inactive documents.
    documents = [
        doc for doc in documents
        if doc.get("status", "active").lower() == "active"
    ]

    if not documents:
        return (
            "I could not find a document supporting this "
            "information for the requested college, state "
            "or academic session."
        )

    # 9. Do not invent a combined total from separate fee fields.
    total_keywords = [
        "total fee",
        "total fees",
        "combined fee",
        "combined fees",
        "overall fee",
        "overall fees",
        "grand total",
        "total cost",
        "total amount",
        "in total",
    ]

    normalized_query = query.lower()

    asks_for_total = any(
        keyword in normalized_query
        for keyword in total_keywords
    )

    if asks_for_total and doc_type == "fee":
        return (
            "The retrieved documents provide tuition and hostel "
            "fees separately, but do not explicitly state the "
            "requested total fees. To avoid providing unsupported "
            "numerical information, I cannot give total fee figures. "
            "I can provide the separately documented fee details."
        )

    # 10. For a normal specific query, use the top relevant document.
    # For an explicit all-colleges query, retain all matching documents.
    if parsed_query.get("scope") != "all":
        documents = documents[:1]

    # 11. Build an answer using only the selected evidence.
    parts = [
        "Here is the information found in the available documents:"
    ]

    for doc in documents:
        parts.append(
            f"\n{doc.get('text', '')} "
            f"[Source: {doc.get('doc_id', 'Unknown')}]"
        )

    answer = "\n".join(parts)

    # 12. Validate all numerical claims before returning the answer.
    if not numeric_guard(answer, documents):
        return (
            "I cannot provide this answer because a numerical "
            "claim could not be verified against the cited documents."
        )

    return answer
