from __future__ import annotations

import re
from collections import Counter
from typing import Dict, List, Tuple

from nltk.stem import PorterStemmer


_stemmer = PorterStemmer()

_STOPWORDS = {
    "a",
    "an",
    "the",
    "and",
    "or",
    "to",
    "for",
    "of",
    "in",
    "on",
    "with",
    "at",
    "by",
    "from",
    "as",
    "is",
    "are",
    "be",
    "this",
    "that",
    "your",
    "you",
    "we",
    "our",
    "their",
    "they",
    "it",
    "will",
    "must",
    "should",
    "can",
    "have",
    "has",
    "had",
    "years",
    "year",
    "experience",
    "knowledge",
    "skills",
    "required",
    "requirements",
    "role",
    "job",
    "responsibilities",
    "responsibility",
    "candidate",
}


def _tokens(text: str) -> List[str]:
    return re.findall(r"[a-zA-Z][a-zA-Z0-9\+\#\.\-]{1,}", (text or "").lower())


def extract_keywords(job_description: str, top_k: int = 35) -> List[str]:
    toks = [t for t in _tokens(job_description) if len(t) >= 3 and t not in _STOPWORDS]
    if not toks:
        return []
    freq = Counter(toks)
    # Prefer repeated terms; ties broken by token length (skills often longer)
    ranked = sorted(freq.items(), key=lambda kv: (-kv[1], -len(kv[0]), kv[0]))
    kws: List[str] = []
    for tok, _ in ranked:
        if tok not in kws:
            kws.append(tok)
        if len(kws) >= top_k:
            break
    return kws


def compute_skill_matches(resume_text: str, keywords: List[str]) -> List[Dict[str, float]]:
    resume_toks = _tokens(resume_text)
    resume_set = set(resume_toks)
    resume_stems = set(_stemmer.stem(t) for t in resume_toks)

    out: List[Dict[str, float]] = []
    for kw in keywords:
        kw_norm = kw.lower()
        present = kw_norm in resume_set or _stemmer.stem(kw_norm) in resume_stems
        out.append({"skill": kw, "match_percent": 100.0 if present else 0.0})
    return out


def highlight_keywords_html(text: str, keywords: List[str], max_highlights: int = 150) -> str:
    if not text:
        return ""
    if not keywords:
        return _escape_html(text)

    # Build a safe regex, longest keywords first to avoid partial overlaps
    kws = sorted({k.strip() for k in keywords if k and len(k.strip()) >= 2}, key=len, reverse=True)
    if not kws:
        return _escape_html(text)

    pattern = r"(" + "|".join(re.escape(k) for k in kws[:80]) + r")"
    rx = re.compile(pattern, flags=re.IGNORECASE)

    escaped = _escape_html(text)
    # Apply highlighting on escaped text; we need regex on original-like text.
    # Approx: run on escaped string too, since we escape before injecting markup.
    count = 0

    def repl(m: re.Match) -> str:
        nonlocal count
        if count >= max_highlights:
            return m.group(0)
        count += 1
        return f'<mark class="hl">{m.group(0)}</mark>'

    return rx.sub(repl, escaped)


def detect_role(job_description: str) -> str:
    jd = (job_description or "").lower()
    roles: List[Tuple[str, List[str]]] = [
        ("Data Scientist", ["data scientist", "machine learning", "ml", "modeling", "statistics"]),
        ("Data Analyst", ["data analyst", "dashboard", "power bi", "tableau", "sql", "reporting"]),
        ("Backend Developer", ["backend", "api", "microservices", "rest", "fastapi", "flask", "django"]),
        ("Frontend Developer", ["frontend", "react", "javascript", "ui", "css", "html"]),
        ("DevOps Engineer", ["devops", "docker", "kubernetes", "ci/cd", "aws", "azure", "gcp"]),
        ("ML Engineer", ["ml engineer", "deployment", "mlops", "pipeline", "feature store"]),
        ("Software Engineer", ["software engineer", "developer", "engineering", "system design"]),
    ]

    best_role = "General"
    best_score = 0
    for role, hints in roles:
        score = sum(1 for h in hints if h in jd)
        if score > best_score:
            best_score = score
            best_role = role
    return best_role


def ai_like_suggestions(
    resume_text: str,
    job_description: str,
    missing_keywords: List[str],
    role: str,
) -> List[str]:
    # Local NLP/heuristics: no external AI calls, but still “smart” and actionable.
    bullets = [
        f"Detected target role: {role}. Mirror the JD language in your summary and top 6 bullets.",
    ]
    if missing_keywords:
        bullets.append(
            "Prioritize these missing terms (add only if true): " + ", ".join(missing_keywords[:10]) + "."
        )

    # “Interview-level” framing: impact + scope + tools + result
    bullets += [
        "Rewrite bullets using: Action + Scope + Tech + Metric (e.g., 'Built X using Y, reducing Z by 23%').",
        "Move the most relevant projects/experience to the top and align titles with the role.",
        "Add a Skills section grouped by: Languages, Frameworks, Data/ML, Cloud/DevOps (matching the JD).",
    ]
    return bullets


def build_improved_resume_text(resume_text: str, role: str, missing_keywords: List[str]) -> str:
    # Minimal “improvement generator”: keeps original text and adds a tailored header block.
    header = [
        "IMPROVEMENT DRAFT (copy/edit as needed)",
        "=" * 34,
        f"Target Role: {role}",
    ]
    if missing_keywords:
        header.append("Add/verify these keywords: " + ", ".join(missing_keywords[:15]))
    header.append("")
    header.append("Suggested Summary (template):")
    header.append(
        "Results-driven professional with experience in [domain]. Built/optimized [systems/models] using [tools]. "
        "Delivered measurable impact: [metric]. Seeking to contribute as a " + role + "."
    )
    header.append("")
    header.append("--- Original Resume Text ---")
    return "\n".join(header) + "\n" + (resume_text or "")


def _escape_html(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#39;")
    )

