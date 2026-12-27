import csv
import io
import zipfile
from datetime import datetime

import numpy as np
import pytest

import backup
import config
import repo
import schema


def add_student(sid, name, dep="Computer", email=""):
    conn = config.get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO student (Dep, Student_id, Name, Roll, Email) VALUES (%s,%s,%s,%s,%s)",
                (dep, str(sid), name, str(sid), email))
    conn.commit()
    conn.close()


def test_migrate_is_repeatable(database):
    schema.migrate()
    schema.migrate()


def test_old_daily_table_is_upgraded_without_losing_rows(database):
    conn = config.get_connection()
    cur = conn.cursor()
    cur.execute("DROP TABLE attendance")
    cur.execute("""CREATE TABLE attendance (id INT AUTO_INCREMENT PRIMARY KEY, Student_id VARCHAR(20) NOT NULL,
        Roll VARCHAR(20), Name VARCHAR(100), Dep VARCHAR(50), Att_date DATE NOT NULL, Att_time TIME NOT NULL,
        Status VARCHAR(10) NOT NULL DEFAULT 'Present', UNIQUE KEY uq_student_day (Student_id, Att_date))""")
    cur.execute("INSERT INTO attendance (Student_id, Name, Att_date, Att_time) VALUES ('7','Old','2026-01-01','09:00:00')")
    conn.commit()
    schema.migrate()
    cur.execute("SELECT Student_id, Method, Session_id FROM attendance")
    assert cur.fetchall() == [("7", "auto", None)]
    assert not schema._has_index(cur, "attendance", "uq_student_day")
    assert schema._has_index(cur, "attendance", "uq_student_session")
    conn.close()


def test_session_flow_present_late_absent(clean):
    for sid, name in ((1, "Asha"), (2, "Ben"), (3, "Chen")):
        add_student(sid, name)
    session_id = repo.create_session("Maths", "Computer", None, None, 10, "teacher1")
    session = repo.get_session(session_id)
    assert [r[0] for r in repo.expected_students(session)] == ["1", "2", "3"]

    conn = config.get_connection()
    assert repo.mark(conn, session, ("1", "1", "Asha", "Computer"), "Present", score=0.9, by="teacher1") is True
    assert repo.mark(conn, session, ("1", "1", "Asha", "Computer"), "Late") is False      # no duplicate
    assert repo.mark(conn, session, ("2", "2", "Ben", "Computer"), "Late") is True
    conn.close()
    assert repo.marked_ids(session_id) == {"1", "2"}

    assert repo.finalize_session(session_id, "teacher1") == 1       # Chen
    assert repo.get_session(session_id)["Status"] == "closed"
    conn = config.get_connection()
    cur = conn.cursor()
    cur.execute("SELECT Student_id, Status FROM attendance WHERE Session_id=%s ORDER BY Student_id", (session_id,))
    assert cur.fetchall() == [("1", "Present"), ("2", "Late"), ("3", "Absent")]
    conn.close()
    assert repo.open_sessions() == []


def test_session_only_expects_matching_department(clean):
    add_student(1, "Asha", "Computer")
    add_student(2, "Ben", "Civil")
    session = repo.get_session(repo.create_session("CAD", "Civil", None, None, 10, "t"))
    assert [r[0] for r in repo.expected_students(session)] == ["2"]


def test_manual_change_needs_a_reason_and_is_audited(clean):
    add_student(1, "Asha")
    session = repo.get_session(repo.create_session("Maths", None, None, None, 10, "t"))
    conn = config.get_connection()
    repo.mark(conn, session, ("1", "1", "Asha", "Computer"), "Absent")
    cur = conn.cursor()
    cur.execute("SELECT id FROM attendance")
    attendance_id = cur.fetchone()[0]
    with pytest.raises(ValueError):
        repo.set_status(attendance_id, "Present", "  ", "t")
    repo.set_status(attendance_id, "Excused", "Doctor's note", "t")
    conn.close()
    fresh = config.get_connection()            # a new connection sees the committed change
    try:
        cur = fresh.cursor()
        cur.execute("SELECT Status, Method, Reason FROM attendance WHERE id=%s", (attendance_id,))
        assert cur.fetchone() == ("Excused", "manual", "Doctor's note")
        cur.execute("SELECT Action FROM audit_log WHERE Action='attendance_edit'")
        assert cur.fetchone() is not None
    finally:
        fresh.close()


def test_face_templates_round_trip_and_replace(clean):
    vec = np.arange(128, dtype=np.float32) / 100
    repo.save_templates("5", [vec, vec * 2])
    loaded = repo.load_templates()
    assert loaded["5"].shape == (2, 128) and np.allclose(loaded["5"][0], vec)
    repo.save_templates("5", [vec])
    assert repo.load_templates()["5"].shape == (1, 128)
    assert repo.delete_templates("5") == 1
    assert repo.load_templates() == {}


def test_backup_has_records_but_no_password_hashes(clean, tmp_path, monkeypatch):
    import auth
    auth.create_user("boss", "Passw0rd1", "admin")
    add_student(1, "Asha")
    monkeypatch.setattr(backup, "BACKUP_DIR", str(tmp_path))
    path = backup.run_backup()
    with zipfile.ZipFile(path) as archive:
        assert {"student.csv", "attendance.csv", "users.csv"} <= set(archive.namelist())
        users = list(csv.reader(io.StringIO(archive.read("users.csv").decode("utf-8"))))
        assert "Pw_hash" not in users[0] and "boss" in users[1]
        assert "Asha" in archive.read("student.csv").decode("utf-8")
    assert backup.backup_exists_today()


def test_backup_keeps_only_the_newest(clean, tmp_path, monkeypatch):
    monkeypatch.setattr(backup, "BACKUP_DIR", str(tmp_path))
    for n in range(4):
        (tmp_path / f"backup_2020010{n}_000000.zip").write_bytes(b"x")
    backup.run_backup(keep=2)
    assert len(backup.list_backups()) == 2
