"""
app.py
Flask API layer. This is the entry point of the backend.

Run with:  python app.py
Server starts at: http://127.0.0.1:5000

Default admin login: admin / civic2026 (create your own via the Sign Up page,
or recover access via the Forgot Password page using the security question).
"""

import os
from functools import wraps
from flask import Flask, request, jsonify, send_from_directory, session, redirect, url_for

from complaint_manager import ComplaintManager
from auth_manager import AuthManager

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "data", "complaints.csv")
ADMINS_CSV_PATH = os.path.join(BASE_DIR, "data", "admins.csv")
FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), "frontend")

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "civic-services-dev-secret-change-me")

manager = ComplaintManager(CSV_PATH)
auth = AuthManager(ADMINS_CSV_PATH)


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, DELETE, OPTIONS"
    return response


def login_required(f):
    """Protects admin pages and admin-only API endpoints behind a session login."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("logged_in"):
            if request.path.startswith("/api/"):
                return jsonify({"error": "unauthorized, please log in"}), 401
            return redirect(url_for("login_page"))
        return f(*args, **kwargs)
    return wrapper


# ---------------------------------------------------------------------------
# Auth pages
# ---------------------------------------------------------------------------
@app.route("/login")
def login_page():
    return send_from_directory(FRONTEND_DIR, "login.html")


@app.route("/signup")
def signup_page():
    return send_from_directory(FRONTEND_DIR, "signup.html")


@app.route("/forgot-password")
def forgot_password_page():
    return send_from_directory(FRONTEND_DIR, "forgot-password.html")


# ---------------------------------------------------------------------------
# Auth API
# ---------------------------------------------------------------------------
@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json(force=True)
    username = (data.get("username") or "").strip()
    password = (data.get("password") or "").strip()

    if auth.verify_login(username, password):
        session["logged_in"] = True
        session["username"] = username
        session.permanent = True
        return jsonify({"message": "Login successful"}), 200
    return jsonify({"error": "Invalid username or password"}), 401


@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"message": "Logged out"}), 200


@app.route("/api/signup", methods=["POST"])
def api_signup():
    data = request.get_json(force=True)
    username = (data.get("username") or "").strip()
    password = (data.get("password") or "").strip()
    question = (data.get("question") or "").strip()
    answer = (data.get("answer") or "").strip()

    if not username or not password or not question or not answer:
        return jsonify({"error": "All fields are required"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    created = auth.register(username, password, question, answer)
    if not created:
        return jsonify({"error": "That username is already taken"}), 409

    return jsonify({"message": "Account created successfully"}), 201


@app.route("/api/forgot-password/question", methods=["POST"])
def api_forgot_question():
    data = request.get_json(force=True)
    username = (data.get("username") or "").strip()
    question = auth.get_security_question(username)

    # Generic response either way, so this can't be used to discover valid usernames.
    if question:
        return jsonify({"question": question}), 200
    return jsonify({"error": "No account found with that username"}), 404


@app.route("/api/forgot-password/reset", methods=["POST"])
def api_forgot_reset():
    data = request.get_json(force=True)
    username = (data.get("username") or "").strip()
    answer = (data.get("answer") or "").strip()
    new_password = (data.get("new_password") or "").strip()

    if len(new_password) < 6:
        return jsonify({"error": "New password must be at least 6 characters"}), 400

    success = auth.reset_password(username, answer, new_password)
    if not success:
        return jsonify({"error": "Security answer is incorrect"}), 401

    return jsonify({"message": "Password reset successfully"}), 200


# ---------------------------------------------------------------------------
# Serve the frontend
# ---------------------------------------------------------------------------
@app.route("/")
def serve_index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/admin")
@login_required
def serve_admin():
    return send_from_directory(FRONTEND_DIR, "admin.html")


@app.route("/<path:filename>")
def serve_static(filename):
    return send_from_directory(FRONTEND_DIR, filename)


# ---------------------------------------------------------------------------
# API: Submit a complaint  -> AI analyzes -> stored in CSV  (public — citizens)
# ---------------------------------------------------------------------------
@app.route("/api/complaints", methods=["POST"])
def submit_complaint():
    try:
        data = request.get_json(force=True)
        description = (data.get("description") or "").strip()
        location = (data.get("location") or "").strip()

        if not description or not location:
            return jsonify({"error": "description and location are required"}), 400

        complaint, ai_result = manager.submit_complaint(description, location)
        return jsonify({
            "message": "Complaint submitted successfully",
            "complaint": complaint.to_dict(),
            "ai_result": ai_result,
        }), 201

    except Exception as e:
        return jsonify({"error": f"Failed to submit complaint: {str(e)}"}), 500


# ---------------------------------------------------------------------------
# API: Get all complaints (with optional filters + search)  — admin only
# ---------------------------------------------------------------------------
@app.route("/api/complaints", methods=["GET"])
@login_required
def get_complaints():
    try:
        category = request.args.get("category")
        priority = request.args.get("priority")
        status = request.args.get("status")
        search = request.args.get("search")

        if category or priority or status or search:
            complaints = manager.filter_complaints(category=category, priority=priority, status=status, search=search)
        else:
            complaints = manager.get_all_complaints()

        return jsonify([c.to_dict() for c in complaints]), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch complaints: {str(e)}"}), 500


# ---------------------------------------------------------------------------
# API: Update complaint status / department (admin action)
# ---------------------------------------------------------------------------
@app.route("/api/complaints/<complaint_id>", methods=["PATCH"])
@login_required
def update_complaint(complaint_id):
    try:
        data = request.get_json(force=True)
        status = data.get("status")
        department = data.get("assigned_department")

        if status and status not in ["Open", "Assigned", "In Progress", "Resolved"]:
            return jsonify({"error": "invalid status value"}), 400

        found = manager.update_complaint(complaint_id, status=status, department=department)
        if not found:
            return jsonify({"error": "complaint not found"}), 404

        return jsonify({"message": "Complaint updated successfully"}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to update complaint: {str(e)}"}), 500


# ---------------------------------------------------------------------------
# API: Delete a complaint (admin action)
# ---------------------------------------------------------------------------
@app.route("/api/complaints/<complaint_id>", methods=["DELETE"])
@login_required
def delete_complaint(complaint_id):
    try:
        found = manager.delete_complaint(complaint_id)
        if not found:
            return jsonify({"error": "complaint not found"}), 404
        return jsonify({"message": "Complaint deleted successfully"}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to delete complaint: {str(e)}"}), 500


# ---------------------------------------------------------------------------
# API: Export all complaints as a downloadable CSV (admin action)
# ---------------------------------------------------------------------------
@app.route("/api/complaints/export", methods=["GET"])
@login_required
def export_complaints():
    directory = os.path.dirname(CSV_PATH)
    filename = os.path.basename(CSV_PATH)
    return send_from_directory(directory, filename, as_attachment=True, download_name="complaints_export.csv")


# ---------------------------------------------------------------------------
# API: Statistics for the analytics dashboard
# ---------------------------------------------------------------------------
@app.route("/api/statistics", methods=["GET"])
@login_required
def get_statistics():
    try:
        stats = manager.get_statistics()
        return jsonify(stats), 200
    except Exception as e:
        return jsonify({"error": f"Failed to compute statistics: {str(e)}"}), 500


# ---------------------------------------------------------------------------
# API: Ask AI directly (used for quick testing of the AI without submitting)
# ---------------------------------------------------------------------------
@app.route("/api/ai/test", methods=["POST"])
def test_ai():
    try:
        data = request.get_json(force=True)
        text = (data.get("description") or "").strip()
        if not text:
            return jsonify({"error": "description is required"}), 400
        result = manager.ai.analyze(text)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": f"AI test failed: {str(e)}"}), 500


if __name__ == "__main__":
    app.run(debug=False, port=5000)
