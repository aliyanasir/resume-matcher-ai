"""Generate reproducible synthetic recruitment datasets."""

import json
import random
from datetime import datetime, timedelta
from pathlib import Path

DEFAULT_SEED = 42
CANDIDATE_COUNT = 300
JOB_COUNT = 60
APPLICATION_COUNT = 1200

CITIES = [
    "Multan", "Lahore", "Karachi", "Islamabad",
    "Rawalpindi", "Faisalabad", "Peshawar", "Quetta"
]

ROLE_SKILLS = {
    "Backend Developer": [
        "Python", "Django", "FastAPI", "SQL",
        "PostgreSQL", "Docker", "Git"
    ],
    "Frontend Developer": [
        "JavaScript", "React", "HTML", "CSS",
        "TypeScript", "Git", "Node.js"
    ],
    "Data Analyst": [
        "Python", "SQL", "Excel", "Power BI",
        "Pandas", "Tableau", "Statistics"
    ],
    "Machine Learning Engineer": [
        "Python", "Pandas", "NumPy", "Scikit-learn",
        "TensorFlow", "SQL", "PyTorch"
    ],
    "DevOps Engineer": [
        "Docker", "Linux", "AWS", "Kubernetes",
        "Git", "Terraform", "Python"
    ],
    "Full Stack Developer": [
        "JavaScript", "React", "Node.js", "SQL",
        "Python", "MongoDB", "Git"
    ]
}

SKILL_VARIANTS = {
    "Python": ["Python", "python ", "PYTHON", " python"],
    "JavaScript": ["JavaScript", "javascript", "JS"],
    "Node.js": ["Node.js", "NodeJS", "node.js"],
    "React": ["React", "ReactJS", "react"],
    "SQL": ["SQL", "sql", "Sql"],
    "Scikit-learn": ["Scikit-learn", "sklearn"],
    "PostgreSQL": ["PostgreSQL", "Postgres"],
    "Power BI": ["Power BI", "PowerBI"]
}


