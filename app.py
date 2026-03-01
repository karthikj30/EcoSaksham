"""
EcoSaksham - Waste Management Community Platform
Flask Backend
"""

import os
import io
import json
import uuid
import sqlite3
from datetime import datetime, date, timedelta
from functools import wraps

from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, jsonify, send_from_directory, g, make_response
)
from werkzeug.utils import secure_filename
from flask_socketio import SocketIO, emit, join_room, leave_room

# ReportLab PDF imports
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# ─────────────────────────── App Config ───────────────────────────

app = Flask(__name__)
app.secret_key = "ecosaksham_secret_2025"
socketio = SocketIO(app, async_mode="eventlet", cors_allowed_origins="*")

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
DB_PATH    = os.path.join(BASE_DIR, "database.db")

ALLOWED_IMAGE = {"png", "jpg", "jpeg", "gif", "webp"}
ALLOWED_AUDIO = {"mp3", "wav", "ogg", "m4a", "webm"}
ALLOWED_VIDEO = {"mp4", "mov", "avi", "webm"}
ALLOWED_ALL   = ALLOWED_IMAGE | ALLOWED_AUDIO | ALLOWED_VIDEO

app.config["UPLOAD_FOLDER"]    = UPLOAD_DIR
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024   # 50 MB

os.makedirs(UPLOAD_DIR, exist_ok=True)

# ─────────────────────────── Database ───────────────────────────

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA journal_mode=WAL")
    return g.db

