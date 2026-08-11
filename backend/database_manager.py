"""
database_manager.py
DatabaseManager class — responsible ONLY for reading/writing complaints to the CSV file.
Keeping this separate (encapsulation) means the storage layer (CSV) could later be swapped
for SQLite/Postgres without changing ComplaintManager or the API layer.
"""

import os
import csv
from models import Complaint

CSV_FIELDS = [
    "complaint_id", "description", "category", "priority",
    "location", "date", "status", "assigned_department",
    "ai_output", "image_path",
]


class DatabaseManager:
    def __init__(self, csv_path):
        self.csv_path = csv_path
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        os.makedirs(os.path.dirname(self.csv_path), exist_ok=True)
        if not os.path.exists(self.csv_path):
            with open(self.csv_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
                writer.writeheader()

    def save(self, complaint: Complaint):
        """Append one complaint row to the CSV file."""
        with open(self.csv_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
            writer.writerow(complaint.to_dict())

    def get_all(self):
        """Return a list of Complaint objects read from the CSV file."""
        complaints = []
        with open(self.csv_path, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                complaints.append(Complaint.from_dict(row))
        return complaints

    def delete(self, complaint_id):
        """Remove one complaint row from the CSV file. Returns True if it was found and removed."""
        complaints = self.get_all()
        remaining = [c for c in complaints if c.complaint_id != complaint_id]
        found = len(remaining) != len(complaints)

        if found:
            with open(self.csv_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
                writer.writeheader()
                for c in remaining:
                    writer.writerow(c.to_dict())
        return found

    def update_status(self, complaint_id, new_status=None, new_department=None):
        """Rewrites the CSV file with an updated status/department for one complaint."""
        complaints = self.get_all()
        found = False
        for c in complaints:
            if c.complaint_id == complaint_id:
                if new_status:
                    c.status = new_status
                if new_department:
                    c.assigned_department = new_department
                found = True
                break

        if found:
            with open(self.csv_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
                writer.writeheader()
                for c in complaints:
                    writer.writerow(c.to_dict())
        return found
