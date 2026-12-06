import io
import sqlite3
from datetime import datetime
from flask import Flask, jsonify, render_template, request, send_file
from fpdf import FPDF

app = Flask(__name__)
DB_NAME = "study_manager.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    # Table for Study Sessions
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS study_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            duration_minutes REAL NOT NULL,
            date TEXT NOT NULL
        )
    """)
    # Table for Syllabus Tracking
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS syllabus (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            completed INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def index():
    return render_template("index.html")


# --- Study Session & Analytics Endpoints ---
@app.route("/api/sessions", methods=["GET", "POST"])
def handle_sessions():
    conn = get_db_connection()
    if request.method == "POST":
        data = request.json
        subject = data.get("subject", "General").strip() or "General"
        duration = float(data.get("duration", 0))
        date_str = datetime.now().strftime("%Y-%m-%d")

        if duration > 0:
            conn.execute(
                "INSERT INTO study_sessions (subject, duration_minutes, date) VALUES (?, ?, ?)",
                (subject, round(duration, 2), date_str),
            )
            conn.commit()
        conn.close()
        return jsonify({"status": "success"})

    # GET: Return analytics grouped by subject and recent logs
    analytics = conn.execute(
        "SELECT subject, SUM(duration_minutes) as total_minutes FROM study_sessions GROUP BY subject"
    ).fetchall()
    logs = conn.execute(
        "SELECT * FROM study_sessions ORDER BY id DESC LIMIT 10"
    ).fetchall()
    conn.close()

    return jsonify({
        "analytics": [dict(row) for row in analytics],
        "logs": [dict(row) for row in logs],
    })


# --- Syllabus Management Endpoints ---
@app.route("/api/syllabus", methods=["GET", "POST"])
def handle_syllabus():
    conn = get_db_connection()
    if request.method == "POST":
        data = request.json
        subject = data.get("subject", "").strip()
        topic = data.get("topic", "").strip()
        if subject and topic:
            conn.execute(
                "INSERT INTO syllabus (subject, topic, completed) VALUES (?, ?, 0)",
                (subject, topic),
            )
            conn.commit()
        conn.close()
        return jsonify({"status": "success"})

    items = conn.execute("SELECT * FROM syllabus ORDER BY subject, id").fetchall()
    conn.close()
    return jsonify([dict(row) for row in items])


@app.route("/api/syllabus/<int:item_id>/toggle", methods=["POST"])
def toggle_syllabus(item_id):
    conn = get_db_connection()
    conn.execute(
        "UPDATE syllabus SET completed = NOT completed WHERE id = ?", (item_id,)
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "success"})


@app.route("/api/syllabus/<int:item_id>", methods=["DELETE"])
def delete_syllabus(item_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM syllabus WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return jsonify({"status": "success"})


# --- PDF Report Generation Endpoint ---
@app.route("/download_pdf")
def download_pdf():
    conn = get_db_connection()
    analytics = conn.execute(
        "SELECT subject, SUM(duration_minutes) as total_minutes FROM study_sessions GROUP BY subject"
    ).fetchall()
    syllabus = conn.execute(
        "SELECT subject, topic, completed FROM syllabus ORDER BY subject"
    ).fetchall()
    conn.close()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 12, "Student Study & Syllabus Report", ln=True, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(
        0,
        8,
        f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        ln=True,
        align="C",
    )
    pdf.ln(8)

    # Section 1: Study Time Summary
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "1. Study Time Analysis by Subject", ln=True)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(100, 8, "Subject", border=1)
    pdf.cell(60, 8, "Total Time (Minutes)", border=1, ln=True)

    pdf.set_font("Helvetica", "", 11)
    total_all = 0
    for row in analytics:
        mins = round(row["total_minutes"], 2)
        total_all += mins
        pdf.cell(100, 8, str(row["subject"]), border=1)
        pdf.cell(60, 8, f"{mins} mins", border=1, ln=True)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(100, 8, "Total Study Time", border=1)
    pdf.cell(60, 8, f"{round(total_all, 2)} mins", border=1, ln=True)
    pdf.ln(10)

    # Section 2: Syllabus Progress
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "2. Syllabus Completion Status", ln=True)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(60, 8, "Subject", border=1)
    pdf.cell(90, 8, "Topic", border=1)
    pdf.cell(40, 8, "Status", border=1, ln=True)

    pdf.set_font("Helvetica", "", 11)
    for item in syllabus:
        status = "Completed" if item["completed"] else "Pending"
        pdf.cell(60, 8, str(item["subject"]), border=1)
        pdf.cell(90, 8, str(item["topic"]), border=1)
        pdf.cell(40, 8, status, border=1, ln=True)

    # Output to memory buffer
    pdf_bytes = bytes(pdf.output())
    buffer = io.BytesIO(pdf_bytes)
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="Student_Study_Report.pdf",
        mimetype="application/pdf",
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
