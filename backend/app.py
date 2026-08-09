"""
app.py
Flask API layer. This is the entry point of the backend.

Run with:  python app.py
Server starts at: http://127.0.0.1:5000
"""

import os
from flask import Flask, request, jsonify, send_from_directory

from complaint_manager import ComplaintManager

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "data", "complaints.csv")
FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), "frontend")

app = Flask(__name__)

manager = ComplaintManager(CSV_PATH)


# Manual CORS headers (no extra dependency needed) — allows the frontend to call
# this API even if it's opened separately instead of served by this same Flask app.
@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, OPTIONS"
    return response


# ---------------------------------------------------------------------------
# Serve the frontend (so the whole project can run from ONE server + ONE port)
# ---------------------------------------------------------------------------
@app.route("/")
def serve_index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/admin")
def serve_admin():
    return send_from_directory(FRONTEND_DIR, "admin.html")


@app.route("/<path:filename>")
def serve_static(filename):
    return send_from_directory(FRONTEND_DIR, filename)


# ---------------------------------------------------------------------------
# API: Submit a complaint  -> AI analyzes -> stored in CSV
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
# API: Get all complaints (with optional filters)
# ---------------------------------------------------------------------------
@app.route("/api/complaints", methods=["GET"])
def get_complaints():
    try:
        category = request.args.get("category")
        priority = request.args.get("priority")
        status = request.args.get("status")

        if category or priority or status:
            complaints = manager.filter_complaints(category=category, priority=priority, status=status)
        else:
            complaints = manager.get_all_complaints()

        return jsonify([c.to_dict() for c in complaints]), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch complaints: {str(e)}"}), 500


# ---------------------------------------------------------------------------
# API: Update complaint status / department (admin action)
# ---------------------------------------------------------------------------
@app.route("/api/complaints/<complaint_id>", methods=["PATCH"])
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
# API: Statistics for the analytics dashboard
# ---------------------------------------------------------------------------
@app.route("/api/statistics", methods=["GET"])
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
