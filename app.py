"""CivicSphere 2.0 - a student-level Maharashtra certificate guidance portal.

This application provides general guidance only. It does not submit applications
or determine official eligibility. Always verify current rules on the official
Maharashtra Government portal before applying.
"""
from __future__ import annotations

import hmac
import os
import re
import secrets
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

from flask import (
    Flask, abort, flash, g, redirect, render_template, request,
    session, url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(exist_ok=True)
DATABASE = INSTANCE_DIR / "civicsphere.db"

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("CIVICSPHERE_SECRET_KEY", "dev-only-change-this-key"),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "0") == "1",
)

OFFICIAL_PORTAL = "https://aaplesarkar.mahaonline.gov.in/"

# These are sample guidance notes, not an official or exhaustive document list.
CERTIFICATES: list[dict[str, Any]] = [
    {
        "slug": "income-certificate",
        "name": "Income Certificate",
        "short": "A record used when an organisation asks for proof of family or personal income.",
        "category": "Revenue Department",
        "color": "mint",
        "symbol": "₹",
        "purpose": "Income certificates are commonly requested for selected education benefits, fee concessions, schemes and other services where income proof is required.",
        "documents": [
            ("identity-proof", "Identity proof", "For example, an accepted government identity document."),
            ("address-proof", "Address proof", "A document that supports your current or permanent address."),
            ("income-evidence", "Income evidence", "For example, salary details, income records or other evidence requested for your situation."),
            ("photo", "Recent photograph", "Only if requested by the service or application centre."),
        ],
        "steps": [
            "Check the exact service name and current requirements on the official portal.",
            "Prepare the documents requested for your circumstances.",
            "Use the official portal or an authorised service centre to submit the application.",
            "Keep the acknowledgement or application reference provided after submission.",
        ],
        "note": "The authority may ask for additional proof depending on the applicant and purpose.",
    },
    {
        "slug": "caste-certificate",
        "name": "Caste Certificate",
        "short": "A document used to establish caste-category details for services that require it.",
        "category": "Revenue Department",
        "color": "lavender",
        "symbol": "▤",
        "purpose": "A caste certificate may be required for specific educational admissions, welfare schemes and other government services. The competent authority decides whether the evidence is sufficient.",
        "documents": [
            ("identity-proof", "Identity proof", "An accepted identity document for the applicant."),
            ("address-proof", "Address proof", "A document supporting the applicant's address."),
            ("caste-evidence", "Caste-related supporting evidence", "Family, school or other records that the authority accepts for the case."),
            ("family-records", "Family or relationship records", "Only where needed to connect supporting records to the applicant."),
        ],
        "steps": [
            "Read the official instructions for the applicant's category and circumstances.",
            "Collect the supporting records specified by the authority.",
            "Submit through the official channel or an authorised service centre.",
            "Save the acknowledgement and follow the official instructions for any further verification.",
        ],
        "note": "Evidence requirements can differ by case. Do not treat this sample list as a final checklist.",
    },
    {
        "slug": "domicile-certificate",
        "name": "Domicile Certificate",
        "short": "A document used to support a person's place-of-residence or domicile claim.",
        "category": "Revenue Department",
        "color": "peach",
        "symbol": "⌂",
        "purpose": "A domicile certificate may be requested for certain education, employment or public-service processes. The rules depend on the specific service and the applicant's circumstances.",
        "documents": [
            ("identity-proof", "Identity proof", "An accepted identity document for the applicant."),
            ("residence-evidence", "Residence evidence", "Records that support the period and place of residence requested by the authority."),
            ("birth-school-record", "Birth or school records", "Only the records relevant to the applicant's case and the official instructions."),
            ("photo", "Recent photograph", "Only if requested by the service or application centre."),
        ],
        "steps": [
            "Confirm the exact domicile service and its current eligibility rules.",
            "Check which residence-period evidence applies to your situation.",
            "Prepare the required records and submit through an official channel.",
            "Keep the acknowledgement and follow any verification instructions.",
        ],
        "note": "Residence-period rules and accepted evidence must be checked on the official service page.",
    },
    {
        "slug": "non-creamy-layer-certificate",
        "name": "Non-Creamy Layer Certificate",
        "short": "A certificate used for certain applicable reservation-related services.",
        "category": "Revenue Department",
        "color": "blue",
        "symbol": "✓",
        "purpose": "The certificate may be relevant where a particular admission, recruitment or scheme asks for Non-Creamy Layer status. Check the service notice to confirm whether it is required and which rules apply.",
        "documents": [
            ("identity-proof", "Identity proof", "An accepted identity document for the applicant."),
            ("address-proof", "Address proof", "A document supporting the applicant's address."),
            ("caste-certificate", "Relevant caste certificate or record", "As specified in the current official instructions."),
            ("income-evidence", "Family income evidence", "Records for the period and format required by the authority."),
        ],
        "steps": [
            "Read the relevant admission, recruitment or scheme notice first.",
            "Check the latest official Non-Creamy Layer requirements for your case.",
            "Collect the records in the format specified by the authority.",
            "Apply through the official channel and retain the acknowledgement.",
        ],
        "note": "Income limits, validity and supporting-document rules may change. Verify them before applying.",
    },
]


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_error: Exception | None = None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    db = sqlite3.connect(DATABASE)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS checklist_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            certificate_slug TEXT NOT NULL,
            item_key TEXT NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0,
            UNIQUE(user_id, certificate_slug, item_key),
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        """
    )
    db.commit()
    db.close()


@app.before_request
def protect_post_forms() -> None:
    if request.method == "POST":
        expected = session.get("_csrf_token", "")
        submitted = request.form.get("_csrf_token", "")
        if not expected or not submitted or not hmac.compare_digest(expected, submitted):
            abort(400, description="This form expired. Please go back and try again.")


@app.context_processor
def inject_shared_values() -> dict[str, Any]:
    def csrf_token() -> str:
        token = session.get("_csrf_token")
        if not token:
            token = secrets.token_hex(24)
            session["_csrf_token"] = token
        return token

    user = None
    user_id = session.get("user_id")
    if user_id:
        user = get_db().execute(
            "SELECT id, name, email FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        if user is None:
            session.pop("user_id", None)
    return {
        "current_user": user,
        "csrf_token": csrf_token,
        "official_portal": OFFICIAL_PORTAL,
    }


def find_certificate(slug: str) -> dict[str, Any] | None:
    return next((item for item in CERTIFICATES if item["slug"] == slug), None)


def login_required(view):
    from functools import wraps

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please sign in to use your saved checklist.", "info")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


@app.get("/")
def home():
    return render_template("index.html", certificates=CERTIFICATES[:3], page_title="Home")


@app.get("/certificates")
def certificates():
    return render_template("certificates.html", certificates=CERTIFICATES, page_title="Certificates")


@app.route("/certificate/<slug>", methods=["GET", "POST"])
def certificate_detail(slug: str):
    certificate = find_certificate(slug)
    if certificate is None:
        abort(404)

    saved_items: set[str] = set()
    user_id = session.get("user_id")
    if user_id:
        rows = get_db().execute(
            "SELECT item_key FROM checklist_progress WHERE user_id = ? AND certificate_slug = ? AND completed = 1",
            (user_id, slug),
        ).fetchall()
        saved_items = {row["item_key"] for row in rows}

    if request.method == "POST":
        if not user_id:
            flash("Sign in to save your checklist progress.", "info")
            return redirect(url_for("login"))
        submitted = set(request.form.getlist("completed_items"))
        allowed = {item[0] for item in certificate["documents"]}
        submitted.intersection_update(allowed)
        db = get_db()
        for item_key, _label, _description in certificate["documents"]:
            db.execute(
                """INSERT INTO checklist_progress (user_id, certificate_slug, item_key, completed)
                   VALUES (?, ?, ?, ?)
                   ON CONFLICT(user_id, certificate_slug, item_key)
                   DO UPDATE SET completed = excluded.completed""",
                (user_id, slug, item_key, 1 if item_key in submitted else 0),
            )
        db.commit()
        flash("Your document checklist has been saved.", "success")
        return redirect(url_for("certificate_detail", slug=slug))

    return render_template(
        "certificate_detail.html", certificate=certificate,
        saved_items=saved_items, page_title=certificate["name"],
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        errors = []
        if len(name) < 2 or len(name) > 60:
            errors.append("Enter a name between 2 and 60 characters.")
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            errors.append("Enter a valid email address.")
        if len(password) < 8:
            errors.append("Your password must contain at least 8 characters.")
        if errors:
            for error in errors:
                flash(error, "error")
        else:
            try:
                db = get_db()
                cursor = db.execute(
                    "INSERT INTO users (name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
                    (name, email, generate_password_hash(password), datetime.now().isoformat(timespec="minutes")),
                )
                db.commit()
                session.clear()
                session["user_id"] = cursor.lastrowid
                flash("Your CivicSphere account is ready.", "success")
                return redirect(url_for("dashboard"))
            except sqlite3.IntegrityError:
                flash("An account with this email already exists. Please sign in.", "error")
    return render_template("auth.html", mode="register", page_title="Create account")


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = get_db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            flash("Welcome back.", "success")
            return redirect(url_for("dashboard"))
        flash("The email or password is incorrect.", "error")
    return render_template("auth.html", mode="login", page_title="Sign in")


@app.post("/logout")
@login_required
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("home"))


@app.get("/dashboard")
@login_required
def dashboard():
    user = get_db().execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    progress = get_db().execute(
        "SELECT certificate_slug, SUM(completed) AS completed FROM checklist_progress WHERE user_id = ? GROUP BY certificate_slug",
        (session["user_id"],),
    ).fetchall()
    saved = {row["certificate_slug"]: row["completed"] for row in progress}
    progress_cards = []
    for cert in CERTIFICATES:
        if cert["slug"] in saved:
            count = int(saved[cert["slug"]])
            total = len(cert["documents"])
            progress_cards.append({**cert, "completed": count, "total": total, "percent": round(count / total * 100)})
    return render_template(
        "dashboard.html", user=user, progress_cards=progress_cards,
        completed_total=sum(int(v) for v in saved.values()),
        page_title="My dashboard",
    )


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        if len(name) < 2 or len(name) > 60:
            flash("Enter a name between 2 and 60 characters.", "error")
        elif not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            flash("Enter a valid email address.", "error")
        else:
            try:
                db.execute("UPDATE users SET name = ?, email = ? WHERE id = ?", (name, email, session["user_id"]))
                db.commit()
                flash("Your profile has been updated.", "success")
                return redirect(url_for("profile"))
            except sqlite3.IntegrityError:
                flash("That email address is already linked to another account.", "error")
    return render_template("profile.html", user=user, page_title="My profile")


@app.get("/about")
def about():
    return render_template("about.html", page_title="About CivicSphere")


@app.errorhandler(404)
def page_not_found(_error):
    return render_template("404.html", page_title="Page not found"), 404


init_db()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "0") == "1")
