"""
complaint_manager.py
ComplaintManager class — the business-logic layer that sits between the API and the
AI/Database layers. It is the only class that talks to both AIService and DatabaseManager,
keeping each class responsible for a single clear job (separation of concerns).
"""

import json
from collections import Counter
from statistics import mean, median, mode, StatisticsError, pstdev

from models import Complaint
from database_manager import DatabaseManager
from ai_service import AIService

# Simple, explainable category -> department mapping used after AI classification
DEPARTMENT_MAP = {
    "Electricity": "Electricity Department",
    "Waste": "Sanitation Department",
    "Road": "Public Works Department",
    "Water": "Water Board",
    "Drainage": "Drainage & Sewage Department",
    "Safety": "Public Safety Department",
    "Other": "General Services",
}


class ComplaintManager:
    def __init__(self, csv_path):
        self.db = DatabaseManager(csv_path)
        self.ai = AIService()

    # ---------- Core workflow: Submit -> Analyze -> Store ----------
    def submit_complaint(self, description, location, image_path=""):
        ai_result = self.ai.analyze(description)
        department = DEPARTMENT_MAP.get(ai_result["category"], "General Services")

        complaint = Complaint(
            description=description,
            location=location,
            category=ai_result["category"],
            priority=ai_result["priority"],
            assigned_department=department,
            ai_output=json.dumps(ai_result),
            image_path=image_path,
        )
        self.db.save(complaint)
        return complaint, ai_result

    def get_all_complaints(self):
        results = self.db.get_all()
        results.sort(key=lambda c: c.date, reverse=True)
        return results

    def filter_complaints(self, category=None, priority=None, status=None, search=None):
        results = self.db.get_all()
        if category:
            results = [c for c in results if c.category.lower() == category.lower()]
        if priority:
            results = [c for c in results if c.priority.lower() == priority.lower()]
        if status:
            results = [c for c in results if c.status.lower() == status.lower()]
        if search:
            s = search.lower()
            results = [c for c in results if s in c.description.lower() or s in c.location.lower()]
        # newest first
        results.sort(key=lambda c: c.date, reverse=True)
        return results

    def update_complaint(self, complaint_id, status=None, department=None):
        return self.db.update_status(complaint_id, new_status=status, new_department=department)

    def delete_complaint(self, complaint_id):
        return self.db.delete(complaint_id)

    # ---------- Statistics / Analytics ----------
    def get_statistics(self):
        complaints = self.db.get_all()
        total = len(complaints)
        if total == 0:
            return {"total": 0}

        categories = [c.category for c in complaints]
        priorities = [c.priority for c in complaints]
        statuses = [c.status for c in complaints]
        departments = [c.assigned_department for c in complaints]

        category_counts = dict(Counter(categories))
        priority_counts = dict(Counter(priorities))
        status_counts = dict(Counter(statuses))
        department_counts = dict(Counter(departments))

        # numeric priority mapping for descriptive stats
        priority_score_map = {"Low": 1, "Medium": 2, "High": 3, "Critical": 4}
        numeric_priorities = [priority_score_map.get(p, 0) for p in priorities]

        try:
            mode_val = mode(numeric_priorities)
        except StatisticsError:
            mode_val = None

        stats = {
            "total": total,
            "category_distribution": category_counts,
            "priority_distribution": priority_counts,
            "status_distribution": status_counts,
            "department_distribution": department_counts,
            "priority_numeric_stats": {
                "mean": round(mean(numeric_priorities), 2),
                "median": median(numeric_priorities),
                "mode": mode_val,
                "min": min(numeric_priorities),
                "max": max(numeric_priorities),
                "range": max(numeric_priorities) - min(numeric_priorities),
                "std_dev": round(pstdev(numeric_priorities), 2) if total > 1 else 0,
            },
            "most_common_category": max(category_counts, key=category_counts.get),
            "most_common_priority": max(priority_counts, key=priority_counts.get),
        }

        # Daily trend — count of complaints submitted per calendar day (for the trend chart)
        daily = Counter(c.date.split(" ")[0] for c in complaints)
        stats["daily_trend"] = dict(sorted(daily.items()))

        return stats
