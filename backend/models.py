"""
models.py
Defines the Complaint entity used throughout the AI Smart Civic Services system.
This is the core data object that flows: Citizen -> API -> ComplaintManager -> AIService -> DatabaseManager
"""

import uuid
from datetime import datetime


class Complaint:
    """Represents a single civic complaint reported by a citizen."""

    VALID_STATUSES = ["Open", "Assigned", "In Progress", "Resolved"]

    def __init__(self, description, location, complaint_id=None, date=None,
                 category="Uncategorized", priority="Unassessed",
                 status="Open", assigned_department="Unassigned",
                 ai_output="", image_path=""):
        self.complaint_id = complaint_id or str(uuid.uuid4())[:8]
        self.description = description
        self.location = location
        self.date = date or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.category = category
        self.priority = priority
        self.status = status
        self.assigned_department = assigned_department
        self.ai_output = ai_output
        self.image_path = image_path

    def to_dict(self):
        """Convert the complaint object into a dictionary (used for CSV rows / JSON API)."""
        return {
            "complaint_id": self.complaint_id,
            "description": self.description,
            "category": self.category,
            "priority": self.priority,
            "location": self.location,
            "date": self.date,
            "status": self.status,
            "assigned_department": self.assigned_department,
            "ai_output": self.ai_output,
            "image_path": self.image_path,
        }

    @staticmethod
    def from_dict(data):
        """Build a Complaint object back from a dictionary (used when reading from CSV)."""
        return Complaint(
            complaint_id=data.get("complaint_id"),
            description=data.get("description"),
            location=data.get("location"),
            date=data.get("date"),
            category=data.get("category", "Uncategorized"),
            priority=data.get("priority", "Unassessed"),
            status=data.get("status", "Open"),
            assigned_department=data.get("assigned_department", "Unassigned"),
            ai_output=data.get("ai_output", ""),
            image_path=data.get("image_path", ""),
        )
