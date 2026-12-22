"""Automated tests for resume parsing and skill normalization."""

import pytest

from src.matcher.taxonomy.normalizer import (
    extract_skills,
    load_taxonomy,
)


def test_minimum_canonical_skills():
    taxonomy = load_taxonomy()
    assert len(taxonomy) >= 60


def test_minimum_alias_count():
    taxonomy = load_taxonomy()

    aliases = {
        alias.casefold().strip()
        for variants in taxonomy.values()
        for alias in variants
    }

    assert len(aliases) >= 80


def test_no_duplicate_aliases():
    taxonomy = load_taxonomy()

    aliases = [
        " ".join(alias.casefold().split())
        for variants in taxonomy.values()
        for alias in variants
    ]

    assert len(aliases) == len(set(aliases))


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Python", ["python"]),
        ("PYTHON3", ["python"]),
        ("Python 3", ["python"]),
        ("Node.js", ["nodejs"]),
        ("NodeJS", ["nodejs"]),
        ("Node JS", ["nodejs"]),
        ("Vue 3", ["vue"]),
        ("Vue.js", ["vue"]),
        ("ReactJS", ["react"]),
        ("React.js", ["react"]),
        ("sklearn", ["scikit-learn"]),
        ("Scikit Learn", ["scikit-learn"]),
        ("C++", ["cpp"]),
        ("C#", ["csharp"]),
        (".NET", ["dotnet"]),
        (".NET Core", ["dotnet"]),
        ("Golang", ["go"]),
        ("R", ["r"]),
        ("AI", ["ai"]),
        ("Postgres", ["postgresql"]),
        ("K8s", ["kubernetes"]),
        ("AWS", ["aws"]),
        ("PowerBI", ["power-bi"]),
        ("FastAPI", ["fastapi"]),
        ("SQL", ["sql"]),
    ],
)
def test_skill_aliases(text, expected):
    result = extract_skills(text)

    assert result["canonical_skills"] == expected


def test_empty_input():
    assert extract_skills("") == {
        "canonical_skills": [],
        "matched_aliases": [],
    }


def test_whitespace_input():
    result = extract_skills("   \n\t  ")

    assert result["canonical_skills"] == []
    assert result["matched_aliases"] == []


def test_duplicate_skills():
    result = extract_skills(
        "Python, python, PYTHON3, Python"
    )

    assert result["canonical_skills"] == ["python"]


def test_duplicate_raw_aliases():
    result = extract_skills("Docker Docker Docker")

    assert result["matched_aliases"] == ["Docker"]


def test_case_insensitive_matching():
    result = extract_skills(
        "pYtHoN, DoCkEr, NoDeJs"
    )

    assert result["canonical_skills"] == [
        "docker",
        "nodejs",
        "python",
    ]


def test_google_false_positive():
    result = extract_skills(
        "Google Sheets and good leadership"
    )

    assert "go" not in result["canonical_skills"]
    assert result["canonical_skills"] == ["google-sheets"]


def test_react_false_positive():
    result = extract_skills("React Developer")

    assert "r" not in result["canonical_skills"]
    assert result["canonical_skills"] == ["react"]


def test_ai_false_positive():
    result = extract_skills(
        "Excellent communication and attention to detail"
    )

    assert "ai" not in result["canonical_skills"]


def test_c_false_positive():
    result = extract_skills("C++ and C#")

    assert "c" not in result["canonical_skills"]
    assert result["canonical_skills"] == [
        "cpp",
        "csharp",
    ]


def test_java_javascript_separation():
    result = extract_skills("JavaScript Developer")

    assert result["canonical_skills"] == ["javascript"]


def test_punctuation_skills():
    result = extract_skills(
        "C++, C#, .NET, Node.js"
    )

    assert result["canonical_skills"] == [
        "cpp",
        "csharp",
        "dotnet",
        "nodejs",
    ]


def test_sentence_ending():
    result = extract_skills(
        "I develop applications using Python."
    )

    assert result["canonical_skills"] == ["python"]


def test_multiple_whitespace():
    result = extract_skills(
        "Machine   Learning and Power   BI"
    )

    assert result["canonical_skills"] == [
        "machine-learning",
        "power-bi",
    ]


def test_unknown_skills():
    result = extract_skills(
        "Excellent teamwork and leadership abilities"
    )

    assert result["canonical_skills"] == []


def test_sorted_output():
    result = extract_skills(
        "SQL, Python, Docker, AWS"
    )

    skills = result["canonical_skills"]

    assert skills == sorted(set(skills))


def test_original_alias_preservation():
    result = extract_skills(
        "PYTHON3 and NodeJS"
    )

    assert result["matched_aliases"] == [
        "PYTHON3",
        "NodeJS",
    ]


def test_invalid_input():
    with pytest.raises(TypeError):
        extract_skills(None)


def test_numeric_input():
    with pytest.raises(TypeError):
        extract_skills(123)


def test_repeated_execution():
    text = "Python, Docker, FastAPI and PostgreSQL"

    assert extract_skills(text) == extract_skills(text)


def test_realistic_resume():
    resume = """
    Software developer experienced in Python,
    PYTHON3, NodeJS, Vue 3, C++, C#, .NET,
    sklearn and Docker.

    Experienced in Google Sheets with good
    leadership and communication skills.
    """

    result = extract_skills(resume)

    assert result["canonical_skills"] == [
        "cpp",
        "csharp",
        "docker",
        "dotnet",
        "google-sheets",
        "nodejs",
        "python",
        "scikit-learn",
        "vue",
    ]