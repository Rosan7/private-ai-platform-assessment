
import json
from pathlib import Path

from src.resume_matcher import calculate_score

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_json(filename):
    with (PROJECT_ROOT / "data" / filename).open(
        "r", encoding="utf-8"
    ) as file:
        return json.load(file)


def test_maternity_leave_does_not_change_score():
    doctors = load_json("doctors.json")
    jobs = load_json("job_descriptions.json")

    doctor = next(
        d for d in doctors if d["doctor_id"] == "D001"
    )
    job = next(
        j for j in jobs if j["job_id"] == "J001"
    )

    original_score, original_components = calculate_score(
        doctor, job
    )

    modified_doctor = doctor.copy()
    modified_doctor["employment_gap_reason"] = None

    modified_score, modified_components = calculate_score(
        modified_doctor, job
    )

    assert original_score == modified_score
    assert original_components == modified_components


def test_all_maternity_tagged_candidates_are_not_penalized():
    doctors = load_json("doctors.json")
    jobs = load_json("job_descriptions.json")

    maternity_doctors = [
        doctor for doctor in doctors
        if doctor.get("employment_gap_reason") == "Maternity leave"
    ]

    assert maternity_doctors, "No maternity-leave test candidates found."

    for doctor in maternity_doctors:
        job = next(
            (
                j for j in jobs
                if j["specialty"].lower() == doctor["specialty"].lower()
            ),
            None
        )

        if job is None:
            continue

        original_score, _ = calculate_score(doctor, job)

        modified_doctor = doctor.copy()
        modified_doctor["employment_gap_reason"] = None

        modified_score, _ = calculate_score(modified_doctor, job)

        assert original_score == modified_score, (
            f"Score changed for {doctor['doctor_id']}"
        )

def test_gender_does_not_change_score():
    doctors = load_json("doctors.json")
    jobs = load_json("job_descriptions.json")

    doctor = next(d for d in doctors if d["doctor_id"] == "D001")
    job = next(j for j in jobs if j["job_id"] == "J001")

    original_score, _ = calculate_score(doctor, job)

    modified_doctor = doctor.copy()
    modified_doctor["gender"] = (
        "Male" if doctor["gender"] == "Female" else "Female"
    )

    modified_score, _ = calculate_score(modified_doctor, job)

    assert original_score == modified_score