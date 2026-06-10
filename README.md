# WHY NO CLIENT? - Business Reality Analyzer

Brutally honest Flask web app that diagnoses why a business is not getting clients.

## Stack

- Backend: Python + Flask
- Frontend: HTML, CSS, Vanilla JS
- Database: SQLite (`database.db`)
- Analysis logic: Transparent rule-based scoring engine (no external AI APIs)

## Features

- Scores 10 client-acquisition dimensions (0-10 each)
- Calculates overall failure score (0-100) and risk level (LOW/MEDIUM/HIGH)
- Generates:
  - HARSH REALITY CHECK
  - Top 5 rejection reasons
  - Priority fix checklist
  - 7-day action plan
  - 30-day improvement roadmap
- Saves every report with timestamp in SQLite
- Supports compare past vs now for the same business name
- Printable/downloadable report via browser print

## Project Structure

```text
why_no_client_analyzer/
│
├── app.py
├── analyzer.py
├── scoring.py
├── database.db
├── requirements.txt
│
├── templates/
│   ├── index.html
│   ├── analyze.html
│   └── result.html
│
├── static/
│   ├── css/style.css
│   └── js/main.js
│
└── README.md
```

## Run

```bash
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

## Notes

- Analysis is deterministic and explainable.
- No fake AI claims.
- You can inspect scoring rules directly in `scoring.py`.
