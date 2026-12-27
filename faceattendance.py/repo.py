"""Database operations for face templates, class sessions and attendance."""
from datetime import datetime

import numpy as np

from config import get_connection


def audit(user, action, detail="", conn=None):
    own = conn is None
    conn = conn or get_connection()
    try:
        cur = conn.cursor()
        cur.execute("INSERT INTO audit_log (At, Username, Action, Detail) VALUES (%s,%s,%s,%s)",
                    (datetime.now(), user, action, (detail or "")[:500]))
        conn.commit()
    finally:
        if own:
            conn.close()


# ------------------------------------------------------------- face templates
def load_templates():
    """{student_id: array(n, 128)} of every stored face template."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT Student_id, Vec FROM face_template ORDER BY id")
        grouped = {}
        for sid, blob in cur.fetchall():
            grouped.setdefault(sid, []).append(np.frombuffer(bytes(blob), dtype=np.float32))
        return {sid: np.vstack(v) for sid, v in grouped.items()}
    finally:
        conn.close()


def save_templates(student_id, vectors):
    """Replace this student's templates with `vectors`."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM face_template WHERE Student_id=%s", (str(student_id),))
        cur.executemany("INSERT INTO face_template (Student_id, Vec) VALUES (%s,%s)",
                        [(str(student_id), np.asarray(v, dtype=np.float32).tobytes()) for v in vectors])
        conn.commit()
    finally:
        conn.close()


def delete_templates(student_id):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM face_template WHERE Student_id=%s", (str(student_id),))
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()


# ------------------------------------------------------------- class sessions
def create_session(subject, dep, course, division, late_after, user):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("INSERT INTO class_session (Subject, Dep, Course, Division, Started, Late_after_min, Created_by) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s)",
                    (subject, dep or None, course or None, division or None, datetime.now(), late_after, user))
        conn.commit()
        session_id = cur.lastrowid
        audit(user, "session_start", f"#{session_id} {subject}", conn)
        return session_id
    finally:
        conn.close()


def get_session(session_id):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM class_session WHERE id=%s", (session_id,))
        return cur.fetchone()
    finally:
        conn.close()


def open_sessions(limit=20):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM class_session WHERE Status='open' ORDER BY Started DESC LIMIT %s", (limit,))
        return cur.fetchall()
    finally:
        conn.close()


def expected_students(session):
    """Students who should attend this session: (id, roll, name, dep, email)."""
    clauses, params = [], []
    for column in ("Dep", "Course", "Division"):
        if session.get(column):
            clauses.append(f"{column}=%s")       # column names come from this fixed list
            params.append(session[column])
    where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(f"SELECT Student_id, Roll, Name, Dep, Email FROM student {where} "
                    "ORDER BY CAST(Student_id AS UNSIGNED)", tuple(params))
        return cur.fetchall()
    finally:
        conn.close()


def marked_ids(session_id):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT Student_id FROM attendance WHERE Session_id=%s", (session_id,))
        return {r[0] for r in cur.fetchall()}
    finally:
        conn.close()


def mark(conn, session, student, status, method="auto", score=None, reason=None, by=None, when=None):
    """Record one student for a session. `student` = (id, roll, name, dep).
    Returns True the first time; a second call for the same student and session
    changes nothing."""
    when = when or datetime.now()
    cur = conn.cursor()
    cur.execute(
        "INSERT IGNORE INTO attendance (Student_id, Roll, Name, Dep, Att_date, Att_time, Status, "
        "Session_id, Subject, Method, Reason, Score, Marked_by) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (str(student[0]), student[1], student[2], student[3], when.strftime("%Y-%m-%d"),
         when.strftime("%H:%M:%S"), status, session["id"], session["Subject"], method,
         reason, score, by))
    conn.commit()
    created = cur.rowcount == 1
    cur.close()
    return created


def finalize_session(session_id, by):
    """Close the session and mark everyone who did not show up as Absent.
    Returns the number of students marked absent."""
    session = get_session(session_id)
    if not session:
        return 0
    roster = expected_students(session)
    conn = get_connection()
    try:
        done = marked_ids(session_id)
        absent = 0
        for sid, roll, name, dep, _email in roster:
            if sid not in done and mark(conn, session, (sid, roll, name, dep), "Absent",
                                        method="auto", by=by):
                absent += 1
        cur = conn.cursor()
        cur.execute("UPDATE class_session SET Status='closed', Ended=%s WHERE id=%s",
                    (datetime.now(), session_id))
        conn.commit()
        audit(by, "session_end", f"#{session_id}: {absent} absent", conn)
        return absent
    finally:
        conn.close()


def set_status(attendance_id, status, reason, by):
    """Manual correction of one record. A reason is mandatory and the change is logged."""
    if not (reason or "").strip():
        raise ValueError("A reason is required for a manual change.")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT Student_id, Status FROM attendance WHERE id=%s", (attendance_id,))
        row = cur.fetchone()
        if not row:
            raise ValueError("Record not found.")
        cur.execute("UPDATE attendance SET Status=%s, Method='manual', Reason=%s, Marked_by=%s WHERE id=%s",
                    (status, reason.strip()[:200], by, attendance_id))
        conn.commit()
        audit(by, "attendance_edit", f"#{attendance_id} student {row[0]}: {row[1]} -> {status} ({reason.strip()[:120]})", conn)
    finally:
        conn.close()
