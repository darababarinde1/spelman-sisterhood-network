from pathlib import Path
import sqlite3
from flask import Flask, jsonify, request, send_from_directory

ROOT = Path(__file__).resolve().parent

def create_app(database=ROOT / "demo.db"):
    app = Flask(__name__)
    def connect():
        conn = sqlite3.connect(database, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS alumnae(id INTEGER PRIMARY KEY, name TEXT, field TEXT);
        CREATE TABLE IF NOT EXISTS slots(id INTEGER PRIMARY KEY, alumna_id INTEGER REFERENCES alumnae(id), time TEXT);
        CREATE TABLE IF NOT EXISTS requests(id INTEGER PRIMARY KEY, slot_id INTEGER REFERENCES slots(id),
             student TEXT NOT NULL, question TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending');
        CREATE UNIQUE INDEX IF NOT EXISTS one_booking_per_slot ON requests(slot_id) WHERE status='accepted';
        INSERT OR IGNORE INTO alumnae VALUES (1,'Sample Alumna A','Software Engineering'), (2,'Sample Alumna B','Consulting');
        INSERT OR IGNORE INTO slots VALUES (1,1,'Tuesday 3 PM ET'), (2,2,'Thursday 12 PM ET');
        """)

    @app.get("/")
    def home():
        return send_from_directory(ROOT, "index.html")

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
        data = request.get_json(silent=True) or {}
        student = data.get("student")
        question = data.get("question")
        slot = data.get("slot_id")
        if not isinstance(student,str) or not isinstance(question,str) or not student.strip() or not question.strip() or len(student)>80 or len(question)>500:
            return jsonify(error="Name and question are required."),400
        with connect() as db:
            if not db.execute("SELECT 1 FROM slots WHERE id=?",(slot,)).fetchone():
                return jsonify(error="Time not found."),404
            if db.execute("SELECT 1 FROM requests WHERE slot_id=? AND status='accepted'",(slot,)).fetchone():
                return jsonify(error="Time already booked."),409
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
    create_app().run(host="127.0.0.1",port=5000)
