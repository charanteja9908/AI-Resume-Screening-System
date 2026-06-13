from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os
import re
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "resumescreener2024"
UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"txt", "pdf"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ─── Database Setup ────────────────────────────────────────────────────────────

def init_db():
    conn = sqlite3.connect("resume_screening.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS job_descriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            required_skills TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            resume_text TEXT NOT NULL,
            filename TEXT NOT NULL,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS screening_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_id INTEGER,
            job_id INTEGER,
            match_score REAL,
            matched_skills TEXT,
            missing_skills TEXT,
            status TEXT,
            screened_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (candidate_id) REFERENCES candidates(id),
            FOREIGN KEY (job_id) REFERENCES job_descriptions(id)
        )
    """)
    conn.commit()
    conn.close()

# ─── AI Screening Logic ────────────────────────────────────────────────────────

def extract_skills_from_text(text):
    """Extract skills by matching against a known skills list."""
    known_skills = [
        "python", "java", "c++", "c", "javascript", "sql", "html", "css",
        "flask", "django", "fastapi", "react", "node", "rest api", "api",
        "machine learning", "deep learning", "nlp", "data structures",
        "algorithms", "git", "github", "linux", "aws", "docker",
        "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy",
        "sqlite", "mysql", "postgresql", "mongodb", "oops", "oop",
        "operating systems", "computer networks", "dbms", "data analysis",
        "llm", "rag", "generative ai", "opencv", "selenium", "spring boot"
    ]
    text_lower = text.lower()
    found = [skill for skill in known_skills if skill in text_lower]
    return list(set(found))

def screen_resume(resume_text, required_skills_str):
    """Score a resume against required skills."""
    required_skills = [s.strip().lower() for s in required_skills_str.split(",")]
    resume_skills = extract_skills_from_text(resume_text)

    matched = [s for s in required_skills if s in resume_skills]
    missing = [s for s in required_skills if s not in resume_skills]

    score = (len(matched) / len(required_skills)) * 100 if required_skills else 0

    if score >= 70:
        status = "✅ Suitable"
    elif score >= 40:
        status = "🟡 Consider"
    else:
        status = "❌ Reject"

    return round(score, 2), matched, missing, status

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def read_resume_file(filepath):
    """Read resume content from .txt or .pdf file."""
    if filepath.endswith(".txt"):
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    elif filepath.endswith(".pdf"):
        try:
            import pdfplumber
            text = ""
            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() or ""
            return text
        except Exception:
            return ""
    return ""

# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    conn = sqlite3.connect("resume_screening.db")
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM candidates")
    total_candidates = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM job_descriptions")
    total_jobs = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM screening_results WHERE status = '✅ Suitable'")
    total_suitable = cursor.fetchone()[0]
    cursor.execute("""
        SELECT sr.id, c.name, c.email, jd.title, sr.match_score, sr.status, sr.screened_at
        FROM screening_results sr
        JOIN candidates c ON sr.candidate_id = c.id
        JOIN job_descriptions jd ON sr.job_id = jd.id
        ORDER BY sr.screened_at DESC LIMIT 5
    """)
    recent = cursor.fetchall()
    conn.close()
    return render_template("index.html",
                           total_candidates=total_candidates,
                           total_jobs=total_jobs,
                           total_suitable=total_suitable,
                           recent=recent)

@app.route("/jobs", methods=["GET", "POST"])
def jobs():
    conn = sqlite3.connect("resume_screening.db")
    cursor = conn.cursor()
    if request.method == "POST":
        title = request.form["title"].strip()
        description = request.form["description"].strip()
        skills = request.form["skills"].strip()
        if title and description and skills:
            cursor.execute(
                "INSERT INTO job_descriptions (title, description, required_skills) VALUES (?, ?, ?)",
                (title, description, skills)
            )
            conn.commit()
            flash("Job description added successfully!", "success")
        else:
            flash("Please fill all fields.", "danger")
    cursor.execute("SELECT * FROM job_descriptions ORDER BY created_at DESC")
    all_jobs = cursor.fetchall()
    conn.close()
    return render_template("jobs.html", jobs=all_jobs)

@app.route("/jobs/delete/<int:job_id>")
def delete_job(job_id):
    conn = sqlite3.connect("resume_screening.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM job_descriptions WHERE id = ?", (job_id,))
    conn.commit()
    conn.close()
    flash("Job deleted.", "info")
    return redirect(url_for("jobs"))

@app.route("/upload", methods=["GET", "POST"])
def upload():
    conn = sqlite3.connect("resume_screening.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, title FROM job_descriptions ORDER BY created_at DESC")
    all_jobs = cursor.fetchall()

    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        job_id = request.form["job_id"]
        file = request.files.get("resume")

        if not name or not email or not job_id:
            flash("Please fill all fields.", "danger")
        elif not file or not allowed_file(file.filename):
            flash("Please upload a valid .txt or .pdf file.", "danger")
        else:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(filepath)
            resume_text = read_resume_file(filepath)

            if not resume_text.strip():
                flash("Could not read resume content. Try a .txt file.", "danger")
            else:
                cursor.execute(
                    "INSERT INTO candidates (name, email, resume_text, filename) VALUES (?, ?, ?, ?)",
                    (name, email, resume_text, filename)
                )
                candidate_id = cursor.lastrowid

                cursor.execute("SELECT required_skills FROM job_descriptions WHERE id = ?", (job_id,))
                job = cursor.fetchone()
                if job:
                    score, matched, missing, status = screen_resume(resume_text, job[0])
                    cursor.execute("""
                        INSERT INTO screening_results
                        (candidate_id, job_id, match_score, matched_skills, missing_skills, status)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (candidate_id, job_id, score, ", ".join(matched), ", ".join(missing), status))
                    conn.commit()
                    flash(f"Resume screened! Score: {score}% — {status}", "success")
                    conn.close()
                    return redirect(url_for("results"))

    conn.close()
    return render_template("upload.html", jobs=all_jobs)

@app.route("/results")
def results():
    conn = sqlite3.connect("resume_screening.db")
    cursor = conn.cursor()
    job_filter = request.args.get("job_id", "all")
    status_filter = request.args.get("status", "all")

    query = """
        SELECT sr.id, c.name, c.email, jd.title, sr.match_score,
               sr.matched_skills, sr.missing_skills, sr.status, sr.screened_at
        FROM screening_results sr
        JOIN candidates c ON sr.candidate_id = c.id
        JOIN job_descriptions jd ON sr.job_id = jd.id
        WHERE 1=1
    """
    params = []
    if job_filter != "all":
        query += " AND sr.job_id = ?"
        params.append(job_filter)
    if status_filter != "all":
        query += " AND sr.status = ?"
        params.append(status_filter)
    query += " ORDER BY sr.match_score DESC"

    cursor.execute(query, params)
    all_results = cursor.fetchall()
    cursor.execute("SELECT id, title FROM job_descriptions")
    all_jobs = cursor.fetchall()
    conn.close()
    return render_template("results.html", results=all_results, jobs=all_jobs,
                           job_filter=job_filter, status_filter=status_filter)

@app.route("/results/delete/<int:result_id>")
def delete_result(result_id):
    conn = sqlite3.connect("resume_screening.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM screening_results WHERE id = ?", (result_id,))
    conn.commit()
    conn.close()
    flash("Result deleted.", "info")
    return redirect(url_for("results"))

if __name__ == "__main__":
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    init_db()
    app.run(debug=True)
