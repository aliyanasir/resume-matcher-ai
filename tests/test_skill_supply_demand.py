"""Automated tests for skill supply and job demand queries."""

import sqlite3
from pathlib import Path

import pytest


SQL_FILE = (
    Path(__file__).resolve().parents[1]
    / "sql"
    / "skill_supply_demand.sql"
)


@pytest.fixture
def database():
    """Create an isolated SQLite database for testing."""

    connection = sqlite3.connect(":memory:")

    connection.executescript("""
        CREATE TABLE skills (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL
        );

        CREATE TABLE candidate_skills (
            candidate_id INTEGER,
            skill_id INTEGER,
            verified INTEGER
        );

        CREATE TABLE job_skills (
            job_id INTEGER,
            skill_id INTEGER,
            is_active INTEGER
        );

        INSERT INTO skills VALUES
            (1, 'Python'),
            (2, 'Docker'),
            (3, 'Rust'),
            (4, 'SQL'),
            (5, 'Go');

        INSERT INTO candidate_skills VALUES
            (101, 1, 1),
            (102, 1, 1),
            (101, 1, 1),
            (103, 1, 0),
            (104, 2, 1),
            (105, 4, 1),
            (106, 5, 0);

        INSERT INTO job_skills VALUES
            (201, 1, 1),
            (202, 1, 1),
            (203, 1, 1),
            (201, 1, 1),
            (204, 1, 0),
            (205, 2, 1),
            (206, 4, 0),
            (207, 5, 1);
    """)

    yield connection

    connection.close()


def execute_query(connection):
    """Execute the actual SQL query stored in the repository."""

    query = SQL_FILE.read_text(encoding="utf-8")

    return connection.execute(query).fetchall()


def test_all_skills_preserved(database):
    results = execute_query(database)

    assert len(results) == 5


def test_duplicate_count_prevention(database):
    results = execute_query(database)

    assert ("Python", 2, 3) in results


def test_unverified_candidates_excluded(database):
    results = execute_query(database)

    assert ("Go", 0, 1) in results


def test_inactive_jobs_excluded(database):
    results = execute_query(database)

    assert ("SQL", 1, 0) in results


def test_zero_match_preservation(database):
    results = execute_query(database)

    assert ("Rust", 0, 0) in results


def test_deterministic_ordering(database):
    results = execute_query(database)

    assert results == [
        ("Python", 2, 3),
        ("Docker", 1, 1),
        ("Go", 0, 1),
        ("Rust", 0, 0),
        ("SQL", 1, 0),
    ]


def test_output_column_names(database):
    query = SQL_FILE.read_text(encoding="utf-8")

    cursor = database.execute(query)

    columns = [
        column[0] for column in cursor.description
    ]

    assert columns == [
        "skill_name",
        "verified_candidates",
        "active_jobs",
    ]


def test_empty_database(database):
    database.execute("DELETE FROM candidate_skills")
    database.execute("DELETE FROM job_skills")
    database.execute("DELETE FROM skills")

    assert execute_query(database) == []