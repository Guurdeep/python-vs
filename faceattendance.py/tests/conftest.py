import os
import sys

# Tests never touch the real database: they use a throwaway one that ends in "_test".
os.environ["FA_DB_NAME"] = "face_recognizer_test"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

import config

TEST_DB = "face_recognizer_test"


def _server_connection():
    import mysql.connector
    return mysql.connector.connect(
        host=os.environ.get("FA_DB_HOST", "localhost"), user=os.environ.get("FA_DB_USER", "root"),
        password=os.environ.get("FA_DB_PASSWORD", ""))


@pytest.fixture(scope="session")
def database():
    """A fresh, empty test database for the whole run (dropped afterwards)."""
    assert config.get_connection.__module__ == "config" and TEST_DB.endswith("_test")
    try:
        server = _server_connection()
    except Exception as exc:
        pytest.skip(f"MySQL not reachable: {exc}")
    cur = server.cursor()
    cur.execute(f"DROP DATABASE IF EXISTS {TEST_DB}")
    cur.execute(f"CREATE DATABASE {TEST_DB}")
    server.commit()
    import schema
    schema.migrate()
    yield TEST_DB
    # a leaked connection would hold a lock and make DROP DATABASE wait forever
    cur.execute("SET SESSION lock_wait_timeout=15")
    cur.execute("SELECT ID FROM information_schema.PROCESSLIST WHERE DB=%s AND ID<>CONNECTION_ID()", (TEST_DB,))
    for (connection_id,) in cur.fetchall():
        cur.execute(f"KILL {int(connection_id)}")
    cur.execute(f"DROP DATABASE IF EXISTS {TEST_DB}")
    server.commit()
    server.close()


@pytest.fixture()
def clean(database):
    """Empty every table before a test that needs the database."""
    conn = config.get_connection()
    cur = conn.cursor()
    for table in ("attendance", "class_session", "face_template", "audit_log", "users", "student"):
        cur.execute(f"DELETE FROM {table}")
    conn.commit()
    conn.close()
    yield
