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
DB=DATA/"portfolio.sqlite3"; IMAGE_EXT={"png","jpg","jpeg","webp"}; ALLOWED=IMAGE_EXT|{"pdf"}
app=Flask(__name__,template_folder="templates")
app.config.update(SECRET_KEY=os.getenv("SECRET_KEY",""),MAX_CONTENT_LENGTH=8*1024*1024,SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE="Lax",SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE","false").lower()=="true",MAIL_SERVER=os.getenv("MAIL_SERVER","smtp.gmail.com"),MAIL_PORT=int(os.getenv("MAIL_PORT","587")),MAIL_USE_TLS=True,MAIL_USERNAME=os.getenv("MAIL_USERNAME",""),MAIL_PASSWORD=os.getenv("MAIL_PASSWORD",""),MAIL_DEFAULT_SENDER=os.getenv("MAIL_USERNAME",""))
app.config["SESSION_COOKIE_NAME"] = "portfolio_recovery_session"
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
  c.execute("CREATE TABLE IF NOT EXISTS interests(id INTEGER PRIMARY KEY,title TEXT,description TEXT,image_url TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
  c.execute("CREATE TABLE IF NOT EXISTS skills(id INTEGER PRIMARY KEY,category TEXT,name TEXT,icon TEXT,sort_order INTEGER DEFAULT 0)")
  # Add image_url to older project databases without disturbing existing records.
  cols={r["name"] for r in c.execute("PRAGMA table_info(projects)")}
  if "image_url" not in cols: c.execute("ALTER TABLE projects ADD COLUMN image_url TEXT DEFAULT ''")
  for k,v in {"name":"Harjot Kaur","headline":"Computer Science & Engineering Student","about":"Exploring AI, cybersecurity, DevOps and cloud computing through practical projects.","photo_url":"","resume_url":"/files/RESUME%20NEWWW.pdf"}.items():
   c.execute("INSERT OR IGNORE INTO profile(key,value) VALUES(?,?)",(k,v))
  if c.execute("SELECT COUNT(*) FROM skills").fetchone()[0]==0:
   defaults=[("Programming","C","c"),("Programming","C++","cplusplus"),("Programming","Python","python"),("Programming","JavaScript","javascript"),("Web Development","HTML5","html5"),("Web Development","CSS3","css3"),("AI & Computer Vision","PyTorch","pytorch"),("AI & Computer Vision","TorchVision","pytorch"),("AI & Computer Vision","ResNet-18","pytorch"),("AI & Computer Vision","OpenCV","opencv"),("AI & Computer Vision","Grad-CAM","python"),("DevOps & Cloud","Linux","linux"),("DevOps & Cloud","Git","git"),("DevOps & Cloud","GitHub","github"),("DevOps & Cloud","Docker","docker"),("DevOps & Cloud","AWS","amazonwebservices"),("DevOps & Cloud","CI/CD","githubactions"),("DevOps & Cloud","Kubernetes","kubernetes"),("Data & Hardware","SQLite","sqlite"),("Data & Hardware","MySQL","mysql"),("Data & Hardware","Arduino","arduino"),("Data & Hardware","ESP32","arduino")]
   c.executemany("INSERT INTO skills(category,name,icon) VALUES(?,?,?)",defaults)
def profile_data():
 with db() as c: return {r["key"]:r["value"] for r in c.execute("SELECT key,value FROM profile")}
def admin_required(fn):
 @wraps(fn)
 def wrapped(*a,**kw):
  if not session.get("admin"): return redirect(url_for("login"))
  return fn(*a,**kw)
 return wrapped
def save_image(file_obj):
 if not file_obj or not file_obj.filename:return ""
 safe=secure_filename(file_obj.filename); ext=safe.rsplit(".",1)[-1].lower() if "." in safe else ""
 if ext not in IMAGE_EXT: raise ValueError("Use a JPG, PNG or WEBP image.")
 name=secrets.token_hex(12)+"."+ext; file_obj.save(UPLOADS/name)
 return "/uploads/"+name
def update_profile(key,value):
 with db() as c:c.execute("INSERT INTO profile(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",(key,value))
@app.get("/health")
def health(): return jsonify(status="ok")
@app.get("/api/profile")
def public_profile(): return jsonify(profile_data())
@app.get("/api/projects")
def public_projects():
 with db() as c: rows=c.execute("SELECT id,title,description,technologies,project_url,image_url FROM projects ORDER BY id DESC").fetchall()
 return jsonify([dict(r) for r in rows])
@app.get("/api/interests")
def public_interests():
 with db() as c: rows=c.execute("SELECT id,title,description,image_url FROM interests ORDER BY id DESC").fetchall()
 return jsonify([dict(r) for r in rows])
@app.get("/api/skills")
def public_skills():
 with db() as c: rows=c.execute("SELECT id,category,name,icon FROM skills ORDER BY sort_order,id").fetchall()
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
 return jsonify(message="Message saved and email notification sent." if sent else "Message saved to the portfolio inbox. Email notifications are not configured.")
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
  messages=c.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
  projects=c.execute("SELECT * FROM projects ORDER BY id DESC").fetchall()
  interests=c.execute("SELECT * FROM interests ORDER BY id DESC").fetchall()
  skills=c.execute("SELECT * FROM skills ORDER BY sort_order,id").fetchall()
 return render_template("dashboard.html",messages=messages,projects=projects,interests=interests,skills=skills,profile=profile_data())
@app.post("/admin/profile")
@admin_required
def save_profile():
 for key in ("name","headline","about"):
  update_profile(key,request.form.get(key,"").strip()[:3000])
 flash("Profile details updated.");return redirect(url_for("dashboard"))
@app.post("/admin/upload")
@admin_required
def upload():
 f=request.files.get("file");kind=request.form.get("kind")
 if not f or not f.filename:flash("Choose a file first.");return redirect(url_for("dashboard"))
 ext=f.filename.rsplit(".",1)[-1].lower() if "." in f.filename else ""
 if kind=="resume":
  if ext!="pdf":flash("Resume must be a PDF.");return redirect(url_for("dashboard"))
  name="resume-"+secrets.token_hex(5)+".pdf";f.save(UPLOADS/name);update_profile("resume_url","/uploads/"+name)
 elif kind=="photo":
  try:update_profile("photo_url",save_image(f))
  except ValueError as e:flash(str(e));return redirect(url_for("dashboard"))
 else:flash("Unknown upload type.");return redirect(url_for("dashboard"))
 flash("Upload saved.");return redirect(url_for("dashboard"))
@app.post("/admin/projects")
@admin_required
def add_project():
 title=request.form.get("title","").strip(); desc=request.form.get("description","").strip()
 if not title or not desc:flash("Project title and description are required.");return redirect(url_for("dashboard"))
 try:image_url=save_image(request.files.get("image"))
 except ValueError as e:flash(str(e));return redirect(url_for("dashboard"))
 with db() as c:c.execute("INSERT INTO projects(title,description,technologies,project_url,image_url) VALUES(?,?,?,?,?)",(title,desc,request.form.get("technologies","").strip(),request.form.get("project_url","").strip(),image_url))
 flash("Project added.");return redirect(url_for("dashboard"))
@app.post("/admin/projects/<int:pid>/edit")
@admin_required
def edit_project(pid):
 title=request.form.get("title","").strip();desc=request.form.get("description","").strip()
 if not title or not desc:flash("Project title and description are required.");return redirect(url_for("dashboard"))
 with db() as c:
  row=c.execute("SELECT image_url FROM projects WHERE id=?",(pid,)).fetchone()
  if not row:flash("Project not found.");return redirect(url_for("dashboard"))
  image_url=row["image_url"] or ""
  try:
   uploaded=save_image(request.files.get("image"))
   if uploaded:image_url=uploaded
  except ValueError as e:flash(str(e));return redirect(url_for("dashboard"))
  c.execute("UPDATE projects SET title=?,description=?,technologies=?,project_url=?,image_url=? WHERE id=?",(title,desc,request.form.get("technologies","").strip(),request.form.get("project_url","").strip(),image_url,pid))
 flash("Project updated.");return redirect(url_for("dashboard"))
@app.post("/admin/projects/<int:pid>/delete")
@admin_required
def delete_project(pid):
 with db() as c:c.execute("DELETE FROM projects WHERE id=?",(pid,))
 flash("Project deleted.");return redirect(url_for("dashboard"))
@app.post("/admin/interests")
@admin_required
def add_interest():
 title=request.form.get("title","").strip();desc=request.form.get("description","").strip()
 if not title or not desc:flash("Interest title and description are required.");return redirect(url_for("dashboard"))
 try:image_url=save_image(request.files.get("image"))
 except ValueError as e:flash(str(e));return redirect(url_for("dashboard"))
 with db() as c:c.execute("INSERT INTO interests(title,description,image_url) VALUES(?,?,?)",(title,desc,image_url))
 flash("Interest added.");return redirect(url_for("dashboard"))
@app.post("/admin/interests/<int:iid>/edit")
@admin_required
def edit_interest(iid):
 title=request.form.get("title","").strip();desc=request.form.get("description","").strip()
 if not title or not desc:flash("Interest title and description are required.");return redirect(url_for("dashboard"))
 with db() as c:
  row=c.execute("SELECT image_url FROM interests WHERE id=?",(iid,)).fetchone()
  if not row:flash("Interest not found.");return redirect(url_for("dashboard"))
  image_url=row["image_url"] or ""
  try:
   uploaded=save_image(request.files.get("image"))
   if uploaded:image_url=uploaded
  except ValueError as e:flash(str(e));return redirect(url_for("dashboard"))
  c.execute("UPDATE interests SET title=?,description=?,image_url=? WHERE id=?",(title,desc,image_url,iid))
 flash("Interest updated.");return redirect(url_for("dashboard"))
@app.post("/admin/interests/<int:iid>/delete")
@admin_required
def delete_interest(iid):
 with db() as c:c.execute("DELETE FROM interests WHERE id=?",(iid,))
 flash("Interest deleted.");return redirect(url_for("dashboard"))
@app.post("/admin/skills")
@admin_required
def save_skills():
 # One technology per line: category | name | Devicon slug
 with db() as c:
  c.execute("DELETE FROM skills")
  for order,line in enumerate(request.form.get("skills","").splitlines()):
   parts=[x.strip() for x in line.split("|")]
   if len(parts)>=2 and parts[0] and parts[1]:
    c.execute("INSERT INTO skills(category,name,icon,sort_order) VALUES(?,?,?,?)",(parts[0][:80],parts[1][:80],(parts[2] if len(parts)>2 else "code")[:80],order))
 flash("Skills updated.");return redirect(url_for("dashboard"))
@app.post("/admin/messages/<int:mid>/delete")
@admin_required
def delete_message(mid):
 with db() as c:c.execute("DELETE FROM messages WHERE id=?",(mid,))
 flash("Message deleted.");return redirect(url_for("dashboard"))
init_db()
