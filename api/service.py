from __future__ import annotations

from typing import Any, Dict, List

from utils import get_ats_score, get_missing_keywords
from .nlp import (
    ai_like_suggestions,
    build_improved_resume_text,
    compute_skill_matches,
    detect_role,
    extract_keywords,
    highlight_keywords_html,
)


def _build_suggestions(missing_keywords: List[str]) -> List[str]:
    if not missing_keywords:
        return [
            "Your resume already matches the job description well. Consider tailoring your summary to mirror key role requirements."
        ]
    return [
        "Add the missing keywords naturally in your summary, skills section, and relevant project/experience bullets.",
        "Use the exact wording from the job description when it truthfully describes your experience.",
        "Prioritize the most important missing keywords first: " + ", ".join(missing_keywords[:5]) + ".",
        "Quantify impact where possible (metrics, scope, outcomes) so keyword matches are supported by evidence.",
    ]


def score_resume(resume_text: str, job_description: str) -> Dict[str, Any]:
    score = get_ats_score(resume_text, job_description)
    missing_keywords = get_missing_keywords(resume_text, job_description)
    suggestions = _build_suggestions(missing_keywords)

    return {
        "score": score,
        "missing_keywords": missing_keywords,
        "suggestions": suggestions,
    }


def analyze_resume(resume_text: str, job_description: str) -> Dict[str, Any]:
    """
    Advanced analysis built on top of the existing scoring logic.
    Keeps `utils.py` behavior intact and adds richer, interview-ready insights.
    """
    base = score_resume(resume_text, job_description)
    role = detect_role(job_description)
    jd_keywords = extract_keywords(job_description, top_k=35)
    skill_matches = compute_skill_matches(resume_text, jd_keywords[:20])
    matched = [x["skill"] for x in skill_matches if float(x["match_percent"]) >= 100.0]
    highlighted_html = highlight_keywords_html(resume_text, matched)
    nlp_suggestions = ai_like_suggestions(resume_text, job_description, base["missing_keywords"], role)
    improved_resume_text = build_improved_resume_text(resume_text, role, base["missing_keywords"])

    return {
        **base,
        "detected_role": role,
        "jd_keywords": jd_keywords,
        "skill_matches": skill_matches,
        "matched_keywords": matched,
        "highlighted_resume_html": highlighted_html,
        "ai_suggestions": nlp_suggestions,
        "improved_resume_text": improved_resume_text,
    }

