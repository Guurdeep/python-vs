"""Users, roles and passwords. Passwords are never stored: only a salted
PBKDF2-SHA256 hash is kept."""
import hashlib
import hmac
import os
import re
import time

from config import get_connection

ITERATIONS = 390_000
ROLES = ("admin", "teacher")
MAX_FAILURES = 5
LOCK_SECONDS = 300
_failures = {}          # username -> list of failure times


class AuthError(Exception):
    pass


def hash_password(password):
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password, stored):
    try:
        algo, iterations, salt, digest = stored.split("$")
        if algo != "pbkdf2_sha256":
            return False
        candidate = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                                        bytes.fromhex(salt), int(iterations))
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(candidate.hex(), digest)


def password_problem(password):
    """Return a message if the password is too weak, else None."""
    if len(password) < 8:
        return "Password must be at least 8 characters."
    if password.isdigit() or password.isalpha():
        return "Use a mix of letters and numbers."
    return None


def username_problem(username):
    if not re.fullmatch(r"[A-Za-z0-9_.-]{3,30}", username or ""):
        return "Username must be 3-30 letters, numbers, dot, dash or underscore."
    return None


# ------------------------------------------------------------------- database
def user_count():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM users")
        return cur.fetchone()[0]
    finally:
        conn.close()


def create_user(username, password, role="teacher", full_name=""):
    problem = username_problem(username) or password_problem(password)
    if problem:
        raise AuthError(problem)
    if role not in ROLES:
        raise AuthError("Unknown role.")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("INSERT INTO users (Username, Pw_hash, Role, Full_name) VALUES (%s,%s,%s,%s)",
                    (username, hash_password(password), role, full_name.strip() or username))
        conn.commit()
    except Exception as exc:
        if "Duplicate" in str(exc):
            raise AuthError("That username already exists.")
        raise
    finally:
        conn.close()


def authenticate(username, password):
    """Return {'username','role','name'} or None. Raises AuthError when locked."""
    now = time.time()
    recent = [t for t in _failures.get(username, []) if now - t < LOCK_SECONDS]
    _failures[username] = recent
    if len(recent) >= MAX_FAILURES:
        raise AuthError("Too many wrong attempts. Try again in a few minutes.")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT Pw_hash, Role, Full_name, Active FROM users WHERE Username=%s", (username,))
        row = cur.fetchone()
    finally:
        conn.close()
    if row and row[3] and verify_password(password, row[0]):
        _failures.pop(username, None)
        return {"username": username, "role": row[1], "name": row[2] or username}
    _failures.setdefault(username, []).append(now)
    return None


def list_users():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT Username, Full_name, Role, Active FROM users ORDER BY Username")
        return cur.fetchall()
    finally:
        conn.close()


def set_active(username, active):
    conn = get_connection()
    try:
        cur = conn.cursor()
        if not active:   # never leave the system without an active admin
            cur.execute("SELECT Role FROM users WHERE Username=%s", (username,))
            row = cur.fetchone()
            cur.execute("SELECT COUNT(*) FROM users WHERE Role='admin' AND Active=1 AND Username<>%s", (username,))
            other_admins = cur.fetchone()[0]
            if row and row[0] == "admin" and other_admins == 0:
                raise AuthError("This is the only active administrator.")
        cur.execute("UPDATE users SET Active=%s WHERE Username=%s", (1 if active else 0, username))
        conn.commit()
    finally:
        conn.close()


def reset_password(username, new_password):
    problem = password_problem(new_password)
    if problem:
        raise AuthError(problem)
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE users SET Pw_hash=%s WHERE Username=%s", (hash_password(new_password), username))
        conn.commit()
        _failures.pop(username, None)
    finally:
        conn.close()


def change_password(username, old_password, new_password):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT Pw_hash FROM users WHERE Username=%s", (username,))
        row = cur.fetchone()
    finally:
        conn.close()
    if not row or not verify_password(old_password, row[0]):
        raise AuthError("Current password is wrong.")
    reset_password(username, new_password)
