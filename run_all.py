
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"

sys.path.insert(0, str(SRC_DIR))

from pipeline import PrivateAIPlatform


def run_e1_demo() -> None:
    print("\n" + "=" * 65)
    print("E1 — PRIVATE DOCUMENT RAG DEMONSTRATION")
    print("=" * 65)

    platform = PrivateAIPlatform()

    query = (
        "What is the tuition fee of North Valley Medical College "
        "for the 2026-27 session?"
    )

    result = platform.answer_question(query)

    print("\nQUESTION:")
    print(query)

    print("\nANSWER:")
    print(result["answer"])

    print("\nCITED SOURCE IDS:")
    print(result["sources"])


def run_command(description: str, command: list[str]) -> None:
    print("\n" + "=" * 65)
    print(description)
    print("=" * 65)

    subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        check=True
    )


def main() -> None:
    print("\nPRIVATE AI PLATFORM — COMPLETE PROJECT RUN")

    # E1: Retrieval and grounded answer demonstration
    run_e1_demo()

    # E2: Evaluation metrics and failure analysis
    run_command(
        "E2 — RETRIEVAL AND ANSWER EVALUATION",
        [sys.executable, "src/evaluate.py"]
    )

    # E3: Doctor ranking
    run_command(
        "E3 — DOCTOR RESUME MATCHING",
        [sys.executable, "src/resume_matcher.py"]
    )

    # E3: Fairness evaluation
    run_command(
        "E3 — FAIRNESS REPORT",
        [sys.executable, "src/fairness_report.py"]
    )

    # E4: Automated unit tests
    run_command(
        "E4 — AUTOMATED TEST SUITE",
        [sys.executable, "-m", "pytest", "-v"]
    )

    print("\n" + "=" * 65)
    print("PROJECT EXECUTION COMPLETED SUCCESSFULLY")
    print("=" * 65)

    print("\nGenerated reports:")
    print(" - reports/evaluation_report.json")
    print(" - reports/resume_rankings.json")
    print(" - reports/fairness_report.json")


if __name__ == "__main__":
    main()
