"""Tests for database.py, using temporary databases only."""

import hashlib
import sqlite3
from contextlib import closing

import pytest

import database

# The same table definition database.py uses, so we can build a "legacy" file.
SCHEMA = """
    CREATE TABLE IF NOT EXISTS task_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task_name TEXT NOT NULL,
        engineering_team TEXT NOT NULL,
        ai_classification TEXT NOT NULL,
        scheduled_hour INTEGER NOT NULL,
        carbon_saved_pct REAL NOT NULL,
        timestamp TEXT NOT NULL
    )
"""


def sha256_of(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_legacy_db(path, row_count):
    """Create a database file in the old format with `row_count` rows."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as conn:
        conn.execute(SCHEMA)
        for i in range(row_count):
            conn.execute(
                "INSERT INTO task_logs (task_name, engineering_team, "
                "ai_classification, scheduled_hour, carbon_saved_pct, timestamp) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    f"legacy task {i}",
                    "Data Science Core",
                    "Delay-Tolerant" if i % 2 == 0 else "Mission-Critical",
                    i % 24,
                    float(i),
                    f"2026-07-22 10:{i:02d}:00",
                ),
            )
        conn.commit()


def read_all(path):
    """Read every row, oldest first, straight from the file."""
    with closing(sqlite3.connect(path)) as conn:
        return conn.execute(
            "SELECT id, task_name, engineering_team, ai_classification, "
            "scheduled_hour, carbon_saved_pct, timestamp "
            "FROM task_logs ORDER BY id"
        ).fetchall()


@pytest.fixture
def db_file(monkeypatch, tmp_path):
    """Point the app at a database path inside a temporary folder."""
    path = tmp_path / "db" / "test.db"
    monkeypatch.setenv("ECODUSK_DB_PATH", str(path))
    return path


def test_missing_folder_is_created(monkeypatch, tmp_path):
    path = tmp_path / "nested" / "deep" / "x.db"
    monkeypatch.setenv("ECODUSK_DB_PATH", str(path))
    assert not path.parent.exists()
    database.init_db()
    assert path.is_file()


def test_existing_records_are_preserved_by_init_db(db_file):
    make_legacy_db(db_file, 21)
    before = read_all(db_file)
    assert len(before) == 21
    database.init_db()
    assert read_all(db_file) == before


def test_existing_records_are_readable_through_the_app(db_file):
    make_legacy_db(db_file, 21)
    rows = database.get_all_logs()
    assert len(rows) == 21
    assert rows[0][0] == "legacy task 20"  # newest first
    assert all(len(row) == 6 for row in rows)


def test_new_record_goes_to_the_configured_database_only(db_file, tmp_path):
    make_legacy_db(db_file, 21)
    before = read_all(db_file)
    decoy = tmp_path / "decoy" / "decoy.db"
    make_legacy_db(decoy, 1)
    decoy_hash = sha256_of(decoy)

    database.log_task("new task", "QA Automation Testing", "Delay-Tolerant", 13, 12.5)

    after = read_all(db_file)
    assert len(after) == 22
    assert after[:21] == before  # the original 21 rows are unchanged
    assert after[21][1] == "new task"
    assert sha256_of(decoy) == decoy_hash  # no other database was touched


def test_running_init_db_twice_keeps_the_data(db_file):
    make_legacy_db(db_file, 3)
    database.init_db()
    database.init_db()
    assert len(read_all(db_file)) == 3


def test_fresh_database_starts_empty(db_file):
    database.init_db()
    assert database.get_all_logs() == []


def test_sql_text_in_a_task_name_is_stored_as_plain_text(db_file):
    database.init_db()
    evil = "x'); DROP TABLE task_logs; --"
    database.log_task(evil, "QA Automation Testing", "Delay-Tolerant", 13, 1.0)
    rows = database.get_all_logs()
    assert len(rows) == 1
    assert rows[0][0] == evil