import sqlite3
import os
from datetime import datetime, date
from functools import wraps
from flask import (Flask, render_template, request,
                   session, redirect, url_for, g)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'change-this-secret-key')

ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')
DB_PATH = os.path.join(os.path.dirname(__file__), 'analytics.db')

# ── Portfolio Data ────────────────────────────────────────────────────────────
PORTFOLIO = {
    "name": "Gian Licardo",
    "title": "Software Developer",
    "tagline": "Building scalable systems and clean code.",
    "email": "gianlicardo@gmail.com",
    "github": "https://github.com/GianninoJaredLicardo",
    "linkedin": "https://www.linkedin.com/in/gian-licardo-0bb5273a0/",
    "about": (
        "I'm a software developer with 5+ years of experience designing and "
        "building backend systems, APIs, and full-stack web applications. "
        "I thrive in collaborative environments and love solving complex "
        "engineering challenges with elegant, maintainable solutions."
    ),
    "skills": [
        {"category": "Languages",    "techs": ["Python", "JavaScript", "TypeScript", "Go", "SQL"]},
        {"category": "Frameworks",   "techs": ["Flask", "FastAPI", "React", "Node.js", "Django"]},
        {"category": "Cloud & DevOps","techs": ["AWS", "Docker", "Kubernetes", "GitHub Actions", "Terraform"]},
        {"category": "Databases",    "techs": ["PostgreSQL", "Redis", "MongoDB", "Elasticsearch"]},
    ],
    "projects": [
        {
            "title": "DataPipe",
            "description": "High-throughput ETL pipeline processing 10M+ records/day using Python, Kafka, and PostgreSQL.",
            "tech": ["Python", "Kafka", "PostgreSQL", "Docker"],
            "link": "#",
        },
        {
            "title": "SwiftAPI",
            "description": "RESTful microservices framework with automatic OpenAPI docs, JWT auth, and rate limiting.",
            "tech": ["FastAPI", "Redis", "AWS Lambda"],
            "link": "#",
        },
        {
            "title": "DevBoard",
            "description": "Internal developer dashboard aggregating CI/CD metrics, alerts, and deployment history.",
            "tech": ["React", "TypeScript", "Node.js", "PostgreSQL"],
            "link": "#",
        },
        {
            "title": "SecureVault",
            "description": "Secrets management CLI tool with AES-256 encryption and team-sharing capabilities.",
            "tech": ["Go", "SQLite", "Docker"],
            "link": "#",
        },
    ],
}

# ── Database ──────────────────────────────────────────────────────────────────
def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with get_db() as db:
        db.execute('''
            CREATE TABLE IF NOT EXISTS visits (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT    NOT NULL,
                ip        TEXT,
                path      TEXT,
                referrer  TEXT,
                user_agent TEXT
            )
        ''')

# ── Track every public page request ──────────────────────────────────────────
@app.before_request
def log_visit():
    if request.path.startswith('/static') or request.path.startswith('/admin'):
        return
    try:
        ip = request.headers.get('X-Forwarded-For', request.remote_addr or '')
        ip = ip.split(',')[0].strip()
        db = get_db()
        db.execute(
            'INSERT INTO visits (timestamp, ip, path, referrer, user_agent) VALUES (?,?,?,?,?)',
            (datetime.utcnow().isoformat(), ip, request.path,
             request.referrer or '', request.user_agent.string)
        )
        db.commit()
        db.close()
    except Exception:
        pass

# ── Admin auth ────────────────────────────────────────────────────────────────
def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    error = None
    if request.method == 'POST':
        if request.form.get('password') == ADMIN_PASSWORD:
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        error = 'Wrong password.'
    return render_template('admin_login.html', error=error)

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect(url_for('admin_login'))

# ── Admin dashboard ───────────────────────────────────────────────────────────
@app.route('/admin')
@admin_required
def admin_dashboard():
    db = get_db()
    today = date.today().isoformat()

    total   = db.execute('SELECT COUNT(*) FROM visits').fetchone()[0]
    unique  = db.execute('SELECT COUNT(DISTINCT ip) FROM visits').fetchone()[0]
    today_c = db.execute(
        "SELECT COUNT(*) FROM visits WHERE timestamp LIKE ?", (today + '%',)
    ).fetchone()[0]

    recent = db.execute(
        'SELECT * FROM visits ORDER BY id DESC LIMIT 100'
    ).fetchall()

    daily = db.execute('''
        SELECT substr(timestamp,1,10) AS day, COUNT(*) AS cnt
        FROM visits GROUP BY day ORDER BY day DESC LIMIT 14
    ''').fetchall()

    top_refs = db.execute('''
        SELECT referrer, COUNT(*) AS cnt
        FROM visits WHERE referrer != ''
        GROUP BY referrer ORDER BY cnt DESC LIMIT 10
    ''').fetchall()

    db.close()
    return render_template('admin.html',
                           total=total, unique=unique, today=today_c,
                           recent=recent, daily=daily, top_refs=top_refs)

# ── Public routes ─────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html', p=PORTFOLIO)


try:
    init_db()
except Exception:
    pass

if __name__ == '__main__':
    app.run(debug=True, port=5000)
