# Smart Resume-to-Job Matching Assistant

A Python-based recruitment matching project designed to evaluate
candidate suitability against job requirements using structured
skills, experience and application outcomes.

The current implementation establishes a reproducible synthetic
data pipeline for future skill normalization, candidate ranking
and matching evaluation.

## Features

- Deterministic synthetic data generation using a fixed random seed.
- Realistic candidate profiles with varied experience levels.
- Job postings with required and preferred skills.
- Simulated application and shortlisting outcomes.
- Six months of application timestamps.
- Automated data integrity and reproducibility testing.
- Local execution without paid APIs or external credentials.

## Dataset Overview

| Dataset | Records | Description |
|---------|--------:|-------------|
| Candidates | 300 | Synthetic resumes and professional skills |
| Jobs | 60 | Job postings and skill requirements |
| Applications | 1,200 | Application and shortlisting outcomes |
| Total | 1,560 | Synthetic recruitment records |

## Project Structure

```text
resume-matcher-ai/
├── src/
│   └── matcher/
│       ├── __init__.py
│       ├── data_gen.py
│       ├── taxonomy/
│       ├── ranking/
│       ├── safety/
│       └── api/
├── tests/
│   └── test_data_gen.py
├── data/
│   └── synthetic/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Local Setup

### Prerequisites

- Python 3.11 (tested with 3.11.9)
- Git
- pip

Run the following commands from the cloned repository root
using Windows PowerShell.

### Step 1 — Create a virtual environment

```powershell
python -m venv .venv
```

### Step 2 — Install pinned dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Step 3 — Generate the datasets

```powershell
.\.venv\Scripts\python.exe src\matcher\data_gen.py
```

## Expected Output

```text
Random seed: 42
Candidates: 300 records
Jobs: 60 records
Applications: 1200 records
Total records: 1560
Output directory: data/synthetic/
Dataset generation completed successfully.
```

## Generated Files

| File | Contents |
|------|----------|
| candidates.jsonl | Candidate profiles |
| jobs.jsonl | Job requirements |
| applications.jsonl | Application outcomes |

Each JSONL file contains one JSON object per line.

## Data Schema

### Candidates

- candidate_id
- city
- years_exp
- raw_skills
- resume_text

### Jobs

- job_id
- title
- required_skills
- preferred_skills
- created_at

### Applications

- candidate_id
- job_id
- applied_at
- shortlisted (0 or 1)

## Reproducibility

The generator uses a dedicated random number generator with
a default seed of 42.

Reproducibility is supported through:

- Fixed random seed.
- Fixed timestamp boundaries.
- Deterministic JSON key ordering.
- Explicit UTF-8 encoding.
- Consistent newline formatting.
- Pinned dependency versions.

Automated tests compare independently generated datasets and
verify byte-identical serialized output for the same seed.

## Testing

Run the complete test suite from the repository root.

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

### Verified Local Test Results

```text
21 passed in 2.39s
```

Execution time may vary across machines.

The test suite covers:

- Same-seed reproducibility.
- Different-seed variation.
- Dataset record counts.
- Unique candidate and job identifiers.
- Required schema fields.
- Application referential integrity.
- Duplicate application prevention.
- Six-month timestamp coverage.
- Experience diversity.
- Skill aliases and formatting variations.
- Shortlisting outcome diversity.
- Byte-identical JSONL exports.

## Synthetic Data Design

Candidate profiles include fresh graduates and experienced
professionals across six technical roles.

Skill variations intentionally include inconsistent capitalization,
whitespace and aliases to represent realistic data quality issues.

Application outcomes are simulated using a weighted skill
compatibility score.

| Component | Weight |
|-----------|-------:|
| Required skills | 80% |
| Preferred skills | 20% |

The shortlist probability is calculated using:

```text
P(shortlisted) = 0.05 + 0.90 × match_score
```

These weights are simulation assumptions. The generated outcomes
are synthetic labels and have not been validated against real
recruitment decisions.

## Privacy and Security

- All recruitment records are synthetic.
- No real candidate resumes are used.
- No external API keys are required.
- Local environment files are excluded from version control.
- Generation runs locally on a standard CPU.

## Development Roadmap

- [x] Repository initialization
- [x] Synthetic data generation
- [x] Automated reproducibility testing
- [ ] Skill normalization
- [ ] Candidate ranking
- [ ] Matching evaluation
- [ ] Fairness and safety checks
- [ ] API integration
## Skill Supply and Job Demand Analysis

This module analyzes the relationship between available
candidate skills and active job requirements using SQLite.

### Implementation

The SQL query calculates the number of distinct verified
candidates and active job postings associated with each skill.

- Prevents duplicate counts caused by many-to-many joins.
- Preserves skills with zero matching candidates or jobs.
- Excludes unverified candidates and inactive job postings.
- Ensures deterministic ordering by demand and skill name.

### Module Files

| File | Purpose |
|------|---------|
| sql/skill_supply_demand.sql | Skill supply and demand query |
| tests/test_skill_supply_demand.py | Automated SQL validation |

### Example Output

The following results use the local synthetic test database.

| Skill | Verified Candidates | Active Jobs |
|-------|--------------------:|------------:|
| Python | 2 | 3 |
| Docker | 1 | 1 |
| Go | 0 | 1 |
| Rust | 0 | 0 |
| SQL | 1 | 0 |

### Run SQL Tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_skill_supply_demand.py -v
```

### Verification Results

| Test Suite | Passed |
|------------|-------:|
| Synthetic Data Generation | 13 |
| SQL Skill Supply and Demand | 8 |
| Total | 21 |

All 21 automated tests passed locally in 2.39 seconds.

### Engineering Rationale

Using COUNT(DISTINCT ...) prevents inflated counts when
multiple candidates and jobs share the same skill.

Applying verification and activity filters inside LEFT JOIN
conditions preserves skills with no qualifying matches.

These aggregates provide a foundation for future
demand-aware skill weighting and recommendation features.
## Author

Aliya Nasir