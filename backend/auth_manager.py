"""
auth_manager.py
AuthManager class — handles admin accounts: sign up, login verification, and
"forgot password" recovery via a security question. Stored in a small CSV
file, kept separate from complaints.csv (single-responsibility principle).

Passwords and security-question answers are never stored in plain text —
both are hashed with Werkzeug's generate_password_hash (PBKDF2).
"""

import os
import csv
from werkzeug.security import generate_password_hash, check_password_hash

FIELDS = ["username", "password_hash", "security_question", "answer_hash"]

# Bootstrapped so the project still works out-of-the-box for judges/demo.
DEFAULT_USERNAME = "admin"
DEFAULT_PASSWORD = "civic2026"
DEFAULT_QUESTION = "What is the name of this project?"
DEFAULT_ANSWER = "civic services"


class AuthManager:
    def __init__(self, csv_path):
        self.csv_path = csv_path
        self._ensure_file()
        self._ensure_default_admin()

    def _ensure_file(self):
        os.makedirs(os.path.dirname(self.csv_path), exist_ok=True)
        if not os.path.exists(self.csv_path):
            with open(self.csv_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=FIELDS)
                writer.writeheader()

    def _ensure_default_admin(self):
        """Creates the default admin/civic2026 account the first time this runs."""
        if self._get_row(DEFAULT_USERNAME) is None:
            self.register(DEFAULT_USERNAME, DEFAULT_PASSWORD, DEFAULT_QUESTION, DEFAULT_ANSWER)

    def _get_all(self):
        with open(self.csv_path, "r", newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def _get_row(self, username):
        for row in self._get_all():
            if row["username"].lower() == username.lower():
                return row
        return None

    def username_exists(self, username):
        return self._get_row(username) is not None

    def register(self, username, password, question, answer):
        """Creates a new admin account. Returns False if the username is taken."""
        if self.username_exists(username):
            return False
        with open(self.csv_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writerow({
                "username": username,
                "password_hash": generate_password_hash(password),
                "security_question": question,
                "answer_hash": generate_password_hash(answer.strip().lower()),
            })
        return True

    def verify_login(self, username, password):
        row = self._get_row(username)
        if not row:
            return False
        return check_password_hash(row["password_hash"], password)

    def get_security_question(self, username):
        row = self._get_row(username)
        return row["security_question"] if row else None

    def reset_password(self, username, answer, new_password):
        """Verifies the security answer, then overwrites the password hash."""
        rows = self._get_all()
        found = False
        for row in rows:
            if row["username"].lower() == username.lower():
                if not check_password_hash(row["answer_hash"], answer.strip().lower()):
                    return False
                row["password_hash"] = generate_password_hash(new_password)
                found = True
                break

        if found:
            with open(self.csv_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=FIELDS)
                writer.writeheader()
                for row in rows:
                    writer.writerow(row)
        return found
