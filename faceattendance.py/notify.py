"""Absence e-mails. Nothing is sent unless SMTP is configured in .env AND a
person confirms in the Attendance screen."""
import os
import re
import smtplib
import ssl
from email.message import EmailMessage

from config import get_connection

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def smtp_configured():
    return bool(os.environ.get("FA_SMTP_HOST") and os.environ.get("FA_SMTP_FROM"))


def valid_email(address):
    return bool(address and EMAIL_RE.match(address.strip()))


def build_absence_message(sender, to, student_name, subject, date_text):
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = to
    msg["Subject"] = f"Absence notice: {subject} on {date_text}"
    msg.set_content(
        f"Dear {student_name},\n\n"
        f"You were marked absent for {subject} on {date_text}.\n"
        "If this is a mistake, please contact your teacher.\n\n"
        "This message was sent by the attendance system.")
    return msg


def absentees(date_text, subject=None):
    """Absent students with a valid e-mail address: (student_id, name, email, subject)."""
    sql = ("SELECT a.Student_id, a.Name, s.Email, a.Subject FROM attendance a "
           "JOIN student s ON s.Student_id = a.Student_id "
           "WHERE a.Att_date=%s AND a.Status='Absent'")
    params = [date_text]
    if subject:
        sql += " AND a.Subject=%s"
        params.append(subject)
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, tuple(params))
        return [r for r in cur.fetchall() if valid_email(r[2])]
    finally:
        conn.close()


def send_messages(messages):
    """Send all messages over one connection. Returns (sent, [(address, error)])."""
    host = os.environ["FA_SMTP_HOST"]
    port = int(os.environ.get("FA_SMTP_PORT", "587"))
    user = os.environ.get("FA_SMTP_USER", "")
    password = os.environ.get("FA_SMTP_PASSWORD", "")
    context = ssl.create_default_context()
    sent, failed = 0, []
    smtp = smtplib.SMTP_SSL(host, port, context=context, timeout=30) if port == 465 \
        else smtplib.SMTP(host, port, timeout=30)
    with smtp:
        if port != 465 and os.environ.get("FA_SMTP_TLS", "1") != "0":
            smtp.starttls(context=context)
        if user:
            smtp.login(user, password)
        for msg in messages:
            try:
                smtp.send_message(msg)
                sent += 1
            except Exception as exc:
                failed.append((msg["To"], str(exc)))
    return sent, failed
