import os, sqlite3, secrets
from pathlib import Path
from functools import wraps
from flask import Flask, request, jsonify, render_template, redirect, url_for, session, flash
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_mail import Mail, Message
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

ROOT=Path(__file__).resolve().parent
DATA=Path(os.getenv("DATA_DIR",ROOT/"data")); UPLOADS=Path(os.getenv("UPLOAD_DIR",ROOT/"uploads"))
DATA.mkdir(parents=True,exist_ok=True); UPLOADS.mkdir(parents=True,exist_ok=True)
DB=DATA/"portfolio.sqlite3"; ALLOWED={"png","jpg","jpeg","webp","pdf"}
app=Flask(__name__,template_folder="templates")
app.config.update(SECRET_KEY=os.getenv("SECRET_KEY",""),MAX_CONTENT_LENGTH=5*1024*1024,SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE="Lax",SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE","false").lower()=="true",MAIL_SERVER=os.getenv("MAIL_SERVER","smtp.gmail.com"),MAIL_PORT=int(os.getenv("MAIL_PORT","587")),MAIL_USE_TLS=True,MAIL_USERNAME=os.getenv("MAIL_USERNAME",""),MAIL_PASSWORD=os.getenv("MAIL_PASSWORD",""),MAIL_DEFAULT_SENDER=os.getenv("MAIL_USERNAME",""))
if len(app.config["SECRET_KEY"])<32: raise RuntimeError("Set a unique SECRET_KEY (at least 32 characters).")
ADMIN_USER=os.getenv("ADMIN_USERNAME",""); ADMIN_HASH=generate_password_hash(os.getenv("ADMIN_PASSWORD","")) if len(os.getenv("ADMIN_PASSWORD",""))>=12 else ""
if not ADMIN_USER or not ADMIN_HASH: raise RuntimeError("Set ADMIN_USERNAME and ADMIN_PASSWORD (at least 12 characters).")
csrf=CSRFProtect(app); limiter=Limiter(get_remote_address,app=app,default_limits=[]); mail=Mail(app)
def db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init_db():
 with db() as c:
  c.execute("CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY,name TEXT,email TEXT,subject TEXT,message TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
  c.execute("CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY,title TEXT,description TEXT,technologies TEXT,project_url TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
  c.execute("CREATE TABLE IF NOT EXISTS profile(key TEXT PRIMARY KEY,value TEXT)")
  for k,v in {"name":"Harjot Kaur","headline":"Computer Science & Engineering Student","about":"Exploring AI, cybersecurity, DevOps and cloud computing through practical projects.","photo_url":"","resume_url":"/uploads/resume.pdf"}.items(): c.execute("INSERT OR IGNORE INTO profile(key,value) VALUES(?,?)",(k,v))
def profile_data():
 with db() as c: return {r["key"]:r["value"] for r in c.execute("SELECT key,value FROM profile")}
def admin_required(fn):
 @wraps(fn)
 def wrapped(*a,**kw):
  if not session.get("admin"): return redirect(url_for("login"))
  return fn(*a,**kw)
 return wrapped
def allowed(name): return "." in name and name.rsplit(".",1)[1].lower() in ALLOWED
@app.get("/health")
def health(): return jsonify(status="ok")
@app.get("/api/profile")
def public_profile(): return jsonify(profile_data())
@app.get("/api/projects")
def public_projects():
 with db() as c: rows=c.execute("SELECT id,title,description,technologies,project_url FROM projects ORDER BY id DESC").fetchall()
 return jsonify([dict(r) for r in rows])
@app.post("/api/contact")
@csrf.exempt
@limiter.limit("5 per hour")
def contact():
 if not request.is_json:return jsonify(message="Send the form as JSON."),415
 d=request.get_json(silent=True) or {}; name=str(d.get("name","")).strip(); email=str(d.get("email","")).strip(); subject=str(d.get("subject","")).strip(); message=str(d.get("message","")).strip()
 if not all((name,email,subject,message)) or "@" not in email:return jsonify(message="Please complete every field with a valid email."),400
 with db() as c:c.execute("INSERT INTO messages(name,email,subject,message) VALUES(?,?,?,?)",(name[:100],email[:200],subject[:150],message[:5000]))
 sent=False; receiver=os.getenv("CONTACT_RECEIVER",app.config["MAIL_USERNAME"])
 if app.config["MAIL_USERNAME"] and app.config["MAIL_PASSWORD"] and receiver:
  try:mail.send(Message(subject="Portfolio: "+subject,recipients=[receiver],body=f"From: {name} <{email}>\n\n{message}"));sent=True
  except Exception:app.logger.exception("SMTP notification failed")
 return jsonify(message="Message saved and email notification sent." if sent else "Message saved to the portfolio inbox. Email notifications are not configured." )
@app.route("/admin/login",methods=["GET","POST"])
@limiter.limit("5 per 15 minutes",methods=["POST"])
def login():
 if request.method=="POST":
  if request.form.get("username")==ADMIN_USER and check_password_hash(ADMIN_HASH,request.form.get("password","")):
   session.clear();session["admin"]=True;return redirect(url_for("dashboard"))
  flash("Incorrect username or password.")
 return render_template("login.html")
@app.post("/admin/logout")
@admin_required
def logout():session.clear();return redirect(url_for("login"))
@app.get("/admin")
@admin_required
def dashboard():
 with db() as c:
  messages=c.execute("SELECT * FROM messages ORDER BY id DESC").fetchall();projects=c.execute("SELECT * FROM projects ORDER BY id DESC").fetchall()
 return render_template("dashboard.html",messages=messages,projects=projects,profile=profile_data())
@app.post("/admin/profile")
@admin_required
def save_profile():
 for key in ("name","headline","about"):
  value=request.form.get(key,"").strip()
  with db() as c:c.execute("INSERT INTO profile(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",(key,value[:3000]))
 flash("Profile details updated.");return redirect(url_for("dashboard"))
@app.post("/admin/upload")
@admin_required
def upload():
 f=request.files.get("file");kind=request.form.get("kind")
 if not f or not f.filename or not allowed(f.filename):flash("Choose a JPG, PNG, WEBP or PDF file.");return redirect(url_for("dashboard"))
 ext=f.filename.rsplit(".",1)[1].lower()
 if kind=="resume" and ext!="pdf":flash("Resume must be a PDF.");return redirect(url_for("dashboard"))
 if kind=="photo" and ext not in {"jpg","jpeg","png","webp"}:flash("Profile photo must be an image.");return redirect(url_for("dashboard"))
 name=("resume.pdf" if kind=="resume" else "profile-"+secrets.token_hex(4)+"."+ext);f.save(UPLOADS/name);key="resume_url" if kind=="resume" else "photo_url"
 with db() as c:c.execute("INSERT INTO profile(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",(key,"/uploads/"+name))
 flash("Upload saved.");return redirect(url_for("dashboard"))
@app.post("/admin/projects")
@admin_required
def add_project():
 d=[request.form.get(k,"").strip() for k in ("title","description","technologies","project_url")]
 if not d[0] or not d[1]:flash("Project title and description are required.")
 else:
  with db() as c:c.execute("INSERT INTO projects(title,description,technologies,project_url) VALUES(?,?,?,?)",d)
  flash("Project added.")
 return redirect(url_for("dashboard"))
@app.post("/admin/projects/<int:pid>/delete")
@admin_required
def delete_project(pid):
 with db() as c:c.execute("DELETE FROM projects WHERE id=?",(pid,))
 flash("Project deleted.");return redirect(url_for("dashboard"))
@app.post("/admin/messages/<int:mid>/delete")
@admin_required
def delete_message(mid):
 with db() as c:c.execute("DELETE FROM messages WHERE id=?",(mid,))
 flash("Message deleted.");return redirect(url_for("dashboard"))
init_db()
