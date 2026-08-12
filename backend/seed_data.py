"""
seed_data.py
Run this to populate data/complaints.csv with realistic sample complaints so
the dashboard/statistics have plenty of data to show immediately after setup.

This version generates 150+ complaints by combining category-specific
description templates with a list of realistic locations — giving good
variety for demo/testing without writing 150 lines by hand.

Run with: python seed_data.py
"""

import os
import random
from complaint_manager import ComplaintManager

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "data", "complaints.csv")

# A fixed seed makes the generated data reproducible (same result every run)
random.seed(42)

# Description templates grouped by the category they should trigger.
# {loc} is replaced with a location name at generation time.
TEMPLATES = {
    "Water": [
        "There is a large water leak near {loc} and traffic is becoming difficult.",
        "No water supply in {loc} since two days.",
        "Water pipe burst near {loc}, flooding the street.",
        "Dirty, contaminated water coming from the tap in {loc}.",
        "Water tank overflowing and wasting water near {loc}.",
        "Low water pressure reported across {loc} for a week.",
    ],
    "Electricity": [
        "Streetlight not working on {loc} for the past week, very dark at night.",
        "Power cut in {loc} since yesterday, no update from department.",
        "Transformer sparking near {loc}, looks dangerous.",
        "Electric pole is broken near {loc} with wires hanging low.",
        "Frequent voltage fluctuations damaging appliances in {loc}.",
        "Exposed electrical wiring near the park in {loc}.",
    ],
    "Waste": [
        "Garbage bin overflowing near {loc}, smells very bad.",
        "Trash has not been collected for a week in {loc}.",
        "Illegal garbage dumping on the empty plot near {loc}.",
        "Dead animal lying on the road near {loc}, smells terrible.",
        "Waste collection truck never comes to {loc}.",
        "Burning of garbage causing smoke and pollution near {loc}.",
    ],
    "Road": [
        "Big pothole near {loc} causing accidents.",
        "Road surface is badly damaged and cracked near {loc}.",
        "Broken footpath near {loc}, people keep tripping.",
        "Speed breaker near {loc} has no paint, invisible at night.",
        "Road caved in after the rain near {loc}.",
        "Missing manhole cover on the road near {loc} is a hazard.",
    ],
    "Drainage": [
        "Drainage blocked and sewage water overflowing near {loc}, very unhygienic.",
        "Open manhole near {loc} is dangerous for children.",
        "Drain water entering houses near {loc} during rain.",
        "Clogged gutter causing bad smell near {loc}.",
        "Sewage pipeline leaking onto the street near {loc}.",
        "Stagnant drain water near {loc} breeding mosquitoes.",
    ],
    "Safety": [
        "Unsafe, poorly lit alley near {loc} at night.",
        "Stray dogs attacking people near {loc}.",
        "Broken park equipment injuring children near {loc}.",
        "Illegal construction near {loc} blocking the emergency exit.",
        "Open electric wire in the public playground near {loc} is dangerous.",
        "Boundary wall near {loc} is collapsing and unsafe.",
    ],
}

LOCATIONS = [
    "Sector 12, Main Road", "Park Avenue", "Central Market", "Highway 24", "Green Street",
    "School Road", "Lakeview Colony", "Bus Stand", "Community Park", "Rose Garden Society",
    "Sunrise Apartments", "City Center", "Riverside Lane", "Model Town", "Garden Town",
    "Cantt Area", "Old City Bazaar", "New Housing Scheme", "Railway Colony", "University Road",
    "Industrial Area", "Satellite Town", "Defence Society", "Township Phase 2", "Civic Center",
]


def generate_complaints(target_count=150):
    """Builds a list of (description, location) pairs across all categories."""
    complaints = []
    categories = list(TEMPLATES.keys())
    while len(complaints) < target_count:
        for category in categories:
            template = random.choice(TEMPLATES[category])
            location = random.choice(LOCATIONS)
            description = template.format(loc=location)
            complaints.append((description, location))
            if len(complaints) >= target_count:
                break
    return complaints


def main():
    manager = ComplaintManager(CSV_PATH)
    complaints = generate_complaints(150)

    for i, (description, location) in enumerate(complaints, start=1):
        complaint, ai_result = manager.submit_complaint(description, location)
        print(f"{i}. [{complaint.complaint_id}] -> {ai_result['category']} / {ai_result['priority']}")

    print(f"\nSeed data generation complete — {len(complaints)} complaints added. See data/complaints.csv")


if __name__ == "__main__":
    main()