@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    c = db.cursor()

    c.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        name      TEXT NOT NULL,
        email     TEXT UNIQUE NOT NULL,
        password  TEXT NOT NULL,
        role      TEXT NOT NULL DEFAULT 'resident',  -- resident | bmc | ngo
        points    INTEGER DEFAULT 0,
        ward      TEXT DEFAULT '',
        phone     TEXT DEFAULT '',
        created   TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS complaints (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id     INTEGER NOT NULL,
        title       TEXT NOT NULL,
        description TEXT NOT NULL,
        category    TEXT DEFAULT 'general',
        ward        TEXT DEFAULT '',
        status      TEXT DEFAULT 'pending',   -- pending | in_progress | resolved
        image_path  TEXT DEFAULT '',
        voice_path  TEXT DEFAULT '',
        latitude    REAL DEFAULT 0,
        longitude   REAL DEFAULT 0,
        created     TEXT DEFAULT CURRENT_TIMESTAMP,
        updated     TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS responses (
        id             INTEGER PRIMARY KEY AUTOINCREMENT,
        complaint_id   INTEGER NOT NULL,
        responder_id   INTEGER NOT NULL,
        message        TEXT DEFAULT '',
        media_path     TEXT DEFAULT '',
        media_type     TEXT DEFAULT '',   -- image | video | audio
        created        TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(complaint_id) REFERENCES complaints(id),
        FOREIGN KEY(responder_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS forum_posts (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id  INTEGER NOT NULL,
        title    TEXT NOT NULL,
        body     TEXT NOT NULL,
        tag      TEXT DEFAULT 'suggestion',
        votes    INTEGER DEFAULT 0,
        created  TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS forum_comments (
        id      INTEGER PRIMARY KEY AUTOINCREMENT,
        post_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        body    TEXT NOT NULL,
        created TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(post_id) REFERENCES forum_posts(id),
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS meetings (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        organizer_id INTEGER NOT NULL,
        title        TEXT NOT NULL,
        description  TEXT DEFAULT '',
        meeting_date TEXT NOT NULL,
        meeting_time TEXT NOT NULL,
        location     TEXT DEFAULT '',
        mode         TEXT DEFAULT 'offline',  -- online | offline
        link         TEXT DEFAULT '',
        attendees    TEXT DEFAULT '[]',        -- JSON array of user IDs
        created      TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(organizer_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS learning_modules (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        title     TEXT NOT NULL,
        content   TEXT NOT NULL,
        category  TEXT DEFAULT 'segregation',
        lang      TEXT DEFAULT 'en',
        created   TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS notifications (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id   INTEGER NOT NULL,
        message   TEXT NOT NULL,
        type      TEXT DEFAULT 'info',
        is_read   INTEGER DEFAULT 0,
        created   TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS impact_reports (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        month           TEXT NOT NULL,
        year            INTEGER NOT NULL,
        total_complaints INTEGER DEFAULT 0,
        resolved        INTEGER DEFAULT 0,
        pending         INTEGER DEFAULT 0,
        top_ward        TEXT DEFAULT '',
        top_resident    TEXT DEFAULT '',
        generated       TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS chat_messages (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id   INTEGER NOT NULL,
        room      TEXT NOT NULL DEFAULT 'general',
        message   TEXT NOT NULL,
        created   TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS direct_messages (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        sender_id   INTEGER NOT NULL,
        receiver_id INTEGER NOT NULL,
        message     TEXT NOT NULL,
        is_read     INTEGER DEFAULT 0,
        created     TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(sender_id)   REFERENCES users(id),
        FOREIGN KEY(receiver_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS worker_daily_scores (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        worker_id       INTEGER NOT NULL,
        score_date      TEXT NOT NULL,
        quick_resolution_points  INTEGER DEFAULT 0,
        attendance_points         INTEGER DEFAULT 0,
        feedback_points           INTEGER DEFAULT 0,
        total_score               INTEGER DEFAULT 0,
        created        TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(worker_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS badges (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        name        TEXT UNIQUE NOT NULL,
        emoji       TEXT NOT NULL,
        description TEXT NOT NULL,
        icon_color  TEXT DEFAULT '#198754',
        created     TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS worker_badges (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        worker_id   INTEGER NOT NULL,
        badge_id    INTEGER NOT NULL,
        earned_date TEXT DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(worker_id, badge_id),
        FOREIGN KEY(worker_id) REFERENCES users(id),
        FOREIGN KEY(badge_id) REFERENCES badges(id)
    );

    CREATE TABLE IF NOT EXISTS feedback_ratings (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        complaint_id    INTEGER NOT NULL,
        worker_id       INTEGER NOT NULL,
        citizen_id      INTEGER NOT NULL,
        rating          INTEGER NOT NULL,
        comment         TEXT DEFAULT '',
        created         TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(complaint_id) REFERENCES complaints(id),
        FOREIGN KEY(worker_id) REFERENCES users(id),
        FOREIGN KEY(citizen_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS worker_attendance (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        worker_id       INTEGER NOT NULL,
        attendance_date TEXT NOT NULL,
        is_present      INTEGER DEFAULT 1,
        created         TEXT DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(worker_id, attendance_date),
        FOREIGN KEY(worker_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS daily_badges (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        name            TEXT NOT NULL UNIQUE,
        emoji           TEXT NOT NULL,
        description     TEXT NOT NULL,
        award_condition TEXT NOT NULL,
        created         TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS worker_daily_badges (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        worker_id       INTEGER NOT NULL,
        badge_id        INTEGER NOT NULL,
        badge_date      TEXT NOT NULL,
        earned_at       TEXT DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(worker_id, badge_id, badge_date),
        FOREIGN KEY(worker_id) REFERENCES users(id),
        FOREIGN KEY(badge_id) REFERENCES daily_badges(id)
    );
    """)

    # Seed users using INSERT OR IGNORE so real accounts survive Render restarts
    seed_users = [
        ("Priya Sharma",       "resident@demo.com",          "demo123",    "resident", 120, "Ward 5",      "9876543210"),
        ("Raj Kumar",          "bmc@demo.com",               "demo123",    "bmc",      0,   "Ward 5",      "9876543211"),
        ("Anjali Mehta",       "ngo@demo.com",               "demo123",    "ngo",      0,   "All",         "9876543212"),
        ("Karthik Janardhan",  "karthikjanardhan5@gmail.com","karthik2005","resident", 0,   "Borivali East","8850945234"),
        ("BMC",                "bmc@borivali.com",           "123456",     "bmc",      0,   "Borivali East","1234567890"),
        ("Anushka",            "akotal07@gmail.com",         "anushka2005","resident", 0,   "Borivali East","9930021383"),
        ("Stash Lopes",        "stashlopes27@gmail.com",     "stash2005",  "bmc",      0,   "Borivali East","8356081742"),
        ("Riya Vishwakarma",   "riyav1108@gmail.com",        "riya2005",   "ngo",      0,   "Borivali East","8169510021"),
    ]
    for u in seed_users:
        db.execute(
            "INSERT OR IGNORE INTO users (name,email,password,role,points,ward,phone) VALUES (?,?,?,?,?,?,?)", u
        )

    # Seed learning modules
    modules_count = db.execute("SELECT COUNT(*) as cnt FROM learning_modules").fetchone()["cnt"]
    if modules_count == 0:
        modules = [
            ("What is Waste Segregation?",
             "Waste segregation means separating dry, wet, and hazardous waste at the source. Use GREEN bins for wet/organic waste, BLUE bins for dry/recyclable waste, and RED bins for hazardous/e-waste.",
             "segregation", "en"),
            ("Composting at Home",
             "You can compost kitchen waste like vegetable peels, fruit scraps, and leftover food. Use a compost bin or pit. In 4-6 weeks you get nutrient-rich manure for plants.",
             "composting", "en"),
            ("Plastic-Free Living",
             "Replace single-use plastics with cloth bags, steel bottles, and bamboo products. Say NO to plastic straws. Plastic takes 400+ years to decompose.",
             "awareness", "en"),
            ("E-Waste Disposal",
             "Old phones, batteries, bulbs, and electronics are hazardous. Never throw them in regular bins. Drop them at authorised e-waste collection centers.",
             "ewaste", "en"),
            ("Dry vs Wet Waste",
             "Wet waste: food scraps, garden waste (biodegradable). Dry waste: paper, plastic, metal, glass (recyclable). Separating them increases recycling by 60%.",
             "segregation", "en"),
        ]
        for m in modules:
            db.execute(
                "INSERT INTO learning_modules (title,content,category,lang) VALUES (?,?,?,?)", m
            )

    # Seed badges
    badges_count = db.execute("SELECT COUNT(*) as cnt FROM badges").fetchone()["cnt"]
    if badges_count == 0:
        badges = [
            ("Fast Responder", "🔥", "Responded to 10+ complaints within 24 hours", "#ff6b6b"),
            ("Cleanliness Champion", "🧹", "Resolved 25+ waste management complaints", "#4ecdc4"),
            ("Problem Solver Pro", "🛠️", "Achieved 90%+ complaint resolution rate", "#45b7d1"),
            ("Green Guardian", "🌱", "4+ weeks of perfect attendance record", "#51cf66"),
            ("Top Worker of the Week", "🎖️", "Highest performance score in the week", "#ffd700"),
            ("Community Officer", "👨‍💼", "Participated in 5+ community meetings", "#a78bfa"),
            ("Photo Master", "📸", "Submitted evidence photos for 20+ complaints", "#60a5fa"),
        ]
        for badge in badges:
            db.execute(
                "INSERT INTO badges (name, emoji, description, icon_color) VALUES (?,?,?,?)", badge
            )

    # Seed daily badges
    daily_badges_count = db.execute("SELECT COUNT(*) as cnt FROM daily_badges").fetchone()["cnt"]
    if daily_badges_count == 0:
        daily_badges = [
            ("Daily Fast Responder", "⚡", "Resolved at least 1 complaint within the same day", "same_day_resolution"),
            ("Task Completion Star", "⭐", "Completed all assigned tasks for the day", "all_tasks_done"),
            ("Clean Day Champion", "🧹", "Handled 3+ waste-related complaints in one day", "three_complaints"),
            ("Citizen Smile Badge", "😊", "Received a 5-star rating from a citizen today", "five_star_rating"),
            ("Zero Pending Day", "✅", "Cleared all pending complaints by end of day", "zero_pending"),
        ]
        for db_badge in daily_badges:
            db.execute(
                "INSERT INTO daily_badges (name, emoji, description, award_condition) VALUES (?,?,?,?)", 
                db_badge
            )

    db.commit()
    db.close()

# ─────────────────────────── Helpers ───────────────────────────

def allowed_file(filename, allowed_set):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_set

def save_upload(file, allowed_set):
    if file and file.filename and allowed_file(file.filename, allowed_set):
        ext = file.filename.rsplit(".", 1)[1].lower()
        unique_name = f"{uuid.uuid4().hex}.{ext}"
        path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
        file.save(path)
        return unique_name
    return ""

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if session.get("role") not in roles:
                flash("Access denied.", "danger")
                return redirect(url_for("index"))
            return f(*args, **kwargs)
        return decorated
    return decorator

def add_notification(db, user_id, message, ntype="info"):
    db.execute(
        "INSERT INTO notifications (user_id,message,type) VALUES (?,?,?)",
        (user_id, message, ntype)
    )

def get_unread_count(db, user_id):
    row = db.execute(
        "SELECT COUNT(*) as cnt FROM notifications WHERE user_id=? AND is_read=0", (user_id,)
    ).fetchone()
    return row["cnt"] if row else 0

# ─────────────────────────── Gamification Helpers ───────────────────────────

def calculate_worker_score(db, worker_id, score_date=None):
    """Calculate daily performance score for a BMC worker."""
    if score_date is None:
        score_date = date.today().isoformat()
    
    score = 0
    
    # 1. Quick Resolution Points: +5 for each complaint resolved same day
    quick_res = db.execute(
        """SELECT COUNT(*) as cnt FROM responses r
           JOIN complaints c ON r.complaint_id=c.id
           WHERE r.responder_id=?
           AND DATE(r.created)=?
           AND c.status='resolved'
           AND DATE(c.updated)=DATE(r.created)""",
        (worker_id, score_date)
    ).fetchone()["cnt"]
    quick_resolution_points = quick_res * 5
    score += quick_resolution_points
    
    # 2. Attendance Points: +10 for perfect attendance
    attendance = db.execute(
        "SELECT is_present FROM worker_attendance WHERE worker_id=? AND attendance_date=?",
        (worker_id, score_date)
    ).fetchone()
    attendance_points = 10 if (attendance and attendance["is_present"]) else 0
    score += attendance_points
    
    # 3. Feedback Points: +2 for each 5-star feedback, +1 per 4-star
    feedback = db.execute(
        """SELECT AVG(rating) as avg_rating, COUNT(*) as cnt FROM feedback_ratings
           WHERE worker_id=? AND DATE(created)=?""",
        (worker_id, score_date)
    ).fetchone()
    feedback_points = 0
    if feedback and feedback["cnt"] > 0:
        avg_rating = feedback["avg_rating"]
        feedback_points = int(feedback["cnt"] * (avg_rating / 5.0) * 5)
    score += feedback_points
    
    # Save to database
    db.execute(
        """INSERT OR REPLACE INTO worker_daily_scores 
           (worker_id, score_date, quick_resolution_points, attendance_points, feedback_points, total_score)
           VALUES (?,?,?,?,?,?)""",
        (worker_id, score_date, quick_resolution_points, attendance_points, feedback_points, score)
    )
    db.commit()
    return score

def get_weekly_performance_score(db, worker_id):
    """Get aggregated weekly performance score."""
    week_start = (date.today() - timedelta(days=7)).isoformat()
    row = db.execute(
        """SELECT SUM(total_score) as total FROM worker_daily_scores
           WHERE worker_id=? AND score_date >= ?""",
        (worker_id, week_start)
    ).fetchone()
    return row["total"] or 0

def award_badge(db, worker_id, badge_name):
    """Award a badge to a worker if not already earned."""
    badge = db.execute("SELECT id FROM badges WHERE name=?", (badge_name,)).fetchone()
    if not badge:
        return False
    
    existing = db.execute(
        "SELECT id FROM worker_badges WHERE worker_id=? AND badge_id=?",
        (worker_id, badge["id"])
    ).fetchone()
    
    if not existing:
        db.execute(
            "INSERT INTO worker_badges (worker_id, badge_id) VALUES (?,?)",
            (worker_id, badge["id"])
        )
        db.commit()
        add_notification(db, worker_id, f"🎉 You earned the '{badge_name}' badge!", "achievement")
        return True
    return False

def check_and_award_badges(db, worker_id):
    """Check all badge conditions and award if earned."""
    # Fast Responder: 10+ complaints resolved in 24 hours
    fast_count = db.execute(
        """SELECT COUNT(*) as cnt FROM responses r
           JOIN complaints c ON r.complaint_id=c.id
           WHERE r.responder_id=? AND c.status='resolved'
           AND JULIANDAY(c.updated) - JULIANDAY(c.created) < 1""",
        (worker_id,)
    ).fetchone()["cnt"]
    if fast_count >= 10:
        award_badge(db, worker_id, "Fast Responder")
    
    # Cleanliness Champion: 25+ complaints resolved
    resolved_count = db.execute(
        """SELECT COUNT(*) as cnt FROM responses r
           JOIN complaints c ON r.complaint_id=c.id
           WHERE r.responder_id=? AND c.status='resolved'""",
        (worker_id,)
    ).fetchone()["cnt"]
    if resolved_count >= 25:
        award_badge(db, worker_id, "Cleanliness Champion")
    
    # Problem Solver Pro: 90%+ resolution rate
    total_responses = db.execute(
        "SELECT COUNT(*) as cnt FROM responses WHERE responder_id=?",
        (worker_id,)
    ).fetchone()["cnt"]
    if total_responses >= 5:
        resolution_rate = (resolved_count / total_responses) * 100
        if resolution_rate >= 90:
            award_badge(db, worker_id, "Problem Solver Pro")
    
    # Green Guardian: 28 days of perfect attendance
    attendance_count = db.execute(
        """SELECT COUNT(*) as cnt FROM worker_attendance
           WHERE worker_id=? AND is_present=1
           AND attendance_date >= datetime('now', '-28 days')""",
        (worker_id,)
    ).fetchone()["cnt"]
    if attendance_count >= 28:
        award_badge(db, worker_id, "Green Guardian")
    
    # Community Officer: 5+ meeting participations
    meetings_count = db.execute(
        """SELECT COUNT(*) as cnt FROM meetings
           WHERE organizer_id=?""",
        (worker_id,)
    ).fetchone()["cnt"]
    if meetings_count >= 5:
        award_badge(db, worker_id, "Community Officer")
    
    # Photo Master: 20+ complaints with evidence photos
    photo_count = db.execute(
        """SELECT COUNT(DISTINCT c.id) as cnt FROM responses r
           JOIN complaints c ON r.complaint_id=c.id
           WHERE r.responder_id=? AND (r.media_type='image' OR c.image_path!='')""",
        (worker_id,)
    ).fetchone()["cnt"]
    if photo_count >= 20:
        award_badge(db, worker_id, "Photo Master")

def get_top_worker_of_week(db, ward=None):
    """Get the top performing worker for the week."""
    week_start = (date.today() - timedelta(days=7)).isoformat()
    query = """SELECT u.id, u.name, u.ward, SUM(ws.total_score) as weekly_score
               FROM worker_daily_scores ws
               JOIN users u ON ws.worker_id=u.id
               WHERE ws.score_date >= ? AND u.role='bmc'"""
    params = [week_start]
    
    if ward:
        query += " AND u.ward=?"
        params.append(ward)
    
    query += " GROUP BY u.id ORDER BY weekly_score DESC LIMIT 1"
    return db.execute(query, params).fetchone()

def get_worker_badges(db, worker_id):
    """Get all badges earned by a worker."""
    return db.execute(
        """SELECT b.* FROM badges b
           JOIN worker_badges wb ON b.id=wb.badge_id
           WHERE wb.worker_id=?
           ORDER BY wb.earned_date DESC""",
        (worker_id,)
    ).fetchall()

# ─────────────────────────── Daily Badges Functions ───────────────────────────

def award_daily_badge(db, worker_id, badge_name, badge_date=None):
    """Award a daily badge to a worker for a specific date."""
    if badge_date is None:
        badge_date = date.today().isoformat()
    
    badge = db.execute("SELECT id FROM daily_badges WHERE name=?", (badge_name,)).fetchone()
    if not badge:
        return False
    
    existing = db.execute(
        "SELECT id FROM worker_daily_badges WHERE worker_id=? AND badge_id=? AND badge_date=?",
        (worker_id, badge["id"], badge_date)
    ).fetchone()
    
    if not existing:
        db.execute(
            "INSERT INTO worker_daily_badges (worker_id, badge_id, badge_date) VALUES (?,?,?)",
            (worker_id, badge["id"], badge_date)
        )
        db.commit()
        add_notification(db, worker_id, f"🎉 Daily Achievement: '{badge_name}' earned today!", "daily_badge")
        return True
    return False

def get_today_daily_badges(db, worker_id, check_date=None):
    """Get all daily badges earned by a worker for a specific date."""
    if check_date is None:
        check_date = date.today().isoformat()
    
    return db.execute(
        """SELECT db.* FROM daily_badges db
           JOIN worker_daily_badges wb ON db.id=wb.badge_id
           WHERE wb.worker_id=? AND wb.badge_date=?
           ORDER BY wb.earned_at DESC""",
        (worker_id, check_date)
    ).fetchall()

def check_and_award_daily_badges(db, worker_id, check_date=None):
    """Check all daily badge criteria and award applicable badges."""
    if check_date is None:
        check_date = date.today().isoformat()
    
    # 1. Daily Fast Responder: Resolved at least 1 complaint same day
    fast_count = db.execute(
        """SELECT COUNT(*) as cnt FROM responses r
           JOIN complaints c ON r.complaint_id=c.id
           WHERE r.responder_id=? AND c.status='resolved'
           AND DATE(c.updated)=? AND DATE(c.created)=?""",
        (worker_id, check_date, check_date)
    ).fetchone()["cnt"]
    if fast_count >= 1:
        award_daily_badge(db, worker_id, "Daily Fast Responder", check_date)
    
    # 2. Task Completion Star: All assigned tasks done (we'll check if they have 0 pending)
    # For now, we'll consider it done if they resolved at least 1 complaint today
    if fast_count >= 1:
        # Check if they have no pending assignments
        pending = db.execute(
            """SELECT COUNT(*) as cnt FROM responses r
               JOIN complaints c ON r.complaint_id=c.id
               WHERE r.responder_id=? AND c.status='pending'
               AND DATE(c.created)=?""",
            (worker_id, check_date)
        ).fetchone()["cnt"]
        if pending == 0 and fast_count > 0:
            award_daily_badge(db, worker_id, "Task Completion Star", check_date)
    
    # 3. Clean Day Champion: Handled 3+ waste-related complaints in one day
    waste_count = db.execute(
        """SELECT COUNT(*) as cnt FROM responses r
           JOIN complaints c ON r.complaint_id=c.id
           WHERE r.responder_id=? AND DATE(r.created)=?
           AND c.category IN ('garbage', 'littering', 'ewaste', 'drainage')""",
        (worker_id, check_date)
    ).fetchone()["cnt"]
    if waste_count >= 3:
        award_daily_badge(db, worker_id, "Clean Day Champion", check_date)
    
    # 4. Citizen Smile Badge: Received 5-star rating today
    five_star = db.execute(
        """SELECT COUNT(*) as cnt FROM feedback_ratings
           WHERE worker_id=? AND rating=5 AND DATE(created)=?""",
        (worker_id, check_date)
    ).fetchone()["cnt"]
    if five_star >= 1:
        award_daily_badge(db, worker_id, "Citizen Smile Badge", check_date)
    
    # 5. Zero Pending Day: No pending complaints at end of day
    pending_count = db.execute(
        """SELECT COUNT(*) as cnt FROM responses r
           JOIN complaints c ON r.complaint_id=c.id
           WHERE r.responder_id=? AND c.status='pending'""",
        (worker_id,)
    ).fetchone()["cnt"]
    if pending_count == 0:
        award_daily_badge(db, worker_id, "Zero Pending Day", check_date)

def get_daily_badges_summary(db, worker_id):
    """Get today's daily badges and stats for dashboard display."""
    today = date.today().isoformat()
    
    daily_badges = get_today_daily_badges(db, worker_id, today)
    
    # Get today's stats
    stats = db.execute(
        """SELECT 
           SUM(CASE WHEN c.status='resolved' THEN 1 ELSE 0 END) as resolved_today,
           SUM(CASE WHEN c.status='in_progress' THEN 1 ELSE 0 END) as in_progress_today,
           SUM(CASE WHEN c.status='pending' THEN 1 ELSE 0 END) as pending_today,
           COUNT(*) as total_responses_today
           FROM responses r
           JOIN complaints c ON r.complaint_id=c.id
           WHERE r.responder_id=? AND DATE(r.created)=?""",
        (worker_id, today)
    ).fetchone()
    
    return {
        "badges": [dict(b) for b in daily_badges],
        "stats": dict(stats) if stats else {"resolved_today": 0, "in_progress_today": 0, "pending_today": 0, "total_responses_today": 0}
    }

# ─────────────────────────── Auth Routes ───────────────────────────

@app.route("/")
def home():
    if "user_id" in session:
        role = session.get("role")
        if role == "bmc":
            return redirect(url_for("bmc_dashboard"))
        elif role == "ngo":
            return redirect(url_for("ngo_dashboard"))
        return redirect(url_for("index"))
    # Unauthenticated → show beautiful landing page with live stats
    db = get_db()
    stats = {
        "complaints": db.execute("SELECT COUNT(*) as n FROM complaints").fetchone()["n"],
        "resolved":   db.execute("SELECT COUNT(*) as n FROM complaints WHERE status='resolved'").fetchone()["n"],
        "residents":  db.execute("SELECT COUNT(*) as n FROM users WHERE role='resident'").fetchone()["n"],
        "wards":      db.execute("SELECT COUNT(DISTINCT ward) as n FROM complaints").fetchone()["n"],
    }
    return render_template("landing.html", stats=stats)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email    = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE email=? AND password=?", (email, password)
        ).fetchone()
        if user:
            session["user_id"]   = user["id"]
            session["user_name"] = user["name"]
            session["role"]      = user["role"]
            session["ward"]      = user["ward"]
            flash(f"Welcome back, {user['name']}!", "success")
            if user["role"] == "bmc":
                return redirect(url_for("bmc_dashboard"))
            elif user["role"] == "ngo":
                return redirect(url_for("ngo_dashboard"))
            return redirect(url_for("index"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name     = request.form.get("name", "").strip()
        email    = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        role     = request.form.get("role", "resident")
        ward     = request.form.get("ward", "").strip()
        phone    = request.form.get("phone", "").strip()
        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (name,email,password,role,ward,phone) VALUES (?,?,?,?,?,?)",
                (name, email, password, role, ward, phone)
            )
            db.commit()
            flash("Account created! Please log in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Email already registered.", "danger")
    resp = make_response(render_template("register.html"))
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    resp.headers["Pragma"] = "no-cache"
    return resp

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for("login"))

# ─────────────────────────── Resident Dashboard ───────────────────────────

@app.route("/dashboard")
@login_required
def index():
    db = get_db()
    uid = session["user_id"]

    complaints = db.execute(
        "SELECT c.*, u.name as user_name FROM complaints c JOIN users u ON c.user_id=u.id WHERE c.user_id=? ORDER BY c.created DESC",
        (uid,)
    ).fetchall()

    leaderboard = db.execute(
        "SELECT id, name, points, ward FROM users WHERE role='resident' ORDER BY points DESC LIMIT 10"
    ).fetchall()

    modules = db.execute("SELECT * FROM learning_modules ORDER BY id").fetchall()

    forum_posts = db.execute(
        "SELECT p.*, u.name as author FROM forum_posts p JOIN users u ON p.user_id=u.id ORDER BY p.created DESC LIMIT 10"
    ).fetchall()

    notifications = db.execute(
        "SELECT * FROM notifications WHERE user_id=? ORDER BY created DESC LIMIT 20", (uid,)
    ).fetchall()
    unread = get_unread_count(db, uid)

    user = db.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()

    meetings = db.execute(
        """SELECT m.*, u.name as organizer_name FROM meetings m
           JOIN users u ON m.organizer_id=u.id
           ORDER BY m.meeting_date DESC LIMIT 10"""
    ).fetchall()

    return render_template(
        "index.html",
        complaints=complaints,
        leaderboard=leaderboard,
        modules=modules,
        forum_posts=forum_posts,
        notifications=notifications,
        unread=unread,
        user=user,
        meetings=meetings,
    )

@app.route("/complaint/new", methods=["POST"])
@login_required
def new_complaint():
    db  = get_db()
    uid = session["user_id"]

    title       = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    category    = request.form.get("category", "general")
    ward        = request.form.get("ward", session.get("ward", ""))
    lat         = request.form.get("latitude", 0)
    lon         = request.form.get("longitude", 0)

    image_path = save_upload(request.files.get("image"), ALLOWED_IMAGE)
    voice_path = save_upload(request.files.get("voice"), ALLOWED_AUDIO)

    db.execute(
        """INSERT INTO complaints
           (user_id,title,description,category,ward,image_path,voice_path,latitude,longitude)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (uid, title, description, category, ward, image_path, voice_path, lat, lon)
    )

    # Award points to resident
    db.execute("UPDATE users SET points=points+10 WHERE id=?", (uid,))

    # Notify BMC workers in same ward
    bmc_workers = db.execute(
        "SELECT id FROM users WHERE role='bmc' AND (ward=? OR ward='All')", (ward,)
    ).fetchall()
    for w in bmc_workers:
        add_notification(db, w["id"],
            f"New complaint in {ward}: {title}", "alert")

    db.commit()
    flash("Complaint submitted successfully! +10 points awarded.", "success")
    return redirect(url_for("index"))

@app.route("/forum/post", methods=["POST"])
@login_required
def forum_post():
    db  = get_db()
    uid = session["user_id"]
    title = request.form.get("title", "").strip()
    body  = request.form.get("body", "").strip()
    tag   = request.form.get("tag", "suggestion")
    db.execute(
        "INSERT INTO forum_posts (user_id,title,body,tag) VALUES (?,?,?,?)",
        (uid, title, body, tag)
    )
    db.commit()
    flash("Post submitted to forum.", "success")
    return redirect(url_for("index"))

@app.route("/forum/comment", methods=["POST"])
@login_required
def forum_comment():
    db     = get_db()
    uid    = session["user_id"]
    post_id = request.form.get("post_id")
    body    = request.form.get("body", "").strip()
    db.execute(
        "INSERT INTO forum_comments (post_id,user_id,body) VALUES (?,?,?)",
        (post_id, uid, body)
    )
    db.commit()
    flash("Comment added.", "success")
    return redirect(url_for("index"))

@app.route("/notifications/read", methods=["POST"])
@login_required
def mark_notifications_read():
    db  = get_db()
    uid = session["user_id"]
    db.execute("UPDATE notifications SET is_read=1 WHERE user_id=?", (uid,))
    db.commit()
    return jsonify({"status": "ok"})

# ─────────────────────────── BMC Dashboard ───────────────────────────

@app.route("/bmc")
@login_required
@role_required("bmc", "ngo")
def bmc_dashboard():
    db   = get_db()
    uid  = session["user_id"]
    ward = session.get("ward", "")

    if session["role"] == "bmc":
        complaints = db.execute(
            """SELECT c.*, u.name as user_name FROM complaints c
               JOIN users u ON c.user_id=u.id
               WHERE c.ward=? OR ?=''
               ORDER BY c.created DESC""",
            (ward, ward)
        ).fetchall()
    else:
        complaints = db.execute(
            """SELECT c.*, u.name as user_name FROM complaints c
               JOIN users u ON c.user_id=u.id
               ORDER BY c.created DESC"""
        ).fetchall()

    meetings = db.execute(
        """SELECT m.*, u.name as organizer_name FROM meetings m
           JOIN users u ON m.organizer_id=u.id
           ORDER BY m.meeting_date DESC LIMIT 20"""
    ).fetchall()

    unread = get_unread_count(db, uid)
    notifications = db.execute(
        "SELECT * FROM notifications WHERE user_id=? ORDER BY created DESC LIMIT 20", (uid,)
    ).fetchall()

    return render_template(
        "bmc.html",
        complaints=complaints,
        meetings=meetings,
        notifications=notifications,
        unread=unread,
    )

@app.route("/complaint/<int:cid>/respond", methods=["POST"])
@login_required
@role_required("bmc", "ngo")
def respond_complaint(cid):
    db  = get_db()
    uid = session["user_id"]

    message    = request.form.get("message", "").strip()
    new_status = request.form.get("status", "in_progress")
    media_file = request.files.get("media")
    media_path = ""
    media_type = ""

    if media_file and media_file.filename:
        ext = media_file.filename.rsplit(".", 1)[-1].lower()
        if ext in ALLOWED_IMAGE:
            media_path = save_upload(media_file, ALLOWED_IMAGE)
            media_type = "image"
        elif ext in ALLOWED_VIDEO:
            media_path = save_upload(media_file, ALLOWED_VIDEO)
            media_type = "video"
        elif ext in ALLOWED_AUDIO:
            media_path = save_upload(media_file, ALLOWED_AUDIO)
            media_type = "audio"

    db.execute(
        "INSERT INTO responses (complaint_id,responder_id,message,media_path,media_type) VALUES (?,?,?,?,?)",
        (cid, uid, message, media_path, media_type)
    )
    db.execute(
        "UPDATE complaints SET status=?, updated=CURRENT_TIMESTAMP WHERE id=?",
        (new_status, cid)
    )

    # Notify the resident
    complaint = db.execute("SELECT * FROM complaints WHERE id=?", (cid,)).fetchone()
    if complaint:
        add_notification(db, complaint["user_id"],
            f"Your complaint '{complaint['title']}' status updated to '{new_status}'.", "update")
        if new_status == "resolved":
            db.execute("UPDATE users SET points=points+20 WHERE id=?", (complaint["user_id"],))

    # Check for daily badges
    check_and_award_daily_badges(db, uid)

    db.commit()
    flash("Response submitted successfully.", "success")
    return redirect(url_for("bmc_dashboard"))

@app.route("/complaint/<int:cid>/rate", methods=["POST"])
@login_required
@role_required("resident")
def rate_complaint(cid):
    """Resident rates BMC worker's response."""
    db = get_db()
    uid = session["user_id"]
    
    rating = request.form.get("rating", 0, type=int)
    comment = request.form.get("comment", "").strip()
    
    complaint = db.execute("SELECT * FROM complaints WHERE id=?", (cid,)).fetchone()
    if not complaint or complaint["user_id"] != uid:
        flash("Invalid complaint.", "danger")
        return redirect(url_for("index"))
    
    # Get the worker who responded
    response = db.execute(
        "SELECT responder_id FROM responses WHERE complaint_id=? ORDER BY created DESC LIMIT 1",
        (cid,)
    ).fetchone()
    
    if response:
        worker_id = response["responder_id"]
        db.execute(
            """INSERT INTO feedback_ratings (complaint_id, worker_id, citizen_id, rating, comment)
               VALUES (?,?,?,?,?)""",
            (cid, worker_id, uid, rating, comment)
        )
        
        # Calculate score and check for badges
        calculate_worker_score(db, worker_id, date.today().isoformat())
        check_and_award_badges(db, worker_id)
        check_and_award_daily_badges(db, worker_id)
        
        db.commit()
        flash("Thank you for your feedback!", "success")
    
    return redirect(url_for("index"))

@app.route("/worker/attendance", methods=["POST"])
@login_required
@role_required("bmc")
def mark_attendance():
    """Mark attendance for BMC worker."""
    db = get_db()
    uid = session["user_id"]
    
    is_present = request.form.get("is_present", 1, type=int)
    attendance_date = request.form.get("date", date.today().isoformat())
    
    db.execute(
        """INSERT OR REPLACE INTO worker_attendance (worker_id, attendance_date, is_present)
           VALUES (?,?,?)""",
        (uid, attendance_date, is_present)
    )
    
    # Recalculate score
    calculate_worker_score(db, uid, attendance_date)
    check_and_award_badges(db, uid)
    
    db.commit()
    return jsonify({"status": "ok"})

@app.route("/api/worker/<int:worker_id>/scorecard")
def api_worker_scorecard(worker_id):
    """Get worker's performance scorecard."""
    db = get_db()
    
    # Weekly score
    weekly_score = get_weekly_performance_score(db, worker_id)
    
    # Daily scores for the week
    week_start = (date.today() - timedelta(days=7)).isoformat()
    daily_scores = db.execute(
        """SELECT score_date, total_score, quick_resolution_points, attendance_points, feedback_points
           FROM worker_daily_scores
           WHERE worker_id=? AND score_date >= ?
           ORDER BY score_date DESC""",
        (worker_id, week_start)
    ).fetchall()
    
    # Badges
    badges = get_worker_badges(db, worker_id)
    badges_list = [{"name": b["name"], "emoji": b["emoji"], "description": b["description"]} for b in badges]
    
    # Feedback ratings
    feedback = db.execute(
        """SELECT AVG(rating) as avg_rating, COUNT(*) as total_ratings
           FROM feedback_ratings
           WHERE worker_id=?""",
        (worker_id,)
    ).fetchone()
    
    avg_rating = feedback["avg_rating"] or 0
    total_ratings = feedback["total_ratings"] or 0
    
    # Complaint stats
    stats = db.execute(
        """SELECT COUNT(*) as total, 
                  SUM(CASE WHEN status='resolved' THEN 1 ELSE 0 END) as resolved,
                  SUM(CASE WHEN status='in_progress' THEN 1 ELSE 0 END) as in_progress,
                  SUM(CASE WHEN status='pending' THEN 1 ELSE 0 END) as pending
           FROM responses r
           JOIN complaints c ON r.complaint_id=c.id
           WHERE r.responder_id=?""",
        (worker_id,)
    ).fetchone()
    
    return jsonify({
        "weekly_score": weekly_score,
        "daily_scores": [dict(d) for d in daily_scores],
        "badges": badges_list,
        "feedback": {
            "average_rating": round(avg_rating, 1) if avg_rating else 0,
            "total_ratings": total_ratings,
            "stars": "⭐" * int(avg_rating) if avg_rating else ""
        },
        "complaint_stats": dict(stats) if stats else {"total": 0, "resolved": 0, "in_progress": 0, "pending": 0}
    })

@app.route("/api/workers/leaderboard")
def api_workers_leaderboard():
    """Get BMC workers leaderboard."""
    db = get_db()
    
    week_start = (date.today() - timedelta(days=7)).isoformat()
    workers = db.execute(
        """SELECT u.id, u.name, u.ward, SUM(ws.total_score) as weekly_score, 
                  COUNT(DISTINCT wb.badge_id) as badge_count
           FROM users u
           LEFT JOIN worker_daily_scores ws ON u.id=ws.worker_id AND ws.score_date >= ?
           LEFT JOIN worker_badges wb ON u.id=wb.worker_id
           WHERE u.role='bmc'
           GROUP BY u.id
           ORDER BY weekly_score DESC LIMIT 10""",
        (week_start,)
    ).fetchall()
    
    return jsonify([dict(w) for w in workers])

@app.route("/api/worker/top-of-week")
def api_top_worker_of_week():
    """Get top worker of the week."""
    db = get_db()
    ward = request.args.get("ward")
    
    top_worker = get_top_worker_of_week(db, ward)
    
    if top_worker:
        top_worker = dict(top_worker)
        badges = get_worker_badges(db, top_worker["id"])
        top_worker["badges"] = [{"name": b["name"], "emoji": b["emoji"]} for b in badges]
    
    return jsonify(top_worker)

@app.route("/api/worker/<int:worker_id>/daily-badges")
@login_required
def api_worker_daily_badges(worker_id):
    """Get today's daily badges for a worker."""
    db = get_db()
    
    # Get current user's daily badges if they're checking their own
    if session.get("user_id") != worker_id and session.get("role") != "ngo":
        return jsonify({"error": "Unauthorized"}), 403
    
    summary = get_daily_badges_summary(db, worker_id)
    return jsonify(summary)

@app.route("/api/worker/<int:worker_id>/check-daily-badges", methods=["POST"])
@login_required
@role_required("bmc", "ngo")
def api_check_daily_badges(worker_id):
    """Manually trigger daily badge check (for admin/ngo). Badges auto-check on responses."""
    db = get_db()
    
    # Only allow if is admin/ngo or checking own badges
    if session.get("role") == "bmc" and session.get("user_id") != worker_id:
        return jsonify({"error": "Can only check your own badges"}), 403
    
    check_and_award_daily_badges(db, worker_id)
    summary = get_daily_badges_summary(db, worker_id)
    
    return jsonify({"status": "checked", "summary": summary})

@app.route("/admin/backfill-badges")
@login_required
@role_required("ngo")
def admin_backfill_badges():
    """Run through all BMC workers and award any badges they have already earned."""
    db = get_db()
    workers = db.execute("SELECT id FROM users WHERE role='bmc'").fetchall()
    total = 0
    for w in workers:
        wid = w["id"]
        check_and_award_badges(db, wid)
        check_and_award_daily_badges(db, wid)
        total += 1
    return jsonify({"status": "done", "workers_processed": total})

@app.route("/meeting/schedule", methods=["POST"])
@login_required
@role_required("bmc", "ngo")
def schedule_meeting():
    db  = get_db()
    uid = session["user_id"]

    title       = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    date_str    = request.form.get("meeting_date", "")
    time_str    = request.form.get("meeting_time", "")
    location    = request.form.get("location", "").strip()
    mode        = request.form.get("mode", "offline")
    link        = request.form.get("link", "").strip()

    db.execute(
        """INSERT INTO meetings
           (organizer_id,title,description,meeting_date,meeting_time,location,mode,link)
           VALUES (?,?,?,?,?,?,?,?)""",
        (uid, title, description, date_str, time_str, location, mode, link)
    )

    # Notify all users
    all_users = db.execute("SELECT id FROM users").fetchall()
    for u in all_users:
        add_notification(db, u["id"],
            f"New meeting scheduled: '{title}' on {date_str} at {time_str}", "meeting")

    db.commit()
    flash("Meeting scheduled and all users notified.", "success")
    return redirect(url_for("bmc_dashboard") if session["role"] == "bmc" else url_for("ngo_dashboard"))

# ─────────────────────────── NGO Dashboard ───────────────────────────

@app.route("/ngo")
@login_required
@role_required("ngo")
def ngo_dashboard():
    db  = get_db()
    uid = session["user_id"]

    all_complaints = db.execute(
        """SELECT c.*, u.name as user_name FROM complaints c
           JOIN users u ON c.user_id=u.id
           ORDER BY c.created DESC"""
    ).fetchall()

    stats = {
        "total":      db.execute("SELECT COUNT(*) as n FROM complaints").fetchone()["n"],
        "pending":    db.execute("SELECT COUNT(*) as n FROM complaints WHERE status='pending'").fetchone()["n"],
        "in_progress":db.execute("SELECT COUNT(*) as n FROM complaints WHERE status='in_progress'").fetchone()["n"],
        "resolved":   db.execute("SELECT COUNT(*) as n FROM complaints WHERE status='resolved'").fetchone()["n"],
        "residents":  db.execute("SELECT COUNT(*) as n FROM users WHERE role='resident'").fetchone()["n"],
        "bmc_workers":db.execute("SELECT COUNT(*) as n FROM users WHERE role='bmc'").fetchone()["n"],
    }

    ward_stats = db.execute(
        """SELECT ward, COUNT(*) as total,
           SUM(CASE WHEN status='resolved' THEN 1 ELSE 0 END) as resolved
           FROM complaints GROUP BY ward ORDER BY total DESC"""
    ).fetchall()

    top_residents = db.execute(
        "SELECT name, points, ward FROM users WHERE role='resident' ORDER BY points DESC LIMIT 5"
    ).fetchall()

    meetings = db.execute(
        """SELECT m.*, u.name as organizer_name FROM meetings m
           JOIN users u ON m.organizer_id=u.id
           ORDER BY m.meeting_date DESC"""
    ).fetchall()

    forum_posts = db.execute(
        "SELECT p.*, u.name as author FROM forum_posts p JOIN users u ON p.user_id=u.id ORDER BY p.created DESC"
    ).fetchall()

    impact = db.execute(
        "SELECT * FROM impact_reports ORDER BY generated DESC LIMIT 6"
    ).fetchall()

    unread = get_unread_count(db, uid)
    notifications = db.execute(
        "SELECT * FROM notifications WHERE user_id=? ORDER BY created DESC LIMIT 20", (uid,)
    ).fetchall()

    return render_template(
        "ngo.html",
        all_complaints=all_complaints,
        stats=stats,
        ward_stats=ward_stats,
        top_residents=top_residents,
        meetings=meetings,
        forum_posts=forum_posts,
        impact=impact,
        notifications=notifications,
        unread=unread,
    )

@app.route("/impact/generate", methods=["POST"])
@login_required
@role_required("ngo")
def generate_impact():
    db   = get_db()
    now  = datetime.now()
    month = now.strftime("%B")
    year  = now.year

    total      = db.execute("SELECT COUNT(*) as n FROM complaints").fetchone()["n"]
    resolved   = db.execute("SELECT COUNT(*) as n FROM complaints WHERE status='resolved'").fetchone()["n"]
    pending    = db.execute("SELECT COUNT(*) as n FROM complaints WHERE status='pending'").fetchone()["n"]
    top_ward_r = db.execute(
        "SELECT ward, COUNT(*) as n FROM complaints GROUP BY ward ORDER BY n DESC LIMIT 1"
    ).fetchone()
    top_res_r  = db.execute(
        "SELECT name FROM users WHERE role='resident' ORDER BY points DESC LIMIT 1"
    ).fetchone()

    top_ward = top_ward_r["ward"] if top_ward_r else "-"
    top_res  = top_res_r["name"]  if top_res_r  else "-"

    db.execute(
        """INSERT INTO impact_reports
           (month,year,total_complaints,resolved,pending,top_ward,top_resident)
           VALUES (?,?,?,?,?,?,?)""",
        (month, year, total, resolved, pending, top_ward, top_res)
    )
    db.commit()
    flash(f"Monthly impact report for {month} {year} generated.", "success")
    return redirect(url_for("ngo_dashboard"))

# ─────────────────────────── API Endpoints ───────────────────────────

@app.route("/api/complaints")
@login_required
def api_complaints():
    db = get_db()
    ward = request.args.get("ward", "")
    status = request.args.get("status", "")
    query = "SELECT c.*, u.name as user_name FROM complaints c JOIN users u ON c.user_id=u.id WHERE 1=1"
    params = []
    if ward:
        query += " AND c.ward=?"
        params.append(ward)
    if status:
        query += " AND c.status=?"
        params.append(status)
    query += " ORDER BY c.created DESC"
    rows = db.execute(query, params).fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/api/complaint/<int:cid>/responses")
@login_required
def api_responses(cid):
    db = get_db()
    rows = db.execute(
        """SELECT r.*, u.name as responder_name FROM responses r
           JOIN users u ON r.responder_id=u.id
           WHERE r.complaint_id=? ORDER BY r.created""",
        (cid,)
    ).fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/api/leaderboard")
def api_leaderboard():
    db = get_db()
    rows = db.execute(
        "SELECT id, name, points, ward FROM users WHERE role='resident' ORDER BY points DESC LIMIT 10"
    ).fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/api/complaints/heatmap")
def api_complaints_heatmap():
    """Return complaint geo-data for the heatmap / spot map visualisation."""
    db = get_db()
    rows = db.execute(
        """SELECT id, title, category, status, ward, latitude, longitude, created
           FROM complaints
           WHERE latitude != 0 AND longitude != 0
           ORDER BY created DESC"""
    ).fetchall()
    # Also include complaints without GPS – place them on a default ward point
    # so the map is still useful even with no GPS data.
    no_gps = db.execute(
        """SELECT id, title, category, status, ward, latitude, longitude, created
           FROM complaints
           WHERE latitude = 0 AND longitude = 0
           ORDER BY created DESC LIMIT 200"""
    ).fetchall()
    return jsonify({
        "points": [dict(r) for r in rows],
        "no_gps": [dict(r) for r in no_gps],
    })

@app.route("/api/tts", methods=["POST"])
@login_required
def tts_stub():
    """
    Stub for Local Language TTS API integration.
    In production, call IndicTTS / Google Cloud TTS / MaryTTS here.
    """
    data = request.get_json()
    text = data.get("text", "")
    lang = data.get("lang", "en")
    # TODO: integrate with real TTS service
    return jsonify({
        "status": "ok",
        "message": f"TTS request received for language '{lang}'",
        "text": text,
        "audio_url": None   # Replace with actual TTS audio URL
    })

@app.route("/api/sms/send", methods=["POST"])
@login_required
def sms_stub():
    """
    Stub for SMS Alerts (integrate Twilio / MSG91 / Gupshup here).
    """
    data  = request.get_json()
    phone = data.get("phone", "")
    msg   = data.get("message", "")
    # TODO: integrate with SMS provider
    print(f"[SMS STUB] To: {phone} | Msg: {msg}")
    return jsonify({"status": "queued", "to": phone})

@app.route("/api/whatsapp/send", methods=["POST"])
@login_required
def whatsapp_stub():
    """
    Stub for WhatsApp Bot (integrate Twilio WhatsApp / Wati / 360Dialog here).
    """
    data  = request.get_json()
    phone = data.get("phone", "")
    msg   = data.get("message", "")
    # TODO: integrate with WhatsApp provider
    print(f"[WHATSAPP STUB] To: {phone} | Msg: {msg}")
    return jsonify({"status": "queued", "to": phone})

@app.route("/api/voice-assistant", methods=["POST"])
@login_required
def voice_assistant():
    """
    Voice-Based Waste Assistant.
    Matches user voice query (transcript) to FAQ/module answers.
    """
    data  = request.get_json()
    query = data.get("query", "").lower()

    answers = {
        "segregation": "Separate your waste into green (wet), blue (dry), and red (hazardous) bins.",
        "compost":     "Composting takes 4-6 weeks. Use vegetable peels, fruit scraps.",
        "plastic":     "Replace single-use plastics with cloth bags and steel bottles.",
        "ewaste":      "Drop e-waste at authorised collection centers. Never in regular bins.",
        "complaint":   "Go to your dashboard and tap 'New Complaint' to upload photo or voice.",
    }
    for keyword, answer in answers.items():
        if keyword in query:
            return jsonify({"answer": answer})

    return jsonify({"answer": "I'm not sure about that. Please contact your local BMC office or use our forum."})

# ─────────────────────────── File Serving ───────────────────────────

@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

# ─────────────────────────── Community Chat ───────────────────────────

@app.route("/chat")
@login_required
def chat():
    db   = get_db()
    uid  = session["user_id"]
    room = request.args.get("room", "general")
    # available rooms
    rooms = [
        {"id": "general",     "name": "🌿 General",        "desc": "Open community chat"},
        {"id": "complaints",  "name": "🗑️ Complaints",     "desc": "Discuss waste issues"},
        {"id": "bmc-updates", "name": "🏛️ BMC Updates",    "desc": "Official BMC updates"},
        {"id": "ngo-corner",  "name": "🤝 NGO Corner",     "desc": "NGO collaboration"},
        {"id": "tips",        "name": "💡 Eco Tips",        "desc": "Share eco-friendly tips"},
    ]
    # fetch last 60 messages for the room
    messages = db.execute(
        """SELECT cm.*, u.name as sender_name, u.role as sender_role
           FROM chat_messages cm
           JOIN users u ON cm.user_id = u.id
           WHERE cm.room=?
           ORDER BY cm.created DESC LIMIT 60""",
        (room,)
    ).fetchall()
    messages = list(reversed(messages))
    unread = get_unread_count(db, uid)
    notifications = db.execute(
        "SELECT * FROM notifications WHERE user_id=? ORDER BY created DESC LIMIT 20", (uid,)
    ).fetchall()
    return render_template(
        "chat.html",
        rooms=rooms,
        current_room=room,
        messages=messages,
        notifications=notifications,
        unread=unread,
    )

# SocketIO events ─────────────────────────────────────────────

@socketio.on("connect")
def on_connect():
    """Auto-join each user into their personal notification room on connect."""
    uid = session.get("user_id")
    if uid:
        join_room(f"user_{uid}")

@socketio.on("join")
def on_join(data):
    room = data.get("room", "general")
    join_room(room)
    emit("status", {"msg": f"{session.get('user_name','Someone')} joined the room."}, to=room)

@socketio.on("leave")
def on_leave(data):
    room = data.get("room", "general")
    leave_room(room)

@socketio.on("send_message")
def handle_message(data):
    if "user_id" not in session:
        return
    room    = data.get("room", "general")
    message = data.get("message", "").strip()
    if not message:
        return
    uid  = session["user_id"]
    name = session.get("user_name", "User")
    role = session.get("role", "resident")
    # persist
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute(
        "INSERT INTO chat_messages (user_id, room, message) VALUES (?,?,?)",
        (uid, room, message)
    )
    db.commit()
    db.close()
    now = datetime.now().strftime("%H:%M")
    emit("new_message", {
        "sender":      name,
        "sender_role": role,
        "message":     message,
        "time":        now,
        "uid":         uid,
    }, to=room)

@app.route("/chat/history")
@login_required
def chat_history():
    """JSON endpoint – load older messages (pagination)."""
    db     = get_db()
    room   = request.args.get("room", "general")
    before = request.args.get("before_id", 99999999, type=int)
    rows   = db.execute(
        """SELECT cm.id, cm.message, cm.created, u.name as sender_name, u.role as sender_role
           FROM chat_messages cm JOIN users u ON cm.user_id=u.id
           WHERE cm.room=? AND cm.id < ?
           ORDER BY cm.id DESC LIMIT 30""",
        (room, before)
    ).fetchall()
    return jsonify([dict(r) for r in reversed(rows)])


# ─────────────────────────── Community (DM) Routes ───────────────────────────

@app.route("/community")
@login_required
def community():
    """Community page: shows nearby users (same ward) for direct messaging."""
    db  = get_db()
    uid = session["user_id"]
    my_ward = session.get("ward", "")

    # Nearby users = same ward, or all if ward is empty / "All"
    if my_ward and my_ward.lower() not in ("", "all"):
        nearby = db.execute(
            "SELECT id, name, role, ward FROM users WHERE id!=? AND ward=? ORDER BY name",
            (uid, my_ward)
        ).fetchall()
    else:
        nearby = db.execute(
            "SELECT id, name, role, ward FROM users WHERE id!=? ORDER BY name LIMIT 50",
            (uid,)
        ).fetchall()

    # Get last unread count per peer
    unread_by_peer = {}
    rows = db.execute(
        """SELECT sender_id, COUNT(*) as cnt FROM direct_messages
           WHERE receiver_id=? AND is_read=0 GROUP BY sender_id""",
        (uid,)
    ).fetchall()
    for r in rows:
        unread_by_peer[r["sender_id"]] = r["cnt"]

    # Get last message snippet per peer
    last_msg_by_peer = {}
    for peer in nearby:
        row = db.execute(
            """SELECT message, created FROM direct_messages
               WHERE (sender_id=? AND receiver_id=?) OR (sender_id=? AND receiver_id=?)
               ORDER BY created DESC LIMIT 1""",
            (uid, peer["id"], peer["id"], uid)
        ).fetchone()
        if row:
            last_msg_by_peer[peer["id"]] = {"message": row["message"], "created": row["created"]}

    # Convert Row objects to plain dicts so Jinja |tojson works
    nearby = [dict(u) for u in nearby]

    unread  = get_unread_count(db, uid)
    notifications = db.execute(
        "SELECT * FROM notifications WHERE user_id=? ORDER BY created DESC LIMIT 20", (uid,)
    ).fetchall()
    return render_template(
        "community.html",
        nearby=nearby,
        unread_by_peer=unread_by_peer,
        last_msg_by_peer=last_msg_by_peer,
        unread=unread,
        notifications=notifications,
    )


@app.route("/dm/history")
@login_required
def dm_history():
    """JSON API: conversation between current user and peer."""
    db        = get_db()
    uid       = session["user_id"]
    peer_id   = request.args.get("peer_id", type=int)
    before_id = request.args.get("before_id", 99999999, type=int)
    if not peer_id:
        return jsonify([])
    # Mark messages from peer as read
    db.execute(
        "UPDATE direct_messages SET is_read=1 WHERE sender_id=? AND receiver_id=?",
        (peer_id, uid)
    )
    db.commit()
    rows = db.execute(
        """SELECT dm.id, dm.message, dm.created, dm.sender_id, dm.receiver_id,
                  u.name as sender_name, u.role as sender_role
           FROM direct_messages dm JOIN users u ON dm.sender_id=u.id
           WHERE ((dm.sender_id=? AND dm.receiver_id=?) OR (dm.sender_id=? AND dm.receiver_id=?))
             AND dm.id < ?
           ORDER BY dm.id DESC LIMIT 40""",
        (uid, peer_id, peer_id, uid, before_id)
    ).fetchall()
    return jsonify([dict(r) for r in reversed(rows)])


# SocketIO: Direct Message events ─────────────────────────────────────────────

@socketio.on("dm_join")
def dm_join(data):
    """Join a private room between two users."""
    uid     = session.get("user_id")
    peer_id = data.get("peer_id")
    if uid and peer_id:
        room = f"dm_{min(uid, peer_id)}_{max(uid, peer_id)}"
        join_room(room)

@socketio.on("dm_send")
def dm_send(data):
    """Send a direct message."""
    if "user_id" not in session:
        return
    uid     = session["user_id"]
    peer_id = data.get("peer_id")
    message = data.get("message", "").strip()
    if not (peer_id and message):
        return
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    cur = db.execute(
        "INSERT INTO direct_messages (sender_id, receiver_id, message) VALUES (?,?,?)",
        (uid, peer_id, message)
    )
    db.commit()
    msg_id = cur.lastrowid
    created = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    db.close()

    room = f"dm_{min(uid, peer_id)}_{max(uid, peer_id)}"
    payload = {
        "id":          msg_id,
        "sender_id":   uid,
        "receiver_id": peer_id,
        "sender_name": session.get("user_name", "User"),
        "sender_role": session.get("role", "resident"),
        "message":     message,
        "created":     created,
    }
    # Deliver to everyone in the DM room (includes sender via include_self=True)
    emit("dm_message", payload, to=room, include_self=True)
    # Also deliver to the receiver's personal room in case they haven't
    # opened this chat yet (they are always auto-joined to user_{id} on connect)
    emit("dm_message", payload, to=f"user_{peer_id}")

# ─────────────────────────── PDF Report Generation ───────────────────────────

def _build_report_pdf(period: str, period_label: str) -> bytes:
    """Build a full PDF report and return it as bytes."""
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    now = datetime.now()
    if period == "daily":
        since = (now - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
    else:  # weekly
        since = (now - timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")

    # ─── fetch data ───
    total    = db.execute("SELECT COUNT(*) as n FROM complaints WHERE created>=?", (since,)).fetchone()["n"]
    resolved = db.execute("SELECT COUNT(*) as n FROM complaints WHERE status='resolved' AND created>=?", (since,)).fetchone()["n"]
    pending  = db.execute("SELECT COUNT(*) as n FROM complaints WHERE status='pending'  AND created>=?", (since,)).fetchone()["n"]
    in_prog  = db.execute("SELECT COUNT(*) as n FROM complaints WHERE status='in_progress' AND created>=?", (since,)).fetchone()["n"]

    ward_rows = db.execute(
        """SELECT ward, COUNT(*) as total,
           SUM(CASE WHEN status='resolved' THEN 1 ELSE 0 END) as resolved
           FROM complaints WHERE created>=? GROUP BY ward ORDER BY total DESC LIMIT 10""",
        (since,)
    ).fetchall()

    cat_rows = db.execute(
        """SELECT category, COUNT(*) as n FROM complaints WHERE created>=?
           GROUP BY category ORDER BY n DESC""",
        (since,)
    ).fetchall()

    recent = db.execute(
        """SELECT c.id, c.title, c.status, c.ward, c.category, c.created, u.name as resident
           FROM complaints c JOIN users u ON c.user_id=u.id
           WHERE c.created>=? ORDER BY c.created DESC LIMIT 20""",
        (since,)
    ).fetchall()

    top_residents = db.execute(
        "SELECT name, points, ward FROM users WHERE role='resident' ORDER BY points DESC LIMIT 5"
    ).fetchall()

    db.close()

    # ─── build PDF ───
    buf    = io.BytesIO()
    doc    = SimpleDocTemplate(buf, pagesize=A4,
                               rightMargin=1.8*cm, leftMargin=1.8*cm,
                               topMargin=1.5*cm, bottomMargin=1.5*cm)
    styles = getSampleStyleSheet()
    GREEN  = colors.HexColor("#2e7d32")
    LGRAY  = colors.HexColor("#f1f8e9")
    DGRAY  = colors.HexColor("#546e7a")

    h1 = ParagraphStyle("h1", parent=styles["Heading1"], fontSize=22,
                        textColor=GREEN, alignment=TA_CENTER, spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=styles["Heading2"], fontSize=13,
                        textColor=GREEN, spaceBefore=12, spaceAfter=4)
    sub= ParagraphStyle("sub", parent=styles["Normal"], fontSize=9,
                        textColor=DGRAY, alignment=TA_CENTER, spaceAfter=10)
    body=ParagraphStyle("body", parent=styles["Normal"], fontSize=9, leading=13)

    story = []

    # Header
    story.append(Paragraph("🌿 EcoSaksham", h1))
    story.append(Paragraph(
        f"{period_label} Waste Management Report &nbsp;|&nbsp; Generated: {now.strftime('%d %b %Y, %I:%M %p')}",
        sub))
    story.append(HRFlowable(width="100%", thickness=2, color=GREEN))
    story.append(Spacer(1, 0.4*cm))

    # Summary Cards
    story.append(Paragraph("Executive Summary", h2))
    summary_data = [
        ["Metric", "Count"],
        ["Total Complaints", str(total)],
        ["Resolved",         str(resolved)],
        ["In Progress",      str(in_prog)],
        ["Pending",          str(pending)],
        ["Resolution Rate",  f"{(resolved/total*100):.1f}%" if total else "N/A"],
    ]
    t = Table(summary_data, colWidths=[9*cm, 5*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(1,0), GREEN),
        ("TEXTCOLOR",    (0,0),(1,0), colors.white),
        ("FONTNAME",     (0,0),(1,0), "Helvetica-Bold"),
        ("FONTSIZE",     (0,0),(-1,-1), 10),
        ("BACKGROUND",   (0,1),(1,1), LGRAY),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [LGRAY, colors.white]),
        ("GRID",         (0,0),(-1,-1), 0.5, colors.HexColor("#c8e6c9")),
        ("ALIGN",        (1,0),(1,-1), "CENTER"),
        ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
        ("TOPPADDING",   (0,0),(-1,-1), 6),
        ("BOTTOMPADDING",(0,0),(-1,-1), 6),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.5*cm))

    # Ward breakdown
    if ward_rows:
        story.append(Paragraph("Ward-wise Breakdown", h2))
        ward_data = [["Ward", "Total", "Resolved", "Pending"]]
        for r in ward_rows:
            pend = r["total"] - r["resolved"]
            ward_data.append([r["ward"] or "Unknown", str(r["total"]), str(r["resolved"]), str(pend)])
        wt = Table(ward_data, colWidths=[7*cm, 3*cm, 3*cm, 3*cm])
        wt.setStyle(TableStyle([
            ("BACKGROUND",   (0,0),(-1,0), GREEN),
            ("TEXTCOLOR",    (0,0),(-1,0), colors.white),
            ("FONTNAME",     (0,0),(-1,0), "Helvetica-Bold"),
            ("FONTSIZE",     (0,0),(-1,-1), 9),
            ("ROWBACKGROUNDS",(0,1),(-1,-1), [LGRAY, colors.white]),
            ("GRID",         (0,0),(-1,-1), 0.5, colors.HexColor("#c8e6c9")),
            ("ALIGN",        (1,0),(-1,-1), "CENTER"),
            ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
            ("TOPPADDING",   (0,0),(-1,-1), 5),
            ("BOTTOMPADDING",(0,0),(-1,-1), 5),
        ]))
        story.append(wt)
        story.append(Spacer(1, 0.5*cm))

    # Category breakdown
    if cat_rows:
        story.append(Paragraph("Category Breakdown", h2))
        cat_data = [["Category", "Count"]]
        for r in cat_rows:
            cat_data.append([r["category"].title(), str(r["n"])])
        ct = Table(cat_data, colWidths=[9*cm, 5*cm])
        ct.setStyle(TableStyle([
            ("BACKGROUND",   (0,0),(-1,0), GREEN),
            ("TEXTCOLOR",    (0,0),(-1,0), colors.white),
            ("FONTNAME",     (0,0),(-1,0), "Helvetica-Bold"),
            ("FONTSIZE",     (0,0),(-1,-1), 9),
            ("ROWBACKGROUNDS",(0,1),(-1,-1), [LGRAY, colors.white]),
            ("GRID",         (0,0),(-1,-1), 0.5, colors.HexColor("#c8e6c9")),
            ("ALIGN",        (1,0),(1,-1), "CENTER"),
            ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
            ("TOPPADDING",   (0,0),(-1,-1), 5),
            ("BOTTOMPADDING",(0,0),(-1,-1), 5),
        ]))
        story.append(ct)
        story.append(Spacer(1, 0.5*cm))

    # Top residents leaderboard
    if top_residents:
        story.append(Paragraph("Top Eco-Warriors (Leaderboard)", h2))
        lr_data = [["#", "Name", "Ward", "Points"]]
        for i, r in enumerate(top_residents, 1):
            lr_data.append([str(i), r["name"], r["ward"] or "-", str(r["points"])])
        lrt = Table(lr_data, colWidths=[1.5*cm, 7*cm, 4*cm, 3.5*cm])
        lrt.setStyle(TableStyle([
            ("BACKGROUND",   (0,0),(-1,0), GREEN),
            ("TEXTCOLOR",    (0,0),(-1,0), colors.white),
            ("FONTNAME",     (0,0),(-1,0), "Helvetica-Bold"),
            ("FONTSIZE",     (0,0),(-1,-1), 9),
            ("ROWBACKGROUNDS",(0,1),(-1,-1), [LGRAY, colors.white]),
            ("GRID",         (0,0),(-1,-1), 0.5, colors.HexColor("#c8e6c9")),
            ("ALIGN",        (0,0),(0,-1), "CENTER"),
            ("ALIGN",        (3,0),(3,-1), "CENTER"),
            ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
            ("TOPPADDING",   (0,0),(-1,-1), 5),
            ("BOTTOMPADDING",(0,0),(-1,-1), 5),
        ]))
        story.append(lrt)
        story.append(Spacer(1, 0.5*cm))

    # Recent complaints table
    if recent:
        story.append(Paragraph(f"Recent Complaints (last {len(recent)})", h2))
        rc_data = [["ID", "Title", "Ward", "Status", "Date"]]
        for r in recent:
            created = r["created"][:10] if r["created"] else "-"
            rc_data.append([
                str(r["id"]),
                (r["title"][:35] + "…") if len(r["title"]) > 35 else r["title"],
                r["ward"] or "-",
                r["status"].replace("_"," ").title(),
                created,
            ])
        rct = Table(rc_data, colWidths=[1.2*cm, 7.5*cm, 3*cm, 3*cm, 2.3*cm])
        rct.setStyle(TableStyle([
            ("BACKGROUND",   (0,0),(-1,0), GREEN),
            ("TEXTCOLOR",    (0,0),(-1,0), colors.white),
            ("FONTNAME",     (0,0),(-1,0), "Helvetica-Bold"),
            ("FONTSIZE",     (0,0),(-1,-1), 8),
            ("ROWBACKGROUNDS",(0,1),(-1,-1), [LGRAY, colors.white]),
            ("GRID",         (0,0),(-1,-1), 0.5, colors.HexColor("#c8e6c9")),
            ("ALIGN",        (0,0),(0,-1), "CENTER"),
            ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
            ("TOPPADDING",   (0,0),(-1,-1), 4),
            ("BOTTOMPADDING",(0,0),(-1,-1), 4),
        ]))
        story.append(rct)

    story.append(Spacer(1, 0.6*cm))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#c8e6c9")))
    story.append(Paragraph(
        f"<i>EcoSaksham — Empowering Communities for a Cleaner Tomorrow 🌱 | Report generated on {now.strftime('%d %b %Y')}</i>",
        ParagraphStyle("footer", parent=styles["Normal"], fontSize=8,
                       textColor=DGRAY, alignment=TA_CENTER, spaceBefore=6)
    ))

    doc.build(story)
    return buf.getvalue()


@app.route("/report/download")
@login_required
@role_required("bmc", "ngo")
def download_report():
    period = request.args.get("period", "weekly")
    label  = "Daily" if period == "daily" else "Weekly"
    pdf_bytes = _build_report_pdf(period, label)
    filename  = f"EcoSaksham_{label}_Report_{datetime.now().strftime('%Y%m%d')}.pdf"
    response  = make_response(pdf_bytes)
    response.headers["Content-Type"]        = "application/pdf"
    response.headers["Content-Disposition"] = f"attachment; filename={filename}"
    return response


# ─────────────────────────── Error Handlers ───────────────────────────

@app.errorhandler(404)
def not_found(e):
    return render_template("base.html"), 404

@app.errorhandler(413)
def too_large(e):
    flash("File too large. Maximum size is 50 MB.", "danger")
    return redirect(request.referrer or url_for("index"))

# ─────────────────────────── Entry Point ───────────────────────────

# Ensure DB is initialised regardless of how the app is launched (gunicorn / direct)
init_db()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=5000)
    args, _ = parser.parse_known_args()
    socketio.run(app, debug=True, host="0.0.0.0", port=args.port)
