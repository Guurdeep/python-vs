"""Backups: a zip of CSV files with the student, attendance, session and audit
records. Password hashes and face templates are deliberately NOT included
(templates can be rebuilt from the saved photos)."""
import csv
import glob
import io
import os
import zipfile
from datetime import datetime

from config import BACKUP_DIR, get_connection

TABLES = {
    "student": None,
    "attendance": None,
    "class_session": None,
    "audit_log": None,
    "users": ("id", "Username", "Full_name", "Role", "Active", "Created"),
}


def run_backup(keep=14):
    """Write a new backup zip and keep only the newest `keep`. Returns its path."""
    os.makedirs(BACKUP_DIR, exist_ok=True)
    path = os.path.join(BACKUP_DIR, datetime.now().strftime("backup_%Y%m%d_%H%M%S.zip"))
    conn = get_connection()
    try:
        cur = conn.cursor()
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
            for table, columns in TABLES.items():          # names come from the fixed list above
                cur.execute(f"SELECT {', '.join(columns) if columns else '*'} FROM {table}")
                header = [d[0] for d in cur.description]
                buffer = io.StringIO()
                writer = csv.writer(buffer)
                writer.writerow(header)
                writer.writerows(cur.fetchall())
                archive.writestr(f"{table}.csv", buffer.getvalue())
    finally:
        conn.close()
    for old in sorted(glob.glob(os.path.join(BACKUP_DIR, "backup_*.zip")))[:-keep]:
        os.remove(old)
    return path


def backup_exists_today():
    stamp = datetime.now().strftime("backup_%Y%m%d_")
    return bool(glob.glob(os.path.join(BACKUP_DIR, stamp + "*.zip")))


def maybe_daily_backup():
    """Make one backup per day, the first time the app is opened."""
    if not backup_exists_today():
        return run_backup()
    return None


def list_backups():
    return sorted(glob.glob(os.path.join(BACKUP_DIR, "backup_*.zip")), reverse=True)
