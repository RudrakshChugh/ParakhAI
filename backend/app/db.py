import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "parakhai.db"


def now():
    return datetime.now(timezone.utc).isoformat()


def connect(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path=DB_PATH):
    conn = connect(db_path)
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS sessions (
        session_id TEXT PRIMARY KEY, case_id TEXT, mode TEXT, status TEXT, created_at TEXT, ended_at TEXT
    );
    CREATE TABLE IF NOT EXISTS messages (
        message_id TEXT PRIMARY KEY, session_id TEXT, role TEXT, text TEXT, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS session_fact_states (
        session_id TEXT, fact_id TEXT, state TEXT, updated_at TEXT,
        PRIMARY KEY (session_id, fact_id)
    );
    CREATE TABLE IF NOT EXISTS disclosure_audit_log (
        event_id TEXT PRIMARY KEY, session_id TEXT, fact_id TEXT, previous_state TEXT, new_state TEXT,
        trigger_topic TEXT, confidence REAL, policy_result TEXT, question_message_id TEXT,
        patient_message_id TEXT, created_at TEXT
    );
    """)
    conn.commit(); conn.close()


def create_session(case, db_path=DB_PATH):
    init_db(db_path)
    session_id = str(uuid.uuid4())
    conn = connect(db_path)
    conn.execute("INSERT INTO sessions VALUES (?, ?, ?, ?, ?, ?)", (session_id, case["case_id"], "mock", "active", now(), None))
    for fact in case["facts"]:
        conn.execute("INSERT INTO session_fact_states VALUES (?, ?, ?, ?)", (session_id, fact["fact_id"], "locked", now()))
    conn.commit(); conn.close()
    return session_id


def add_message(session_id, role, text, db_path=DB_PATH):
    message_id = str(uuid.uuid4())
    conn = connect(db_path)
    conn.execute("INSERT INTO messages VALUES (?, ?, ?, ?, ?)", (message_id, session_id, role, text, now()))
    conn.commit(); conn.close()
    return message_id


def revealed_fact_ids(session_id, db_path=DB_PATH):
    conn = connect(db_path)
    rows = conn.execute("SELECT fact_id FROM session_fact_states WHERE session_id=? AND state='revealed'", (session_id,)).fetchall()
    conn.close()
    return {r["fact_id"] for r in rows}


def record_disclosure(session_id, fact_id, previous, new, topic, confidence, policy, qid, pid, db_path=DB_PATH):
    conn = connect(db_path)
    conn.execute("INSERT INTO disclosure_audit_log VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                 (str(uuid.uuid4()), session_id, fact_id, previous, new, topic, confidence, policy, qid, pid, now()))
    conn.execute("UPDATE session_fact_states SET state=?, updated_at=? WHERE session_id=? AND fact_id=?",
                 (new, now(), session_id, fact_id))
    conn.commit(); conn.close()
