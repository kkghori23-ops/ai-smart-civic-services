# AI Smart Civic Services

An AI-powered civic complaint & service-management platform built for the
"AI Smart Civic Services" hackathon. Citizens submit local-service complaints;
AI classifies the category, predicts urgency, and generates a summary for the
service team. Admins manage, filter, and track complaints on a live dashboard.

---

## 1. Problem Solved

Citizens face broken streetlights, potholes, garbage overflow, water leaks,
drainage issues, and unsafe public areas — but reporting is fragmented and
service teams struggle to know what's urgent. This app turns an unstructured
complaint into structured, actionable information automatically using AI.

## 2. AI Features (Mandatory Requirement)

| AI Feature | Technique | What it receives | What it returns |
|---|---|---|---|
| **Category Classification** | Trained ML model (TF-IDF + Multinomial Naive Bayes, scikit-learn) | Raw complaint text | Category: Water / Road / Electricity / Waste / Drainage / Safety / Other + confidence score |
| **Priority Prediction** | Explainable rule-based keyword-severity scoring | Raw complaint text | Priority: Low / Medium / High / Critical + matched keywords |
| **AI Summarization** | Extractive summarization | Raw complaint text + AI results | Short actionable one-line summary for the service team |

**Limitations:** the classifier is trained on a small bundled seed dataset
(~34 examples), so very unusual or multi-topic complaints may be classified
with lower confidence. Priority is rule-based (not learned) by design, so it
can be manually tuned by editing `SEVERITY_KEYWORDS` in `ai_service.py`.

## Admin Login, Sign Up & Password Recovery

The admin dashboard (`/admin`) is protected by a login system with sign up and forgot-password support.

- **Default account:** username `admin`, password `civic2026` (created automatically the first time the app runs)
- **Sign up:** visit `/signup` to create a new admin account with your own username, password, and a security question.
- **Forgot password:** visit `/forgot-password`, enter your username, answer your security question, and set a new password.

Passwords and security-question answers are hashed (never stored in plain text) using Werkzeug's `generate_password_hash`. Admin accounts are stored in `backend/data/admins.csv`, kept separate from complaint data.

## New Features

- 🔐 **Admin login, sign up, and forgot-password recovery** — full account system, hashed credentials.
- 🔍 **Search** — search complaints by description or location.
- 🗑️ **Delete** — remove a complaint permanently from the admin table.
- ⬇️ **Export CSV** — download all complaints as a CSV file.
- 📈 **Trend chart** — a 4th chart showing complaints submitted per day.
- 🎨 **Redesigned UI** — gradient hero banner, Poppins/Inter fonts, hover effects, polished auth pages.

## 3. Architecture

```
Citizen UI (HTML/CSS/JS) ──┐
                            ├──> Flask API (app.py) ──> ComplaintManager ──┬──> AIService (classify/prioritize/summarize)
Admin Dashboard (HTML/JS) ─┘                                              └──> DatabaseManager ──> complaints.csv
```

**OOP classes (backend/):**
- `models.py` → `Complaint` — the data entity
- `ai_service.py` → `AIService` — all AI logic (mandatory AI component)
- `database_manager.py` → `DatabaseManager` — CSV read/write only
- `complaint_manager.py` → `ComplaintManager` — business logic, connects AI + DB, statistics
- `app.py` → Flask routes (API layer) + serves the frontend

## 4. Project Structure

```
civic-project/
├── backend/
│   ├── app.py                 # Flask API + frontend server
│   ├── models.py               # Complaint class
│   ├── ai_service.py           # AIService class (AI logic)
│   ├── complaint_manager.py    # ComplaintManager class (business logic + stats)
│   ├── database_manager.py     # DatabaseManager class (CSV storage)
│   ├── seed_data.py            # Script to populate sample data
│   ├── requirements.txt
│   └── data/
│       └── complaints.csv      # Auto-created CSV "database"
├── frontend/
│   ├── index.html              # Citizen complaint submission page
│   ├── admin.html              # Admin dashboard (stats + management)
│   ├── style.css
│   ├── app.js                  # Citizen page logic
│   └── admin.js                # Admin dashboard logic (charts, filters)
└── README.md
```

---

## 5. Step-by-Step Setup in VS Code

### Step 1 — Install prerequisites
1. Install **Python 3.10+** from [python.org](https://python.org) (check "Add to PATH" during install).
2. Install **VS Code** from [code.visualstudio.com](https://code.visualstudio.com).
3. In VS Code, install the **Python extension** (Extensions panel → search "Python" by Microsoft → Install).

### Step 2 — Open the project
1. Unzip the project folder you downloaded.
2. Open VS Code → `File → Open Folder` → select the `civic-project` folder.

### Step 3 — Open a terminal in VS Code
- Menu: `Terminal → New Terminal` (or press `` Ctrl+` ``).

### Step 4 — Create a virtual environment (recommended)
```bash
cd backend
python -m venv venv
```
Activate it:
- **Windows:** `venv\Scripts\activate`
- **Mac/Linux:** `source venv/bin/activate`

### Step 5 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 6 — Generate sample data (optional but recommended)
This fills `data/complaints.csv` with 12 sample complaints so the dashboard
has data to show immediately.
```bash
python seed_data.py
```

### Step 7 — Run the backend server
```bash
python app.py
```
You should see:
```
 * Running on http://127.0.0.1:5000
```

### Step 8 — Open the app in your browser
- **Citizen page:** http://127.0.0.1:5000/
- **Admin dashboard:** http://127.0.0.1:5000/admin

The Flask server serves both the API **and** the frontend from one port —
you do not need a separate frontend server.

### Step 9 — Try it out
1. On the citizen page, submit a complaint (e.g. *"There is a large water
   leak near the main road"*, location: *"Main Road"*).
2. Watch the AI classify it (category, priority, department, summary).
3. Go to `/admin` to see it appear in the table and update the statistics
   charts. Try filtering by category/priority/status and changing a
   complaint's status.

### Step 10 (Optional) — VS Code debugging
Press `F5` in VS Code with `app.py` open (select "Python File" as the debug
configuration) to run with breakpoints.

---

## 6. API Reference

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/complaints` | Submit a new complaint (runs the AI pipeline) |
| GET | `/api/complaints` | List complaints (optional `?category=&priority=&status=`) |
| PATCH | `/api/complaints/<id>` | Update status / assigned_department |
| GET | `/api/statistics` | Aggregated statistics for the dashboard |
| POST | `/api/ai/test` | Run the AI on arbitrary text without saving it |

## 7. Deployment

To deploy publicly (e.g. Render, Railway, PythonAnywhere):
1. Push this project to a GitHub repository.
2. Create a new **Web Service** on your chosen platform, pointing to the
   `backend/` folder.
3. Set the start command to: `python app.py` (or use `gunicorn app:app` for
   production — add `gunicorn` to `requirements.txt`).
4. Set the build command to: `pip install -r requirements.txt`.

## 8. Testing the AI (evidence)

Example inputs and outputs observed during testing:

| Input | Category | Priority | Keywords matched |
|---|---|---|---|
| "There is a large water leak near the main road and traffic is becoming difficult." | Water | Medium | leak |
| "Transformer sparking near school, very dangerous" | Electricity | Critical | danger, dangerous, sparking |
| "Damaged road with big pothole causing accidents near my house" | Road | Critical | accident, damaged, pothole |
| "Garbage bin overflowing near market" | Waste | Medium | overflow |

Run `python app.py` then POST to `/api/ai/test` to try your own examples.
