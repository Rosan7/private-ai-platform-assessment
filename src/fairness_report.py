
import json
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RANKINGS_PATH = PROJECT_ROOT / "reports" / "resume_rankings.json"
OUTPUT_PATH = PROJECT_ROOT / "reports" / "fairness_report.json"


def load_json(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def calculate_group_rates(
    rankings: list[dict[str, Any]],
    top_n: int = 10
) -> dict[str, Any]:

    groups: dict[str, dict[str, int]] = {}

    for job in rankings:
        # Diagnostic top 10 from all applicants, not the eligible shortlist.
        selected_ids = {
            candidate["doctor_id"]
            for candidate in job["all_candidate_rankings"][:top_n]
        }

        for candidate in job["all_candidate_rankings"]:
            group = candidate["gender"]

            if group not in groups:
                groups[group] = {
                    "applicant_job_instances": 0,
                    "selected_instances": 0
                }

            groups[group]["applicant_job_instances"] += 1

            if candidate["doctor_id"] in selected_ids:
                groups[group]["selected_instances"] += 1

    for group, values in groups.items():
        denominator = values["applicant_job_instances"]
        selected = values["selected_instances"]

        values["selection_rate_percent"] = round(
            selected / denominator * 100, 2
        ) if denominator else 0.0

    rates = [
        values["selection_rate_percent"]
        for values in groups.values()
        if values["selection_rate_percent"] > 0
    ]

    if len(rates) >= 2:
        selection_rate_ratio = round(min(rates) / max(rates), 3)
    else:
        selection_rate_ratio = None

    return {
        "method": (
            "Diagnostic comparison of the top 10 candidates in each "
            "full 30-person ranking. This is not the eligible shortlist."
        ),
        "groups": groups,
        "minimum_to_maximum_selection_rate_ratio": selection_rate_ratio,
        "caution": (
            "Synthetic data only. The ratio is a screening diagnostic, "
            "not proof of fairness or a legal compliance determination."
        )
    }


def main() -> None:
    rankings = load_json(RANKINGS_PATH)
    report = calculate_group_rates(rankings)

    actual_shortlists = []

    for job in rankings:
        actual_shortlists.append({
            "job_id": job["job_id"],
            "job_title": job["job_title"],
            "eligible_applicants": job["eligible_applicants"],
            "shortlisted_count": job["shortlisted_count"]
        })

    report["actual_eligible_shortlists"] = actual_shortlists

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    print("\nFAIRNESS REPORT")
    print("=" * 55)

    for group, values in report["groups"].items():
        print(
            f"{group}: "
            f"{values['selected_instances']} selected out of "
            f"{values['applicant_job_instances']} applications "
            f"({values['selection_rate_percent']}%)"
        )

    print(
        "\nMinimum-to-maximum selection-rate ratio:",
        report["minimum_to_maximum_selection_rate_ratio"]
    )

    print("\nActual eligible shortlists:")
    for item in actual_shortlists:
        print(
            f"{item['job_id']}: "
            f"{item['shortlisted_count']} shortlisted from "
            f"{item['eligible_applicants']} eligible candidates"
        )

    print(f"\nSaved report: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
