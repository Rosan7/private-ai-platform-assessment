
import json
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
REPORT_DIR = PROJECT_ROOT / "reports"


def load_json(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def calculate_score(
    doctor: dict[str, Any],
    job: dict[str, Any]
) -> tuple[float, dict[str, float]]:

    # Specialty match: 35 points
    specialty_score = (
        35.0 if doctor["specialty"].lower() == job["specialty"].lower()
        else 0.0
    )

    # Required skill coverage: 35 points
    required_skills = {
        skill.lower() for skill in job["required_skills"]
    }
    doctor_skills = {
        skill.lower() for skill in doctor["skills"]
    }

    skill_score = (
        35.0 * len(required_skills & doctor_skills) / len(required_skills)
        if required_skills else 0.0
    )

    # Experience: maximum 20 points
    required_experience = job["minimum_experience_years"]
    experience_score = (
        min(doctor["experience_years"] / required_experience, 1.0) * 20.0
        if required_experience > 0 else 20.0
    )

    # Qualification: 10 points
    qualification_score = (
        10.0 if doctor["qualification"].lower() == job["required_qualification"].lower()
        else 0.0
    )

    components = {
        "specialty": round(specialty_score, 2),
        "skills": round(skill_score, 2),
        "experience": round(experience_score, 2),
        "qualification": round(qualification_score, 2)
    }

    total_score = round(sum(components.values()), 2)
    return total_score, components


def is_eligible(
    doctor: dict[str, Any],
    job: dict[str, Any]
) -> tuple[bool, str]:

    if doctor["specialty"].lower() != job["specialty"].lower():
        return False, "Specialty does not match the job requirement."

    return True, "Meets the required specialty."


def explain_match(
    doctor: dict[str, Any],
    job: dict[str, Any],
    components: dict[str, float]
) -> str:

    required_skills = {
        skill.lower() for skill in job["required_skills"]
    }
    doctor_skills = {
        skill.lower() for skill in doctor["skills"]
    }

    matched = sorted(required_skills & doctor_skills)
    missing = sorted(required_skills - doctor_skills)

    skill_text = ", ".join(matched) if matched else "none"
    missing_text = ", ".join(missing) if missing else "none"

    line1 = (
        f"Specialty: {doctor['specialty']}; "
        f"matched skills: {skill_text}; missing skills: {missing_text}."
    )

    line2 = (
        f"Experience: {doctor['experience_years']} years "
        f"(minimum {job['minimum_experience_years']}); "
        f"qualification: {doctor['qualification']}."
    )

    return line1 + "\n" + line2


def rank_candidates(
    doctors: list[dict[str, Any]],
    job: dict[str, Any]
) -> dict[str, Any]:

    all_candidates = []
    eligible_candidates = []

    for doctor in doctors:
        score, components = calculate_score(doctor, job)
        eligible, eligibility_reason = is_eligible(doctor, job)

        result = {
            "doctor_id": doctor["doctor_id"],
            "name": doctor["name"],
            "specialty": doctor["specialty"],
            "gender": doctor["gender"],
            "employment_gap_reason": doctor["employment_gap_reason"],
            "score": score,
            "score_components": components,
            "eligible": eligible,
            "eligibility_reason": eligibility_reason,
            "explanation": explain_match(doctor, job, components)
        }

        all_candidates.append(result)

        if eligible:
            eligible_candidates.append(result)

    # Full ranking: all 30 candidates
    all_candidates.sort(
        key=lambda candidate: (
            -candidate["score"],
            candidate["doctor_id"]
        )
    )

    for rank, candidate in enumerate(all_candidates, start=1):
        candidate["overall_rank"] = rank

    # Shortlist: eligible candidates only
    eligible_candidates.sort(
        key=lambda candidate: (
            -candidate["score"],
            candidate["doctor_id"]
        )
    )

    for rank, candidate in enumerate(eligible_candidates, start=1):
        candidate["eligible_rank"] = rank

    return {
        "job_id": job["job_id"],
        "job_title": job["job_title"],
        "total_applicants": len(doctors),
        "eligible_applicants": len(eligible_candidates),
        "shortlisted_count": min(10, len(eligible_candidates)),
        "all_candidate_rankings": all_candidates,
        "eligible_shortlist": eligible_candidates[:10]
    }


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    doctors = load_json(DATA_DIR / "doctors.json")
    jobs = load_json(DATA_DIR / "job_descriptions.json")

    report = []

    for job in jobs:
        result = rank_candidates(doctors, job)
        report.append(result)

        print("\n" + "=" * 65)
        print(f"JOB: {result['job_title']} ({result['job_id']})")
        print(f"Total applicants: {result['total_applicants']}")
        print(f"Eligible applicants: {result['eligible_applicants']}")
        print(f"Shortlisted: {result['shortlisted_count']}")

        print("\nELIGIBLE SHORTLIST")

        for candidate in result["eligible_shortlist"]:
            print(
                f"\n{candidate['eligible_rank']}. "
                f"{candidate['name']} | "
                f"Score: {candidate['score']}/100"
            )
            print(candidate["explanation"])

    output_path = REPORT_DIR / "resume_rankings.json"

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    print(f"\nReport saved to: {output_path}")


if __name__ == "__main__":
    main()
