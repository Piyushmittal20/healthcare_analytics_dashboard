"""
generate_data.py
Creates a realistic synthetic dataset of patient feedback / visit records
for the Healthcare Analytics Dashboard.

Run once:
    python generate_data.py
Output:
    data/patient_feedback.csv
"""

import random
import pandas as pd
from datetime import datetime, timedelta

random.seed(42)

DEPARTMENTS = [
    "Cardiology", "Orthopedics", "Pediatrics", "Dermatology",
    "General Medicine", "Neurology", "ENT", "Gynecology", "Emergency"
]

DOCTORS = {
    "Cardiology": ["Dr. Mehta", "Dr. Kapoor"],
    "Orthopedics": ["Dr. Singh", "Dr. Rao"],
    "Pediatrics": ["Dr. Sharma", "Dr. Nair"],
    "Dermatology": ["Dr. Iyer", "Dr. Bose"],
    "General Medicine": ["Dr. Gupta", "Dr. Reddy"],
    "Neurology": ["Dr. Verma", "Dr. Chatterjee"],
    "ENT": ["Dr. Joshi", "Dr. Pillai"],
    "Gynecology": ["Dr. Desai", "Dr. Menon"],
    "Emergency": ["Dr. Khan", "Dr. Das"],
}

GENDERS = ["Male", "Female", "Other"]

POSITIVE_TEMPLATES = [
    "The doctor was extremely attentive and explained everything clearly.",
    "Very short wait time and the staff was friendly throughout.",
    "Excellent care, the nurses checked on me regularly and were kind.",
    "I felt genuinely heard by my doctor. Great experience overall.",
    "The facility was clean and the process was smooth and efficient.",
    "Amazing service, the reception staff were polite and helpful.",
    "Quick diagnosis and the treatment plan was explained in detail.",
    "The doctor was patient and answered all of my questions calmly.",
    "Wonderful experience, everyone was professional and caring.",
    "I was seen quickly and the whole visit felt well organized.",
]

NEUTRAL_TEMPLATES = [
    "The visit was okay, nothing special but nothing bad either.",
    "Average waiting time, the consultation was fairly standard.",
    "The doctor was fine, though the appointment felt a bit rushed.",
    "It was an ordinary visit, similar to other clinics I have been to.",
    "The service was acceptable but could be improved in some areas.",
    "Reasonable experience overall, no major complaints or praises.",
    "The staff were courteous, the process took the usual amount of time.",
]

NEGATIVE_TEMPLATES = [
    "I waited over an hour past my appointment time, very frustrating.",
    "The doctor seemed rushed and did not answer my questions properly.",
    "Poor communication from the front desk about my reports.",
    "The staff was rude and unhelpful during my visit.",
    "Billing was confusing and nobody could explain the charges clearly.",
    "Long wait times and the facility felt disorganized.",
    "I did not feel my concerns were taken seriously by the doctor.",
    "The room was not very clean and the wait was uncomfortable.",
    "Disappointing experience, the follow up instructions were unclear.",
    "The appointment got delayed with no updates given to patients.",
]


def random_date(start, end):
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))


def generate_row(patient_id, start_date, end_date):
    dept = random.choice(DEPARTMENTS)
    doctor = random.choice(DOCTORS[dept])
    visit_date = random_date(start_date, end_date)
    age = random.randint(1, 90)
    gender = random.choice(GENDERS)
    wait_time = max(2, int(random.gauss(28, 15)))

    # Correlate sentiment tendency loosely with wait time
    if wait_time > 45:
        bucket = random.choices(
            ["negative", "neutral", "positive"], weights=[0.6, 0.3, 0.1]
        )[0]
    elif wait_time > 25:
        bucket = random.choices(
            ["negative", "neutral", "positive"], weights=[0.25, 0.45, 0.3]
        )[0]
    else:
        bucket = random.choices(
            ["negative", "neutral", "positive"], weights=[0.1, 0.25, 0.65]
        )[0]

    if bucket == "positive":
        feedback = random.choice(POSITIVE_TEMPLATES)
        satisfaction = random.randint(4, 5)
    elif bucket == "neutral":
        feedback = random.choice(NEUTRAL_TEMPLATES)
        satisfaction = 3
    else:
        feedback = random.choice(NEGATIVE_TEMPLATES)
        satisfaction = random.randint(1, 2)

    return {
        "patient_id": f"P{patient_id:05d}",
        "visit_date": visit_date.strftime("%Y-%m-%d"),
        "department": dept,
        "doctor": doctor,
        "age": age,
        "gender": gender,
        "wait_time_minutes": wait_time,
        "satisfaction_score": satisfaction,
        "feedback_text": feedback,
    }


def main(n_records=600):
    start_date = datetime(2025, 1, 1)
    end_date = datetime(2026, 6, 30)

    rows = [generate_row(i + 1, start_date, end_date) for i in range(n_records)]
    df = pd.DataFrame(rows)
    df.sort_values("visit_date", inplace=True)
    df.to_csv("data/patient_feedback.csv", index=False)
    print(f"Generated {len(df)} records -> data/patient_feedback.csv")


if __name__ == "__main__":
    main()
