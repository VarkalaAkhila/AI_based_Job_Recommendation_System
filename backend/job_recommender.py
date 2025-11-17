from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Sequence


@dataclass
class CandidateProfile:
    name: str
    experience_years: float
    skills: List[str]
    preferred_location: str
    preferred_role: str
    salary_expectation: int
    remote_ok: bool


def _normalize_skills(skills: Sequence[str]) -> List[str]:
    return [skill.strip().lower() for skill in skills if skill.strip()]


def _parse_job_skills(skills_str: str) -> List[str]:
    return _normalize_skills(skills_str.split(","))


def score_job(profile: CandidateProfile, job: Dict) -> float:
    job_skills = _parse_job_skills(job.get("skills", ""))
    candidate_skills = _normalize_skills(profile.skills)
    if not job_skills:
        return 0.0

    shared_skills = len(set(candidate_skills) & set(job_skills))
    skill_score = shared_skills / len(job_skills)

    exp = profile.experience_years
    min_exp = job.get("min_experience") or 0
    max_exp = job.get("max_experience") or max(exp, min_exp + 1)
    exp_score = min(1.0, max(0.0, (exp - min_exp) / max(1, max_exp - min_exp)))

    preferred_location = profile.preferred_location.lower()
    job_location = job.get("location", "").lower()
    location_score = 1.0 if preferred_location in job_location or not preferred_location else 0.3
    if job.get("remote"):
        location_score = max(location_score, 0.8 if profile.remote_ok else 0.4)

    role = profile.preferred_role.lower()
    title = job.get("title", "").lower()
    role_score = 1.0 if role and role in title else 0.5

    salary_expectation = profile.salary_expectation or 0
    salary_max = job.get("salary_max") or salary_expectation
    salary_score = 1.0 if salary_max >= salary_expectation else max(0.2, salary_max / (salary_expectation + 1))

    total = (
        (skill_score * 0.45)
        + (exp_score * 0.2)
        + (location_score * 0.1)
        + (role_score * 0.15)
        + (salary_score * 0.1)
    )
    return round(total * 100, 2)


def recommend_jobs(profile: CandidateProfile, jobs: Sequence[Dict], limit: int = 5) -> List[Dict]:
    scored_jobs = []
    for job in jobs:
        score = score_job(profile, job)
        explanation = [
            f"{len(set(_normalize_skills(profile.skills)) & set(_parse_job_skills(job.get('skills', ''))))} skill matches",
            f"Experience fit {profile.experience_years}y vs {job.get('min_experience', 0)}-{job.get('max_experience', '')}y",
        ]
        if job.get("remote"):
            explanation.append("Remote friendly")
        if profile.preferred_role.lower() in job.get("title", "").lower():
            explanation.append("Role title match")

        job_copy = dict(job)
        job_copy["match_score"] = score
        job_copy["explanation"] = explanation
        scored_jobs.append(job_copy)

    scored_jobs.sort(key=lambda j: j["match_score"], reverse=True)
    return scored_jobs[:limit]

