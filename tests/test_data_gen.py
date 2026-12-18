"""Automated tests for synthetic recruitment data."""

import json
from datetime import datetime

import pytest

from src.matcher.data_gen import generate_dataset, save_jsonl


@pytest.fixture(scope="module")
def dataset():
    return generate_dataset(seed=42)


def test_reproducibility():
    run1 = generate_dataset(seed=42)
    run2 = generate_dataset(seed=42)

    assert run1 == run2


def test_different_seeds():
    assert generate_dataset(seed=42) != generate_dataset(seed=99)


def test_record_counts(dataset):
    assert len(dataset["candidates"]) == 300
    assert len(dataset["jobs"]) == 60
    assert len(dataset["applications"]) == 1200


def test_unique_candidate_ids(dataset):
    ids = [c["candidate_id"] for c in dataset["candidates"]]

    assert len(ids) == len(set(ids))


def test_unique_job_ids(dataset):
    ids = [j["job_id"] for j in dataset["jobs"]]

    assert len(ids) == len(set(ids))


def test_candidate_schema(dataset):
    required = {
        "candidate_id", "city", "years_exp",
        "raw_skills", "resume_text"
    }

    for candidate in dataset["candidates"]:
        assert required.issubset(candidate)
        assert candidate["years_exp"] >= 0
        assert candidate["raw_skills"]
        assert candidate["resume_text"].strip()


def test_job_schema(dataset):
    required = {
        "job_id", "title", "required_skills",
        "preferred_skills", "created_at"
    }

    for job in dataset["jobs"]:
        assert required.issubset(job)
        assert job["required_skills"]
        assert job["preferred_skills"]

        assert set(job["required_skills"]).isdisjoint(
            job["preferred_skills"]
        )


def test_application_integrity(dataset):
    candidate_ids = {
        c["candidate_id"] for c in dataset["candidates"]
    }

    job_ids = {
        j["job_id"] for j in dataset["jobs"]
    }

    pairs = set()

    for application in dataset["applications"]:
        assert application["candidate_id"] in candidate_ids
        assert application["job_id"] in job_ids
        assert application["shortlisted"] in (0, 1)

        pair = (
            application["candidate_id"],
            application["job_id"]
        )

        assert pair not in pairs
        pairs.add(pair)


def test_application_dates(dataset):
    jobs = {
        job["job_id"]: datetime.fromisoformat(job["created_at"])
        for job in dataset["jobs"]
    }

    months = set()

    for application in dataset["applications"]:
        applied = datetime.fromisoformat(
            application["applied_at"]
        )

        assert applied >= jobs[application["job_id"]]
        assert datetime(2026, 1, 1) <= applied < datetime(2026, 7, 1)

        months.add(applied.month)

    assert months == {1, 2, 3, 4, 5, 6}


def test_experience_diversity(dataset):
    candidates = dataset["candidates"]

    assert any(c["years_exp"] == 0 for c in candidates)
    assert any(c["years_exp"] >= 5 for c in candidates)
    assert any(len(c["raw_skills"]) <= 2 for c in candidates)


def test_skill_variations(dataset):
    skills = {
        skill
        for candidate in dataset["candidates"]
        for skill in candidate["raw_skills"]
    }

    assert "Python" in skills
    assert "Node.js" in skills
    assert "NodeJS" in skills
    assert any(skill != skill.strip() for skill in skills)


def test_shortlist_diversity(dataset):
    outcomes = {
        app["shortlisted"]
        for app in dataset["applications"]
    }

    assert outcomes == {0, 1}


def test_byte_identical_output(tmp_path):
    run1 = generate_dataset(seed=42)
    run2 = generate_dataset(seed=42)

    for name in run1:
        file1 = tmp_path / f"{name}_1.jsonl"
        file2 = tmp_path / f"{name}_2.jsonl"

        save_jsonl(run1[name], file1)
        save_jsonl(run2[name], file2)

        assert file1.read_bytes() == file2.read_bytes()

        records = [
            json.loads(line)
            for line in file1.read_text(encoding="utf-8").splitlines()
        ]

        assert records == run1[name]