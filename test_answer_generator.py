
from src.answer_generator import generate_answer

documents = [
    {
        "doc_id": "FEE001",
        "doc_type": "fee",
        "college": "North Valley Medical College",
        "session_year": "2025-26",
        "text": (
            "North Valley Medical College, Haryana. "
            "MBBS annual tuition fee for the 2025-26 "
            "academic session under All India quota is INR 1450000. "
            "Annual hostel fee is INR 180000."
        )
    }
]

parsed_query = {
    "doc_type": "fee",
    "session_year": "2025-26"
}

tests = [
    "What is the tuition fee of North Valley Medical College for 2025-26?",
    "What is the total fee of North Valley Medical College for 2025-26?",
    "What are the fees of North Valley Medical College?"
]

for query in tests:
    answer = generate_answer(
        query=query,
        parsed_query=parsed_query,
        retrieved_documents=documents
    )

    print("\nQUESTION:", query)
    print("ANSWER:", answer)
