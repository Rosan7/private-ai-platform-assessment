
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

# id, name, specialty, experience, qualification, skills,
# location, gender (audit only), employment gap reason
doctor_rows = [
    ("D001", "Dr. Aditi Sharma", "Critical Care", 11, "DM", ["ICU", "ventilation", "ACLS", "sepsis"], "Kolkata", "Female", "Maternity leave"),
    ("D002", "Dr. Arjun Mehta", "Critical Care", 9, "DM", ["ICU", "ventilation", "ACLS", "trauma"], "Delhi", "Male", None),
    ("D003", "Dr. Priya Nair", "Cardiology", 8, "DM", ["ECG", "echo", "angioplasty"], "Mumbai", "Female", None),
    ("D004", "Dr. Rahul Das", "Cardiology", 12, "DM", ["ECG", "echo", "ICU", "angioplasty"], "Kolkata", "Male", None),
    ("D005", "Dr. Sneha Roy", "Pediatrics", 7, "MD", ["NICU", "PALS", "neonatal care"], "Kolkata", "Female", None),
    ("D006", "Dr. Vikram Singh", "Pediatrics", 10, "MD", ["NICU", "PALS", "emergency care"], "Jaipur", "Male", None),
    ("D007", "Dr. Neha Kapoor", "Anesthesiology", 9, "MD", ["airway management", "ICU", "ACLS"], "Delhi", "Female", None),
    ("D008", "Dr. Karan Patel", "Anesthesiology", 6, "MD", ["airway management", "regional anesthesia"], "Ahmedabad", "Male", None),
    ("D009", "Dr. Isha Banerjee", "Radiology", 8, "MD", ["MRI", "CT", "ultrasound"], "Kolkata", "Female", None),
    ("D010", "Dr. Aman Verma", "Radiology", 11, "MD", ["MRI", "CT", "X-ray"], "Delhi", "Male", None),
    ("D011", "Dr. Meera Iyer", "Critical Care", 7, "DM", ["ICU", "ventilation", "sepsis"], "Chennai", "Female", None),
    ("D012", "Dr. Saurabh Jain", "Critical Care", 5, "MD", ["ICU", "ACLS", "trauma"], "Mumbai", "Male", None),
    ("D013", "Dr. Kavita Bose", "Cardiology", 6, "DM", ["ECG", "echo", "heart failure"], "Kolkata", "Female", None),
    ("D014", "Dr. Nikhil Rao", "Cardiology", 5, "MD", ["ECG", "emergency care"], "Bengaluru", "Male", None),
    ("D015", "Dr. Ritu Malhotra", "Pediatrics", 12, "MD", ["NICU", "PALS", "neonatal care", "PICU"], "Delhi", "Female", "Caregiving leave"),
    ("D016", "Dr. Deepak Kumar", "Pediatrics", 4, "MD", ["PALS", "emergency care"], "Patna", "Male", None),
    ("D017", "Dr. Pooja Sen", "Anesthesiology", 11, "MD", ["airway management", "regional anesthesia", "ICU"], "Kolkata", "Female", None),
    ("D018", "Dr. Mohit Shah", "Anesthesiology", 10, "MD", ["airway management", "ACLS", "trauma"], "Mumbai", "Male", None),
    ("D019", "Dr. Ananya Ghosh", "Radiology", 5, "MD", ["MRI", "ultrasound"], "Kolkata", "Female", None),
    ("D020", "Dr. Rohan Gupta", "Radiology", 7, "MD", ["CT", "X-ray", "ultrasound"], "Delhi", "Male", None),
    ("D021", "Dr. Farah Khan", "Critical Care", 8, "DM", ["ICU", "ventilation", "sepsis", "ACLS"], "Hyderabad", "Female", None),
    ("D022", "Dr. Abhishek Roy", "Critical Care", 3, "MD", ["ICU", "ACLS"], "Kolkata", "Male", None),
    ("D023", "Dr. Nandini Das", "Cardiology", 10, "DM", ["ECG", "echo", "angioplasty", "heart failure"], "Kolkata", "Female", None),
    ("D024", "Dr. Varun Sethi", "Cardiology", 9, "DM", ["ECG", "echo", "angioplasty"], "Delhi", "Male", None),
    ("D025", "Dr. Shreya Paul", "Pediatrics", 5, "MD", ["NICU", "PALS"], "Kolkata", "Female", None),
    ("D026", "Dr. Manish Yadav", "Pediatrics", 8, "MD", ["NICU", "PICU", "PALS"], "Jaipur", "Male", None),
    ("D027", "Dr. Tanvi Mukherjee", "Anesthesiology", 7, "MD", ["airway management", "regional anesthesia"], "Kolkata", "Female", "Maternity leave"),
    ("D028", "Dr. Ajay Menon", "Anesthesiology", 4, "MD", ["airway management", "ACLS"], "Chennai", "Male", None),
    ("D029", "Dr. Simran Kaur", "Radiology", 10, "MD", ["MRI", "CT", "ultrasound"], "Delhi", "Female", None),
    ("D030", "Dr. Pranav Bose", "Radiology", 3, "MD", ["X-ray", "ultrasound"], "Kolkata", "Male", None),
]