def generate_candidates(
    rng: random.Random,
    count: int = CANDIDATE_COUNT
) -> list[dict]:
    """Generate synthetic candidates with varied experience."""

    candidates = []

    for index in range(1, count + 1):
        role = rng.choice(list(ROLE_SKILLS))
        city = rng.choice(CITIES)

        years_exp = rng.choices(
            [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
            weights=[20, 15, 15, 12, 10, 8, 6, 5, 4, 3, 2],
            k=1
        )[0]

        if years_exp == 0:
            skill_count = rng.randint(1, 3)
        else:
            skill_count = rng.randint(3, 7)

        skills = rng.sample(ROLE_SKILLS[role], skill_count)

        raw_skills = [
            rng.choice(SKILL_VARIANTS.get(skill, [skill]))
            for skill in skills
        ]

        if years_exp == 0:
            resume_text = (
                f"Recent graduate seeking a {role} position. "
                f"Academic project experience with "
                f"{', '.join(skills)}."
            )
        else:
            experience = "year" if years_exp == 1 else "years"

            resume_text = (
                f"{role} with {years_exp} {experience} "
                f"of professional experience. "
                f"Technical skills include {', '.join(skills)}."
            )

        candidate = {
            "candidate_id": f"C{index:04d}",
            "city": city,
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": resume_text
        }

        candidates.append(candidate)

    return candidates


def generate_jobs(
    rng: random.Random,
    count: int = JOB_COUNT
) -> list[dict]:
    """Generate synthetic job postings with realistic skill requirements."""

    jobs = []
    roles = list(ROLE_SKILLS)

    start_date = datetime(2026, 1, 1, 9, 0, 0)

    for index in range(1, count + 1):
        role = roles[(index - 1) % len(roles)]

        available_skills = ROLE_SKILLS[role]

        required_count = rng.randint(2, 4)

        required_skills = rng.sample(
            available_skills,
            required_count
        )

        remaining_skills = [
            skill for skill in available_skills
            if skill not in required_skills
        ]

        preferred_skills = rng.sample(
            remaining_skills,
            rng.randint(1, 2)
        )

        day_offset = (
            0 if index == 1 else rng.randint(0, 150)
        )

        created_at = start_date + timedelta(
            days=day_offset,
            hours=rng.randint(0, 8),
            minutes=rng.randint(0, 59)
        )

        job = {
            "job_id": f"J{index:04d}",
            "title": role,
            "required_skills": required_skills,
            "preferred_skills": preferred_skills,
            "created_at": created_at.isoformat()
        }

        jobs.append(job)

    return jobs


def normalize_skill(skill: str) -> str:
    """Standardize skill aliases for synthetic outcome generation."""

    cleaned = skill.strip().lower()

    for canonical, variants in SKILL_VARIANTS.items():
        if cleaned in [v.strip().lower() for v in variants]:
            return canonical.lower()

    return cleaned


def generate_applications(
    rng: random.Random,
    candidates: list[dict],
    jobs: list[dict],
    count: int = APPLICATION_COUNT
) -> list[dict]:
    """Generate unique applications and simulated shortlist outcomes."""

    applications = []

    end_date = datetime(2026, 6, 30, 23, 59, 59)

    pairs = [
        (candidate, job)
        for candidate in candidates
        for job in jobs
    ]

    selected_pairs = rng.sample(pairs, count)

    for candidate, job in selected_pairs:

        candidate_skills = {
            normalize_skill(skill)
            for skill in candidate["raw_skills"]
        }

        required_skills = {
            normalize_skill(skill)
            for skill in job["required_skills"]
        }

        preferred_skills = {
            normalize_skill(skill)
            for skill in job["preferred_skills"]
        }

        required_match = (
            len(candidate_skills & required_skills)
            / len(required_skills)
        )

        preferred_match = (
            len(candidate_skills & preferred_skills)
            / len(preferred_skills)
        )

        match_score = (
            0.80 * required_match
            + 0.20 * preferred_match
        )

        shortlist_probability = 0.05 + 0.90 * match_score

        shortlisted = int(
            rng.random() < shortlist_probability
        )

        created_at = datetime.fromisoformat(
            job["created_at"]
        )

        available_seconds = int(
            (end_date - created_at).total_seconds()
        )

        applied_at = created_at + timedelta(
            seconds=rng.randint(1, available_seconds)
        )

        application = {
            "candidate_id": candidate["candidate_id"],
            "job_id": job["job_id"],
            "applied_at": applied_at.isoformat(),
            "shortlisted": shortlisted
        }

        applications.append(application)

    return applications


def generate_dataset(seed: int = DEFAULT_SEED) -> dict:
    """Generate a reproducible synthetic recruitment dataset."""

    rng = random.Random(seed)

    candidates = generate_candidates(rng)
    jobs = generate_jobs(rng)
    applications = generate_applications(
        rng, candidates, jobs
    )

    return {
        "candidates": candidates,
        "jobs": jobs,
        "applications": applications
    }


def save_jsonl(records: list[dict], filepath: Path) -> None:
    """Write records using deterministic JSONL formatting."""

    with filepath.open(
        "w",
        encoding="utf-8",
        newline="\n"
    ) as file:
        for record in records:
            line = json.dumps(
                record,
                ensure_ascii=False,
                sort_keys=True
            )
            file.write(line + "\n")



def main() -> None:
    """Generate and export all synthetic datasets."""

    project_root = Path(__file__).resolve().parents[2]
    output_dir = project_root / "data" / "synthetic"

    output_dir.mkdir(parents=True, exist_ok=True)

    dataset = generate_dataset(seed=DEFAULT_SEED)

    print("=" * 50)
    print("SMART RESUME-TO-JOB MATCHING ASSISTANT")
    print("Synthetic Dataset Generation")
    print("=" * 50)
    print(f"Random seed: {DEFAULT_SEED}")

    total_records = 0

    for name, records in dataset.items():
        filepath = output_dir / f"{name}.jsonl"

        save_jsonl(records, filepath)

        total_records += len(records)

        print(f"{name.capitalize()}: {len(records)} records")

    print("-" * 50)
    print(f"Total records: {total_records}")
    print("Output directory: data/synthetic/")
    print("Dataset generation completed successfully.")
    print("=" * 50)


if __name__ == "__main__":
    main()