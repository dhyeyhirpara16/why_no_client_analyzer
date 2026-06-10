import json
import os
import sqlite3
import tempfile
from pathlib import Path
from typing import Any

from flask import Flask, redirect, render_template, request, url_for

from analyzer import build_analysis_output, compare_reports
from scoring import calculate_all_scores


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database.db"
FALLBACK_DB_PATH = Path(tempfile.gettempdir()) / "why_no_client_analyzer.db"

app = Flask(__name__)


def get_connection() -> sqlite3.Connection:
    candidates = [DB_PATH, FALLBACK_DB_PATH]
    last_error: sqlite3.OperationalError | None = None

    for db_candidate in candidates:
        try:
            conn = sqlite3.connect(db_candidate)
            conn.row_factory = sqlite3.Row
            # Some mounted environments block SQLite file journaling; keep journal in memory.
            conn.execute("PRAGMA journal_mode=MEMORY;")
            conn.execute("PRAGMA synchronous=NORMAL;")
            return conn
        except sqlite3.OperationalError as exc:
            last_error = exc

    if last_error:
        raise last_error
    raise sqlite3.OperationalError("Unable to establish SQLite connection.")


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                business_name TEXT NOT NULL,
                business_type TEXT NOT NULL,
                website_url TEXT,
                social_link TEXT,
                services_offered TEXT NOT NULL,
                pricing_range TEXT NOT NULL,
                target_audience TEXT NOT NULL,
                monthly_leads INTEGER NOT NULL,
                monthly_closed_clients INTEGER NOT NULL,
                biggest_frustration TEXT NOT NULL,
                overall_failure_score INTEGER NOT NULL,
                risk_level TEXT NOT NULL,
                dimension_scores TEXT NOT NULL,
                harsh_reality TEXT NOT NULL,
                top_reasons TEXT NOT NULL,
                fix_priorities TEXT NOT NULL,
                action_plan_7d TEXT NOT NULL,
                roadmap_30d TEXT NOT NULL
            )
            """
        )
        conn.commit()


def normalize_form(raw_form: dict[str, Any]) -> dict[str, Any]:
    def to_int(value: str) -> int:
        try:
            return max(0, int(value))
        except (TypeError, ValueError):
            return 0

    data = {
        "business_name": raw_form.get("business_name", "").strip(),
        "business_type": raw_form.get("business_type", "").strip(),
        "website_url": raw_form.get("website_url", "").strip(),
        "social_link": raw_form.get("social_link", "").strip(),
        "services_offered": raw_form.get("services_offered", "").strip(),
        "pricing_range": raw_form.get("pricing_range", "").strip(),
        "target_audience": raw_form.get("target_audience", "").strip(),
        "monthly_leads": to_int(raw_form.get("monthly_leads", "0")),
        "monthly_closed_clients": to_int(raw_form.get("monthly_closed_clients", "0")),
        "biggest_frustration": raw_form.get("biggest_frustration", "").strip(),
    }
    return data


def save_report(data: dict[str, Any], analysis: dict[str, Any]) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO reports (
                business_name, business_type, website_url, social_link,
                services_offered, pricing_range, target_audience,
                monthly_leads, monthly_closed_clients, biggest_frustration,
                overall_failure_score, risk_level, dimension_scores,
                harsh_reality, top_reasons, fix_priorities, action_plan_7d, roadmap_30d
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["business_name"],
                data["business_type"],
                data["website_url"],
                data["social_link"],
                data["services_offered"],
                data["pricing_range"],
                data["target_audience"],
                data["monthly_leads"],
                data["monthly_closed_clients"],
                data["biggest_frustration"],
                analysis["overall_failure_score"],
                analysis["risk_level"],
                json.dumps(analysis["dimension_scores"]),
                json.dumps(analysis["harsh_reality"]),
                json.dumps(analysis["top_reasons"]),
                json.dumps(analysis["fix_priorities"]),
                json.dumps(analysis["action_plan_7d"]),
                json.dumps(analysis["roadmap_30d"]),
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)


def fetch_report(report_id: int) -> sqlite3.Row | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM reports WHERE id = ?", (report_id,)).fetchone()
        return row


def fetch_previous_report(current_id: int, business_name: str) -> sqlite3.Row | None:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT * FROM reports
            WHERE business_name = ? AND id < ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (business_name, current_id),
        ).fetchone()
        return row


def decode_report_row(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "created_at": row["created_at"],
        "business_name": row["business_name"],
        "business_type": row["business_type"],
        "website_url": row["website_url"] or "",
        "social_link": row["social_link"] or "",
        "services_offered": row["services_offered"],
        "pricing_range": row["pricing_range"],
        "target_audience": row["target_audience"],
        "monthly_leads": row["monthly_leads"],
        "monthly_closed_clients": row["monthly_closed_clients"],
        "biggest_frustration": row["biggest_frustration"],
        "overall_failure_score": row["overall_failure_score"],
        "risk_level": row["risk_level"],
        "dimension_scores": json.loads(row["dimension_scores"]),
        "harsh_reality": json.loads(row["harsh_reality"]),
        "top_reasons": json.loads(row["top_reasons"]),
        "fix_priorities": json.loads(row["fix_priorities"]),
        "action_plan_7d": json.loads(row["action_plan_7d"]),
        "roadmap_30d": json.loads(row["roadmap_30d"]),
    }


@app.route("/")
def index():
    with get_connection() as conn:
        latest_reports = conn.execute(
            "SELECT id, business_name, created_at, overall_failure_score, risk_level FROM reports ORDER BY id DESC LIMIT 5"
        ).fetchall()
    return render_template("index.html", latest_reports=latest_reports)


@app.route("/analyze", methods=["GET", "POST"])
def analyze():
    if request.method == "GET":
        return render_template("analyze.html")

    form_data = normalize_form(request.form.to_dict())
    score_result = calculate_all_scores(form_data)
    analysis = build_analysis_output(form_data, score_result)
    report_id = save_report(form_data, analysis)

    return redirect(url_for("result", report_id=report_id))


@app.route("/result/<int:report_id>")
def result(report_id: int):
    row = fetch_report(report_id)
    if row is None:
        return redirect(url_for("index"))

    report = decode_report_row(row)
    previous_row = fetch_previous_report(report["id"], report["business_name"])
    comparison = None
    if previous_row is not None:
        previous = decode_report_row(previous_row)
        comparison = compare_reports(previous, report)

    return render_template("result.html", report=report, comparison=comparison)


@app.route("/history/<int:report_id>")
def history(report_id: int):
    return redirect(url_for("result", report_id=report_id))


if __name__ == "__main__":
    init_db()
    debug_mode = os.getenv("FLASK_DEBUG", "0") == "1"
    app.run(debug=debug_mode, use_reloader=False)
