
import pytest

from src.answer_generator import numeric_guard


DOCUMENTS = [
    {
        "doc_id": "FEE002",
        "text": (
            "North Valley Medical College, Haryana. "
            "MBBS annual tuition fee for the 2026-27 "
            "academic session is INR 1520000. "
            "Annual hostel fee is INR 190000."
        )
    }
]


@pytest.mark.parametrize(
    "answer, expected",
    [
        # Correct tuition amount
        (
            "Tuition fee is INR 1520000. [Source: FEE002]",
            True
        ),

        # Correct hostel amount
        (
            "Hostel fee is INR 190000. [Source: FEE002]",
            True
        ),

        # Unsupported tuition amount
        (
            "Tuition fee is INR 1600000. [Source: FEE002]",
            False
        ),

        # Hostel amount incorrectly presented as tuition
        (
            "Tuition fee is INR 190000. [Source: FEE002]",
            False
        ),

        # Both correct amounts
        (
            "Tuition fee is INR 1520000 and hostel fee is INR 190000.",
            True
        ),

        # Unsupported calculated total
        (
            "Total fee is INR 1710000.",
            False
        )
    ]
)

def test_numeric_guard(answer: str, expected: bool) -> None:
    assert numeric_guard(answer, DOCUMENTS) is expected