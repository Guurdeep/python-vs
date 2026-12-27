"""Database schema and safe, repeatable upgrades (migrations).

``migrate()`` can be run any number of times: it creates what is missing and
upgrades the older daily-attendance table without losing rows.
"""
from config import get_connection

STUDENT_TABLE = """CREATE TABLE IF NOT EXISTS student (
    Dep VARCHAR(50), Course VARCHAR(50), Year VARCHAR(50), Semester VARCHAR(50),
    Student_id VARCHAR(20) NOT NULL PRIMARY KEY, Name VARCHAR(100), Division VARCHAR(50),
    Roll VARCHAR(20), Gender VARCHAR(20), Dob VARCHAR(50), Email VARCHAR(100),
    Phone VARCHAR(20), Address VARCHAR(255), Teacher VARCHAR(100), PhotoSample VARCHAR(20)
)"""

STUDENT_EXTRA = [
    ("Consent", "TINYINT NOT NULL DEFAULT 0"),
    ("Consent_date", "DATE NULL"),
]

TABLES = [
    """CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        Username VARCHAR(50) NOT NULL UNIQUE,
        Pw_hash VARCHAR(255) NOT NULL,
        Role VARCHAR(10) NOT NULL DEFAULT 'teacher',
        Full_name VARCHAR(100),
        Active TINYINT NOT NULL DEFAULT 1,
        Created DATETIME DEFAULT CURRENT_TIMESTAMP
    )""",
    """CREATE TABLE IF NOT EXISTS face_template (
        id INT AUTO_INCREMENT PRIMARY KEY,
        Student_id VARCHAR(20) NOT NULL,
        Vec BLOB NOT NULL,
        Created DATETIME DEFAULT CURRENT_TIMESTAMP,
        KEY idx_template_student (Student_id)
    )""",
    """CREATE TABLE IF NOT EXISTS class_session (
        id INT AUTO_INCREMENT PRIMARY KEY,
        Subject VARCHAR(100) NOT NULL,
        Dep VARCHAR(50) NULL,
        Course VARCHAR(50) NULL,
        Division VARCHAR(50) NULL,
        Started DATETIME NOT NULL,
        Ended DATETIME NULL,
        Late_after_min INT NOT NULL DEFAULT 10,
        Created_by VARCHAR(50),
        Status VARCHAR(10) NOT NULL DEFAULT 'open'
    )""",
    """CREATE TABLE IF NOT EXISTS audit_log (
        id INT AUTO_INCREMENT PRIMARY KEY,
        At DATETIME NOT NULL,
        Username VARCHAR(50),
        Action VARCHAR(40) NOT NULL,
        Detail VARCHAR(500)
    )""",
    # base shape of the original daily table; the new columns are added below
    """CREATE TABLE IF NOT EXISTS attendance (
        id INT AUTO_INCREMENT PRIMARY KEY,
        Student_id VARCHAR(20) NOT NULL,
        Roll VARCHAR(20),
        Name VARCHAR(100),
        Dep VARCHAR(50),
        Att_date DATE NOT NULL,
        Att_time TIME NOT NULL,
        Status VARCHAR(10) NOT NULL DEFAULT 'Present'
    )""",
]

ATTENDANCE_EXTRA = [
    ("Session_id", "INT NULL"),
    ("Subject", "VARCHAR(100) NULL"),
    ("Method", "VARCHAR(10) NOT NULL DEFAULT 'auto'"),
    ("Reason", "VARCHAR(200) NULL"),
    ("Score", "FLOAT NULL"),
    ("Marked_by", "VARCHAR(50) NULL"),
]


def _has_column(cur, table, column):
    cur.execute("SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() "
                "AND TABLE_NAME=%s AND COLUMN_NAME=%s", (table, column))
    return len(cur.fetchall()) > 0


def _has_index(cur, table, index):
    cur.execute("SELECT 1 FROM information_schema.STATISTICS WHERE TABLE_SCHEMA=DATABASE() "
                "AND TABLE_NAME=%s AND INDEX_NAME=%s", (table, index))
    return len(cur.fetchall()) > 0


def migrate(conn=None):
    own = conn is None
    conn = conn or get_connection()
    try:
        cur = conn.cursor()
        cur.execute(STUDENT_TABLE)
        for sql in TABLES:
            cur.execute(sql)
        for column, ddl in STUDENT_EXTRA:
            if not _has_column(cur, "student", column):
                cur.execute(f"ALTER TABLE student ADD COLUMN {column} {ddl}")
        for column, ddl in ATTENDANCE_EXTRA:
            if not _has_column(cur, "attendance", column):
                cur.execute(f"ALTER TABLE attendance ADD COLUMN {column} {ddl}")
        # one row per student per class session (the old rule was one per day)
        if _has_index(cur, "attendance", "uq_student_day"):
            cur.execute("ALTER TABLE attendance DROP INDEX uq_student_day")
        if not _has_index(cur, "attendance", "uq_student_session"):
            cur.execute("ALTER TABLE attendance ADD UNIQUE KEY uq_student_session (Student_id, Session_id)")
        if not _has_index(cur, "attendance", "idx_att_date"):
            cur.execute("ALTER TABLE attendance ADD KEY idx_att_date (Att_date)")
        conn.commit()
    finally:
        if own:
            conn.close()
