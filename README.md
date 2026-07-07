# 🏥 Healthcare Analytics & Patient Sentiment Dashboard

A professional, interactive dashboard for analyzing patient feedback, satisfaction,
wait times, and sentiment across hospital departments — built with **Streamlit**,
**Plotly**, and **TextBlob**.

---

## Project Structure

```
healthcare_analytics_dashboard/
│
├── app.py                     # Main Streamlit dashboard application
├── generate_data.py           # Generates synthetic patient feedback dataset
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── .streamlit/
│   └── config.toml            # Dark theme configuration
└── data/
    └── patient_feedback.csv   # Generated dataset (created after step 3 below)
```

---

## Features

- **KPI summary row**: total patients, avg satisfaction, avg wait time, avg sentiment polarity, % positive feedback
- **Overview tab**: patient volume by department, sentiment distribution, satisfaction trend over time, wait time vs satisfaction scatter
- **Sentiment Analysis tab**: TextBlob-powered polarity & subjectivity analysis, keyword frequency, sample feedback browser
- **Department Insights tab**: satisfaction by department, sentiment mix, wait time box plots, doctor-level performance table
- **Raw Data tab**: filterable data table with CSV export
- **Sidebar filters**: department, date range, sentiment
- **CSV upload**: analyze your own patient feedback data instead of the sample dataset

---

## Step-by-Step Setup (VS Code)

### 1. Prerequisites
- Install [Python 3.9+](https://www.python.org/downloads/)
- Install [VS Code](https://code.visualstudio.com/) with the **Python extension**

### 2. Open the project
1. Unzip the downloaded project folder.
2. Open VS Code → `File > Open Folder` → select `healthcare_analytics_dashboard`.

### 3. Create a virtual environment (recommended)
Open the VS Code terminal (`` Ctrl+` ``) and run:

```bash
python -m venv venv
```

Activate it:
- **Windows (PowerShell):** `venv\Scripts\Activate.ps1`
- **Windows (cmd):** `venv\Scripts\activate.bat`
- **macOS/Linux:** `source venv/bin/activate`

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

TextBlob also needs its NLTK corpora downloaded once:

```bash
python -m textblob.download_corpora
```

### 5. Generate the sample dataset

```bash
python generate_data.py
```

This creates `data/patient_feedback.csv` with ~600 synthetic patient visit records.

### 6. Run the dashboard

```bash
streamlit run app.py
```

VS Code / your terminal will show something like:

```
Local URL: http://localhost:8501
Network URL: http://192.168.x.x:8501
```

Your browser should open automatically. If not, open **http://localhost:8501** manually.

### 7. Stop the app
Press `Ctrl+C` in the terminal.

---

## Using Your Own Data

Upload a CSV from the sidebar with these exact columns:

| column               | type   | example              |
|----------------------|--------|----------------------|
| patient_id           | text   | P00001               |
| visit_date           | date   | 2026-03-14           |
| department           | text   | Cardiology           |
| doctor               | text   | Dr. Mehta            |
| age                  | number | 45                   |
| gender               | text   | Male                 |
| wait_time_minutes    | number | 22                   |
| satisfaction_score   | number | 4                    |
| feedback_text        | text   | "Very attentive..."  |

The app re-runs TextBlob sentiment analysis automatically on upload.

---

## Troubleshooting

- **`streamlit: command not found`** → make sure your virtual environment is activated and `pip install -r requirements.txt` succeeded.
- **Port already in use** → run `streamlit run app.py --server.port 8502`.
- **TextBlob corpora error** → re-run `python -m textblob.download_corpora`.
- **Blank dashboard / "No data found"** → make sure you ran `python generate_data.py` before `streamlit run app.py`.

---

## Deploying to Streamlit Community Cloud (optional)

1. Push this folder to a GitHub repo.
2. Go to [share.streamlit.io](https://share.streamlit.io) → "New app" → select the repo, branch, and `app.py`.
3. Make sure `data/patient_feedback.csv` is committed (or add a startup step that runs `generate_data.py`).
4. Deploy — Streamlit Cloud installs `requirements.txt` automatically.

---

Built with ❤️ using Streamlit, Plotly, and TextBlob.
