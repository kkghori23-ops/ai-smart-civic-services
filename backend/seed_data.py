"""
seed_data.py
Run this ONCE to populate data/complaints.csv with sample complaints so the
dashboard/statistics have something to show immediately after setup.

Run with: python seed_data.py
"""

import os
from complaint_manager import ComplaintManager

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "data", "complaints.csv")

SAMPLE_COMPLAINTS = [
    ("There is a large water leak near the main road and traffic is becoming difficult.", "Sector 12, Main Road"),
    ("Streetlight not working on Park Avenue for the past week, very dark at night.", "Park Avenue"),
    ("Garbage bin overflowing near the market, smells very bad.", "Central Market"),
    ("Big pothole on the highway causing accidents.", "Highway 24"),
    ("Drainage blocked and sewage water overflowing on the street, very unhygienic.", "Green Street"),
    ("Open manhole near the school is dangerous for children.", "School Road"),
    ("Power cut in the entire street since yesterday, no update from department.", "Lakeview Colony"),
    ("Broken footpath near the bus stop, people keep tripping.", "Bus Stand"),
    ("Stray dogs attacking people in the community park.", "Community Park"),
    ("Transformer sparking near the residential area, looks dangerous.", "Rose Garden Society"),
    ("No water supply in our area since two days.", "Sunrise Apartments"),
    ("Illegal construction blocking the emergency exit of the building.", "City Center"),
]


def main():
    manager = ComplaintManager(CSV_PATH)
    for description, location in SAMPLE_COMPLAINTS:
        complaint, ai_result = manager.submit_complaint(description, location)
        print(f"Added [{complaint.complaint_id}] -> {ai_result['category']} / {ai_result['priority']}")
    print("\nSeed data generation complete. See data/complaints.csv")


if __name__ == "__main__":
    main()
