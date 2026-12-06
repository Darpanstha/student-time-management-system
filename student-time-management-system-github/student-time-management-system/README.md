# Student Time Management System

A full-stack **Student Time Management System** built with **Python (Flask)**, **SQLite**, and **HTML/CSS/JavaScript**, plus a standalone static web version (`docs/index.html`) ready for **GitHub Pages**.

## Features
- **Study Timer & Session Logger:** Live stopwatch timer that logs study sessions by subject directly into SQLite (or browser LocalStorage in the static version).
- **Study Alarm:** Custom scheduled alarms using the browser's Web Audio API—no external audio files required.
- **Syllabus Tracker:** Add subjects and topics, mark them completed, track overall progress percentage, and remove entries.
- **Study Time Analysis:** Interactive doughnut chart powered by Chart.js showing time spent per subject alongside recent study logs.
- **PDF Study Report Export:** One-click downloadable PDF summarizing study hours per subject and syllabus completion status.

## Project Structure
```text
student-time-management-system/
├── app.py                  # Flask backend & SQLite database API
├── requirements.txt        # Python dependencies
├── .gitignore              # Git ignore rules
├── README.md               # Project documentation
├── templates/
│   └── index.html          # Frontend template served by Flask
└── docs/
    └── index.html          # Standalone version for GitHub Pages
```

## Local Setup (Python + Flask + SQLite)
1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/student-time-management-system.git
   cd student-time-management-system
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the application:**
   ```bash
   python app.py
   ```
4. Open `http://127.0.0.1:5000` in your browser.

## Deploy Static Version on GitHub Pages
1. Push this repository to GitHub.
2. Go to **Settings > Pages**.
3. Under **Build and deployment**, set **Source** to **Deploy from a branch**, select `main` and folder `/docs`, and click **Save**.
