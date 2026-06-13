# 🤖 AI Resume Screening System

An AI-powered web application that automatically screens and ranks resumes against job descriptions using NLP-based keyword extraction. Built with Python, Flask, and SQLite.

---

## 🚀 Features

- 📋 Add and manage multiple job descriptions with required skills
- 📤 Upload resumes in `.txt` or `.pdf` format
- 🔍 Automatically extracts skills from resumes using NLP keyword matching
- 📊 Scores each resume against the job's required skills (0–100%)
- ✅ Classifies candidates as **Suitable**, **Consider**, or **Reject**
- 💾 Stores all results in SQLite database
- 🔎 Filter results by job role and candidate status
- 🖥️ Clean web dashboard to manage everything

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Database | SQLite |
| NLP | Keyword Extraction (skill matching) |
| Frontend | HTML, CSS (Jinja2 templates) |
| File Parsing | pdfplumber (PDF), built-in (TXT) |

---

## 📁 Project Structure

```
ai-resume-screening-system/
│
├── app.py                  # Main Flask application & AI screening logic
├── requirements.txt        # Python dependencies
├── resume_screening.db     # SQLite database (auto-created on first run)
│
├── templates/
│   ├── base.html           # Base layout with navbar
│   ├── index.html          # Dashboard
│   ├── jobs.html           # Job descriptions management
│   ├── upload.html         # Resume upload page
│   └── results.html        # Screening results with filters
│
└── uploads/                # Uploaded resume files (auto-created)
```

---

## ⚙️ Setup & Run

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/ai-resume-screening-system.git
cd ai-resume-screening-system
```

### 2. Create a virtual environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
python app.py
```

### 5. Open in browser
```
http://127.0.0.1:5000
```

---

## 📸 How It Works

1. **Add a Job Description** — Enter job title and required skills (comma separated)
2. **Upload a Resume** — Upload candidate's resume as `.txt` or `.pdf`
3. **AI Screening** — System extracts skills from resume and matches against job requirements
4. **Get Results** — Each candidate gets a match score and status (Suitable / Consider / Reject)
5. **Filter & Manage** — View and filter all results from the dashboard

---

## 🎯 Screening Logic

```
Match Score = (Matched Skills / Total Required Skills) × 100

Score ≥ 70%  →  ✅ Suitable
Score 40–69% →  🟡 Consider  
Score < 40%  →  ❌ Reject
```

---

## 👨‍💻 Author

**Charan Teja E.**  
B.Tech CSE | Sreyas Institute of Engineering & Technology  
[LinkedIn](https://www.linkedin.com/in/charanteja99)

---

## 📄 License

MIT License
