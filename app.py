from pathlib import Path
import os
import secrets
from uuid import uuid4
import sqlite3
from flask import Flask, jsonify, request, send_from_directory, session, g

ROOT = Path(__file__).resolve().parent
PHOTO_NAMES = {"hero.jpg", "sisterhood-portrait.jpg", "student-life.jpg", "alumnae.jpg", "classroom.jpg", "sweaters.jpg", "campus-style.jpg", "community.jpg", "campus-reading.jpg"}

def create_app(database=ROOT / "demo.db", public_demo=False):
    app = Flask(__name__)
    app.config.update(SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32), MAX_CONTENT_LENGTH=4096, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")
    def connect():
        conn = sqlite3.connect(g.demo_db if public_demo else database, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def initialize():
        with connect() as db:
            db.executescript("""
        CREATE TABLE IF NOT EXISTS alumnae(id INTEGER PRIMARY KEY, name TEXT UNIQUE, field TEXT);
        CREATE TABLE IF NOT EXISTS slots(id INTEGER PRIMARY KEY, alumna_id INTEGER REFERENCES alumnae(id), time TEXT);
        CREATE TABLE IF NOT EXISTS requests(id INTEGER PRIMARY KEY, slot_id INTEGER REFERENCES slots(id),
             student TEXT NOT NULL, question TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending');
        CREATE UNIQUE INDEX IF NOT EXISTS one_booking_per_slot ON requests(slot_id) WHERE status='accepted';
        INSERT OR IGNORE INTO alumnae VALUES (1,'Sample Alumna A','Software Engineering'), (2,'Sample Alumna B','Consulting');
        INSERT OR IGNORE INTO slots VALUES (1,1,'Tuesday 3 PM ET'), (2,2,'Thursday 12 PM ET');
            """)
            if public_demo:
                db.executescript("""
                    INSERT OR IGNORE INTO alumnae VALUES
                        (4,'Sample Alumna D','Biotech'),(5,'Sample Alumna E','Finance'),
                        (6,'Sample Alumna F','Finance'),(7,'Sample Alumna G','Media'),
                        (8,'Sample Alumna H','Software Engineering');
                    INSERT OR IGNORE INTO slots VALUES
                        (4,4,'Wednesday 10 AM ET'),(5,5,'Friday 2 PM ET'),
                        (6,6,'Tuesday 3 PM ET'),(8,8,'Thursday 12 PM ET');
                """)

    if public_demo:
        @app.before_request
        def demo_session():
            if "demo_id" not in session:
                session["demo_id"] = uuid4().hex
            folder = Path(database).parent / "demo_sessions"
            folder.mkdir(exist_ok=True)
            g.demo_db = folder / (session["demo_id"] + ".db")
            initialize()
    else:
        initialize()

    @app.get("/profiles")
    def profiles():
        with connect() as db:
            return jsonify([dict(row) for row in db.execute("SELECT * FROM alumnae ORDER BY id")])

    @app.post("/alumnae")
    def create_profile():
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or data.get("name") != "Sample Alumna C":
            return jsonify(error="Choose the fictional sample profile."), 400
        with connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM alumnae WHERE name=?", (data["name"],)).fetchone():
                return jsonify(error="Profile already exists."), 409
            cur = db.execute("INSERT INTO alumnae(name,field) VALUES (?,?)", (data["name"], "Product Management"))
            return jsonify(id=cur.lastrowid), 201

    @app.post("/alumnae/<int:alumna_id>/slots")
    def create_slot(alumna_id):
        data = request.get_json(silent=True)
        if not isinstance(data,dict) or data.get("time") not in ("Wednesday 10 AM ET", "Friday 2 PM ET"):
            return jsonify(error="Choose a sample time."), 400
        with connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if not db.execute("SELECT 1 FROM alumnae WHERE id=?",(alumna_id,)).fetchone():
                return jsonify(error="Profile not found."),404
            if db.execute("SELECT 1 FROM slots WHERE alumna_id=? AND time=?",(alumna_id,data["time"])).fetchone():
                return jsonify(error="Time already exists."),409
            cur=db.execute("INSERT INTO slots(alumna_id,time) VALUES (?,?)",(alumna_id,data["time"]))
            return jsonify(id=cur.lastrowid),201

    @app.get("/")
    def home():
        return send_from_directory(ROOT, "index.html")

    @app.get("/photos/<name>")
    def photo(name):
        if name not in PHOTO_NAMES:
            return jsonify(error="Photo not found."),404
        return send_from_directory(ROOT, name)

    @app.post("/reset")
    def reset():
        if not public_demo: return jsonify(error="Reset is available in the hosted demo."),400
        session.clear()
        return jsonify(status="reset")

    @app.get("/alumnae")
    def directory():
        with connect() as db:
            rows = db.execute("""SELECT a.id,a.name,a.field,s.id AS slot_id,s.time FROM alumnae a
                JOIN slots s ON s.alumna_id=a.id WHERE NOT EXISTS
                (SELECT 1 FROM requests r WHERE r.slot_id=s.id AND r.status='accepted')""").fetchall()
        return jsonify([dict(row) for row in rows])

    @app.get("/requests")
    def list_requests():
        with connect() as db:
            rows = db.execute("SELECT r.*,a.name AS alumna,s.time FROM requests r JOIN slots s ON s.id=r.slot_id JOIN alumnae a ON a.id=s.alumna_id ORDER BY r.id DESC").fetchall()
        return jsonify([dict(row) for row in rows])

    @app.post("/requests")
    def create_request():
        data = request.get_json(silent=True)
        if not isinstance(data, dict): return jsonify(error="Invalid request."),400
        student = data.get("student")
        question = data.get("question")
        slot = data.get("slot_id")
        if public_demo and (student not in ("Sample Student A", "Sample Student B", "Sample Student C") or question not in ("What skills should I build?", "How should I prepare for interviews?")):
            return jsonify(error="Choose fictional demo details."),400
        if type(slot) is not int: return jsonify(error="Choose an available time."),400
        if not isinstance(student,str) or not isinstance(question,str) or not student.strip() or not question.strip() or len(student)>80 or len(question)>500:
            return jsonify(error="Name and question are required."),400
        with connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if not db.execute("SELECT 1 FROM slots WHERE id=?",(slot,)).fetchone():
                return jsonify(error="Time not found."),404
            if db.execute("SELECT 1 FROM requests WHERE slot_id=? AND status='accepted'",(slot,)).fetchone():
                return jsonify(error="Time already booked."),409
            if public_demo and db.execute("SELECT 1 FROM requests WHERE slot_id=? AND student=?",(slot,student)).fetchone():
                return jsonify(error="This sample student already requested the time."),409
            cur=db.execute("INSERT INTO requests(slot_id,student,question) VALUES(?,?,?)",(slot,student.strip(),question.strip()))
            return jsonify(id=cur.lastrowid,status="pending"),201

    @app.patch("/requests/<int:request_id>/accept")
    def accept(request_id):
        try:
            with connect() as db:
                db.execute("BEGIN IMMEDIATE")
                row=db.execute("SELECT * FROM requests WHERE id=?",(request_id,)).fetchone()
                if not row: return jsonify(error="Request not found."),404
                if row["status"]!="pending": return jsonify(error="Request is no longer pending."),409
                if db.execute("SELECT 1 FROM requests WHERE slot_id=? AND status='accepted'",(row["slot_id"],)).fetchone():
                    return jsonify(error="Time already booked."),409
                db.execute("UPDATE requests SET status='accepted' WHERE id=?",(request_id,))
                db.execute("UPDATE requests SET status='declined' WHERE slot_id=? AND id<>? AND status='pending'",(row["slot_id"],request_id))
            return jsonify(status="accepted")
        except sqlite3.IntegrityError:
            return jsonify(error="Time already booked."),409
    return app


if __name__ == "__main__":
    create_app(public_demo=True).run(host="127.0.0.1",port=5000)
