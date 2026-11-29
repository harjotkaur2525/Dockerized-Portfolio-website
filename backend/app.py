import os
import sqlite3
from functools import wraps
from pathlib import Path

from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_mail import Mail, Message
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.getenv("DATA_DIR", str(BASE_DIR / "data")))
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", str(BASE_DIR / "uploads")))
DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
DATABASE = DATA_DIR / "portfolio.db"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "pdf"}

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-before-deployment")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.getenv("COOKIE_SECURE", "false").lower() == "true"
app.config["MAIL_SERVER"] = os.getenv("MAIL_SERVER", "smtp.gmail.com")
app.config["MAIL_PORT"] = int(os.getenv("MAIL_PORT", "587"))
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME", "")
app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD", "")
app.config["MAIL_DEFAULT_SENDER"] = os.getenv("MAIL_USERNAME", "")
app.config["CONTACT_RECEIVER"] = os.getenv("CONTACT_RECEIVER", os.getenv("MAIL_USERNAME", ""))

csrf = CSRFProtect(app)
limiter = Limiter(get_remote_address, app=app, default_limits=[])
mail = Mail(app)
admin_password = os.getenv("ADMIN_PASSWORD", "")
admin_password_hash = generate_password_hash(admin_password) if admin_password else ""


def connect_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with connect_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                subject TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                technologies TEXT DEFAULT '',
                project_url TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        count = db.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
        if count == 0:
            db.execute(
                "INSERT INTO projects (title, description, technologies, project_url) VALUES (?, ?, ?, ?)",
                ("SafeWaste AI", "AI-powered biomedical waste classification system. See the existing portfolio case study for details.", "Flask, PyTorch, ResNet-18, OpenCV, SQLite", "https://github.com/pixelledbot/SafeWasteAI")
            )


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)
    return wrapped


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/api/projects")
def public_projects():
    with connect_db() as db:
        rows = db.execute(
            "SELECT id, title, description, technologies, project_url FROM projects ORDER BY id DESC"
        ).fetchall()
    return jsonify([dict(row) for row in rows])


@app.post("/api/contact")
@csrf.exempt
@limiter.limit("5 per hour")
def contact():
    if not request.is_json:
        return jsonify({"message": "Send the form as JSON."}), 415

    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    subject = str(data.get("subject", "")).strip()
    message = str(data.get("message", "")).strip()

    if not all([name, email, subject, message]) or "@" not in email:
        return jsonify({"message": "Please complete all fields with a valid email address."}), 400

    with connect_db() as db:
        db.execute(
            "INSERT INTO messages (name, email, subject, message) VALUES (?, ?, ?, ?)",
            (name[:100], email[:200], subject[:150], message[:5000])
        )

    mail_sent = False
    if app.config["MAIL_USERNAME"] and app.config["MAIL_PASSWORD"] and app.config["CONTACT_RECEIVER"]:
        try:
            email_message = Message(
                subject=f"Portfolio contact: {subject}",
                recipients=[app.config["CONTACT_RECEIVER"]],
                body=f"From: {name}\nEmail: {email}\n\n{message}"
            )
            mail.send(email_message)
            mail_sent = True
        except Exception:
            app.logger.exception("Email delivery failed")

    return jsonify({
        "message": "Your message was saved. Email notification was sent." if mail_sent
        else "Your message was saved. Email is not configured yet."
    }), 200


@app.route("/admin/login", methods=["GET", "POST"])
@limiter.limit("5 per 15 minutes", methods=["POST"])
def admin_login():
    if request.method == "POST":
        username = os.getenv("ADMIN_USERNAME", "")
        entered_username = request.form.get("username", "")
        entered_password = request.form.get("password", "")
        if username and admin_password_hash and entered_username == username and check_password_hash(
            admin_password_hash, entered_password
        ):
            session.clear()
            session["admin_logged_in"] = True
            return redirect(url_for("admin_dashboard"))
        flash("Invalid username or password.", "error")
    return render_template("login.html")


@app.post("/admin/logout")
@admin_required
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


@app.get("/admin")
@admin_required
def admin_dashboard():
    with connect_db() as db:
        messages = db.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
        projects = db.execute("SELECT * FROM projects ORDER BY id DESC").fetchall()
    return render_template("dashboard.html", messages=messages, projects=projects)


@app.route("/admin/projects", methods=["GET", "POST"])
@app.route("/admin/projects/<int:project_id>", methods=["GET", "POST"])
@admin_required
def manage_project(project_id=None):
    with connect_db() as db:
        project = db.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone() if project_id else None
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            technologies = request.form.get("technologies", "").strip()
            project_url = request.form.get("project_url", "").strip()
            if not title or not description:
                flash("Title and description are required.", "error")
            elif project_id:
                db.execute(
                    "UPDATE projects SET title=?, description=?, technologies=?, project_url=? WHERE id=?",
                    (title, description, technologies, project_url, project_id)
                )
                flash("Project updated.", "success")
                return redirect(url_for("admin_dashboard"))
            else:
                db.execute(
                    "INSERT INTO projects (title, description, technologies, project_url) VALUES (?, ?, ?, ?)",
                    (title, description, technologies, project_url)
                )
                flash("Project added.", "success")
                return redirect(url_for("admin_dashboard"))
    return render_template("project_form.html", project=project)


@app.post("/admin/projects/<int:project_id>/delete")
@admin_required
def delete_project(project_id):
    with connect_db() as db:
        db.execute("DELETE FROM projects WHERE id = ?", (project_id,))
    flash("Project deleted.", "success")
    return redirect(url_for("admin_dashboard"))


@app.post("/admin/upload")
@admin_required
def upload_file():
    file = request.files.get("file")
    if not file or not file.filename or not allowed_file(file.filename):
        flash("Choose a PNG, JPG, WEBP, or PDF file.", "error")
        return redirect(url_for("admin_dashboard"))
    filename = secure_filename(file.filename)
    target = UPLOAD_DIR / filename
    if target.exists():
        target = UPLOAD_DIR / f"{target.stem}-{os.urandom(4).hex()}{target.suffix}"
    file.save(target)
    flash(f"Uploaded: {target.name}", "success")
    return redirect(url_for("admin_dashboard"))


init_db()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
