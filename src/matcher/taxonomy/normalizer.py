"""Extract and normalize technical skills from resume text."""

import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


TAXONOMY_PATH = (
    Path(__file__).resolve().parents[3]
    / "data"
    / "taxonomy.json"
)


@dataclass(frozen=True)
class SkillMatch:
    """Represent a matched skill and its original alias."""

    canonical_skill: str
    matched_alias: str


@lru_cache(maxsize=1)
def load_taxonomy() -> dict[str, list[str]]:
    """Load and validate the external skill taxonomy."""

    with TAXONOMY_PATH.open(encoding="utf-8") as file:
        taxonomy = json.load(file)

    if not isinstance(taxonomy, dict) or not taxonomy:
        raise ValueError("Invalid skill taxonomy.")

    seen_aliases = set()

    for skill, aliases in taxonomy.items():
        if not skill.strip():
            raise ValueError("Empty canonical skill.")

        if not isinstance(aliases, list) or not aliases:
            raise ValueError(f"Invalid aliases for {skill}")

        for alias in aliases:
            if not isinstance(alias, str) or not alias.strip():
                raise ValueError(f"Invalid alias for {skill}")

            normalized = " ".join(alias.casefold().split())

            if normalized in seen_aliases:
                raise ValueError(f"Duplicate alias: {alias}")

            seen_aliases.add(normalized)

    return taxonomy


@lru_cache(maxsize=1)
def build_skill_pattern() -> tuple[re.Pattern, dict[str, str]]:
    """Compile boundary-safe patterns for all skill aliases."""

    taxonomy = load_taxonomy()
    alias_map = {}

    for canonical, aliases in taxonomy.items():
        for alias in aliases:
            normalized = " ".join(alias.casefold().split())
            alias_map[normalized] = canonical

    sorted_aliases = sorted(
        alias_map,
        key=lambda alias: (-len(alias), alias)
    )

    escaped_aliases = [
        re.escape(alias).replace(r"\ ", r"\s+")
        for alias in sorted_aliases
    ]

    combined = "|".join(escaped_aliases)

    pattern = re.compile(
        r"(?<![\w+#.])"
        + r"(?:" + combined + r")"
        + r"(?![\w+#]|\.\w)",
        flags=re.IGNORECASE
    )

    return pattern, alias_map


def extract_skills(text: str) -> dict[str, list[str]]:
    """Return unique canonical skills and original matched aliases."""

    if not isinstance(text, str):
        raise TypeError("Resume text must be a string.")

    if not text.strip():
        return {
            "canonical_skills": [],
            "matched_aliases": []
        }

    pattern, alias_map = build_skill_pattern()

    matches: list[SkillMatch] = []

    for match in pattern.finditer(text):
        raw_alias = match.group(0)

        normalized_alias = " ".join(
            raw_alias.casefold().split()
        )

        canonical = alias_map[normalized_alias]

        matches.append(
            SkillMatch(
                canonical_skill=canonical,
                matched_alias=raw_alias
            )
        )

    canonical_skills = sorted({
        item.canonical_skill
        for item in matches
    })

    matched_aliases = list(dict.fromkeys(
        item.matched_alias
        for item in matches
    ))

    return {
        "canonical_skills": canonical_skills,
        "matched_aliases": matched_aliases
    }