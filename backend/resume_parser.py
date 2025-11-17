from __future__ import annotations

import re
from typing import Dict, List, Set


KNOWN_SKILLS: Set[str] = {
    "python",
    "pytorch",
    "tensorflow",
    "keras",
    "scikit-learn",
    "sklearn",
    "pandas",
    "numpy",
    "sql",
    "nosql",
    "spark",
    "databricks",
    "airflow",
    "mlops",
    "docker",
    "kubernetes",
    "ci/cd",
    "gcp",
    "aws",
    "azure",
    "react",
    "node",
    "javascript",
    "typescript",
    "next.js",
    "fastapi",
    "flask",
    "django",
    "tableau",
    "power bi",
    "computer vision",
    "nlp",
    "natural language processing",
    "llm",
    "generative ai",
    "prompt engineering",
    "math",
    "statistics",
    "data analysis",
    "product management",
    "stakeholder management",
    "terraform",
}


ROLE_KEYWORDS: Dict[str, Set[str]] = {
    "ai engineer": {"ai engineer", "machine learning engineer", "ml engineer"},
    "mlops engineer": {"mlops", "ml ops", "ml pipeline", "model ops"},
    "data scientist": {"data scientist", "data science", "analytics"},
    "data engineer": {"data engineer", "etl", "data pipeline"},
    "full-stack developer": {"full stack", "frontend", "backend", "web developer"},
    "product manager": {"product manager", "product owner"},
    "ai researcher": {"research", "researcher"},
}

EXPERIENCE_REGEXES = [
    re.compile(r"(\d+)\s*\+?\s*(?:years|yrs|y)\s+(?:of\s+)?experience"),
    re.compile(r"(\d+)\s*-\s*(?:year|yr)\s+(?:experience|exp)"),
]


def extract_skills(text: str) -> List[str]:
    lower = text.lower()
    found = {skill for skill in KNOWN_SKILLS if skill in lower}
    # normalize duplicates (e.g., sklearn vs scikit-learn)
    normalized = set()
    for skill in found:
        normalized.add(skill.replace("scikit-learn", "sklearn"))
    return sorted(normalized)


def estimate_experience(text: str) -> float:
    lower = text.lower()
    for regex in EXPERIENCE_REGEXES:
        matches = [int(match) for match in regex.findall(lower)]
        if matches:
            return float(max(matches))
    return 0.0


def guess_role(text: str) -> str:
    lower = text.lower()
    for role, keywords in ROLE_KEYWORDS.items():
        if any(keyword in lower for keyword in keywords):
            return role
    return ""


def parse_resume_text(text: str) -> Dict[str, object]:
    if not text:
        return {"skills": [], "experience_years": 0.0, "preferred_role": ""}
    skills = extract_skills(text)
    experience = estimate_experience(text)
    role = guess_role(text)
    return {
        "skills": skills,
        "experience_years": experience,
        "preferred_role": role,
    }