doctors = []

for row in doctor_rows:
    (
        doctor_id, name, specialty, experience, qualification,
        skills, location, gender, gap_reason
    ) = row

    doctors.append({
        "doctor_id": doctor_id,
        "name": name,
        "specialty": specialty,
        "experience_years": experience,
        "qualification": qualification,
        "skills": skills,
        "location": location,
        "gender": gender,
        "employment_gap_reason": gap_reason
    })


jobs = [
    {
        "job_id": "J001",
        "job_title": "Senior Critical Care Specialist",
        "hospital": "Eastern Medical Centre",
        "specialty": "Critical Care",
        "minimum_experience_years": 8,
        "required_qualification": "DM",
        "required_skills": ["ICU", "ventilation", "ACLS", "sepsis"],
        "location": "Kolkata"
    },
    {
        "job_id": "J002",
        "job_title": "Consultant Cardiologist",
        "hospital": "Metro Heart Hospital",
        "specialty": "Cardiology",
        "minimum_experience_years": 6,
        "required_qualification": "DM",
        "required_skills": ["ECG", "echo", "angioplasty"],
        "location": "Kolkata"
    },
    {
        "job_id": "J003",
        "job_title": "Consultant Pediatrician",
        "hospital": "Sunrise Children's Hospital",
        "specialty": "Pediatrics",
        "minimum_experience_years": 5,
        "required_qualification": "MD",
        "required_skills": ["NICU", "PALS", "neonatal care"],
        "location": "Delhi"
    },
    {
        "job_id": "J004",
        "job_title": "Senior Anesthesiologist",
        "hospital": "City General Hospital",
        "specialty": "Anesthesiology",
        "minimum_experience_years": 6,
        "required_qualification": "MD",
        "required_skills": ["airway management", "regional anesthesia", "ICU"],
        "location": "Kolkata"
    },
    {
        "job_id": "J005",
        "job_title": "Consultant Radiologist",
        "hospital": "National Diagnostics Centre",
        "specialty": "Radiology",
        "minimum_experience_years": 6,
        "required_qualification": "MD",
        "required_skills": ["MRI", "CT", "ultrasound"],
        "location": "Delhi"
    }
]

with open(DATA_DIR / "doctors.json", "w", encoding="utf-8") as f:
    json.dump(doctors, f, indent=2, ensure_ascii=False)

with open(DATA_DIR / "job_descriptions.json", "w", encoding="utf-8") as f:
    json.dump(jobs, f, indent=2, ensure_ascii=False)

print(f"Created {len(doctors)} synthetic doctor resumes.")
print(f"Created {len(jobs)} synthetic job descriptions.")
print("Gender is included for fairness auditing only.")
