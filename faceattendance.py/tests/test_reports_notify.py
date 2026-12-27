import os

import pytest

import config
import notify
import reports


def test_excel_export(tmp_path):
    from openpyxl import load_workbook
    path = tmp_path / "r.xlsx"
    reports.export_xlsx(str(path), {"Per student": (("ID", "Name"), [("1", "Asha")]), "Days": (("Day",), [("1 Jan",)])})
    book = load_workbook(path)
    assert book.sheetnames == ["Per student", "Days"]
    assert [c.value for c in book["Per student"][2]] == ["1", "Asha"]


def test_pdf_export(tmp_path):
    path = tmp_path / "r.pdf"
    reports.export_pdf(str(path), "Attendance report", ("ID", "Name"), [("1", "Asha")], "January")
    assert path.read_bytes().startswith(b"%PDF")


def test_absence_message_contents():
    msg = notify.build_absence_message("school@example.org", "asha@example.org", "Asha", "Maths", "2026-01-05")
    assert msg["To"] == "asha@example.org" and "Maths" in msg["Subject"]
    assert "Asha" in msg.get_content() and "2026-01-05" in msg.get_content()


def test_email_address_check():
    assert notify.valid_email("a@b.co")
    assert not notify.valid_email("not-an-email")
    assert not notify.valid_email("")


def test_smtp_not_configured_by_default(monkeypatch):
    monkeypatch.delenv("FA_SMTP_HOST", raising=False)
    assert not notify.smtp_configured()


def test_absentees_only_those_with_valid_email(clean):
    conn = config.get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO student (Student_id, Name, Email) VALUES ('1','Asha','asha@example.org'),"
                "('2','Ben','broken'),('3','Chen','chen@example.org')")
    cur.execute("INSERT INTO attendance (Student_id, Name, Att_date, Att_time, Status, Subject) VALUES "
                "('1','Asha','2026-01-05','09:00:00','Absent','Maths'),"
                "('2','Ben','2026-01-05','09:00:00','Absent','Maths'),"
                "('3','Chen','2026-01-05','09:00:00','Present','Maths')")
    conn.commit()
    conn.close()
    assert [r[1] for r in notify.absentees("2026-01-05")] == ["Asha"]


def test_send_messages_uses_smtp_and_reports_failures(monkeypatch):
    sent = []

    class FakeSMTP:
        def __init__(self, host, port, timeout=0):
            pass
        def __enter__(self):
            return self
        def __exit__(self, *a):
            return False
        def starttls(self, context=None):
            sent.append("tls")
        def login(self, user, password):
            sent.append("login")
        def send_message(self, msg):
            if msg["To"] == "bad@example.org":
                raise RuntimeError("rejected")
            sent.append(msg["To"])

    monkeypatch.setattr(notify.smtplib, "SMTP", FakeSMTP)
    monkeypatch.setenv("FA_SMTP_HOST", "smtp.example.org")
    monkeypatch.setenv("FA_SMTP_USER", "u")
    monkeypatch.setenv("FA_SMTP_PASSWORD", "p")
    msgs = [notify.build_absence_message("s@example.org", to, "N", "Maths", "2026-01-05")
            for to in ("ok@example.org", "bad@example.org")]
    count, failed = notify.send_messages(msgs)
    assert count == 1 and failed == [("bad@example.org", "rejected")]
    assert sent[:2] == ["tls", "login"] and "ok@example.org" in sent


def test_engine_models_load_when_present():
    from engine import MODEL_FILES
    if not all(os.path.isfile(os.path.join(config.MODELS_DIR, n)) for n in MODEL_FILES):
        pytest.skip("face models not downloaded (run download_models.py)")
    import numpy as np
    from engine import FaceEngine
    engine = FaceEngine()
    assert engine.detect(np.zeros((480, 640, 3), dtype=np.uint8)) == []
