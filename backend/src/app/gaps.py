"""
Gap analysis in two modes:

* role: compares the resume against a benchmark skill profile for a role
        (commonly expected skills for that role, not any employer's list).
* jd:   compares the resume against a specific job description.

Each skill is classified as:
  missing  - the skill does not appear anywhere in the resume
  weak     - it appears, but only outside the experience/projects sections
             (for example in the skills list or the profile)
  covered  - it appears in the experience or projects section

Only skills in SKILL_ALIASES are recognised. A JD term outside that list is
not reported; add it to SKILL_ALIASES to include it.
"""

import re

from src.app.roles import ROLE_PROFILES
from src.app.skills import SKILL_ALIASES

# Canonical skill -> accepted spellings (lowercase). Matching uses word boundaries.
# Section headings, matched case-sensitively so a word like "experience" in the
# profile sentence does not count. PDF text often has headings inline, so no
# line anchors are used.
_START_UPPER = re.compile(
    r"\b(PROFESSIONAL EXPERIENCE|WORK EXPERIENCE|WORK HISTORY|CAREER HISTORY"
    r"|EMPLOYMENT HISTORY"
    r"|EXPERIENCE|PROJECTS)\b"
)
_START_TITLE = re.compile(
    r"\b(Professional Experience|Work Experience|Work History|Career History"
    r"|Employment History"
    r"|Experience|Projects)\b"
)
_END_UPPER = re.compile(
    r"\b(EDUCATION|CERTIFICATIONS?|AWARDS|SKILLS|LANGUAGES|PUBLICATIONS)\b"
)
_END_TITLE = re.compile(
    r"\b(Education|Certifications?|Awards|Skills|Languages|Publications)\b"
)


def _evidence_text(text: str) -> str:
    """Lowercased text of the experience and project sections.

    If no experience heading is found, the whole resume counts as evidence.
    """
    m = _START_UPPER.search(text) or _START_TITLE.search(text)
    if not m:
        return text.lower()
    tail = text[m.end() :]
    end = _END_UPPER.search(tail) or _END_TITLE.search(tail)
    return (tail[: end.start()] if end else tail).lower()


def _pattern(term: str) -> re.Pattern:
    """Regex for a skill. Aliases end at a word boundary unless marked with '*'."""
    parts = []
    for alias in SKILL_ALIASES[term]:
        alias = alias.strip()
        if alias.endswith("*"):
            parts.append(re.escape(alias[:-1]) + "[a-z0-9]*")
        else:
            parts.append(re.escape(alias) + "(?![a-z0-9])")
    return re.compile(r"(?<![a-z0-9])(?:" + "|".join(parts) + ")")


def classify(text: str, terms: list) -> dict:
    lower = text.lower()
    evidence = _evidence_text(text)
    out = {"missing": [], "weak": [], "covered": []}
    for term in terms:
        if term not in SKILL_ALIASES:
            continue
        pat = _pattern(term)
        if not pat.search(lower):
            out["missing"].append(term)
        elif pat.search(evidence):
            out["covered"].append(term)
        else:
            out["weak"].append(term)
    return out


def _advice(term: str, status: str) -> str:
    if status == "missing":
        return (
            f"Not in your resume. Add it only if you have used {term}; "
            "otherwise plan a small project or course before applying."
        )
    if status == "weak":
        return (
            "Mentioned, but not shown in your experience. "
            f"If you used {term} at work, add a bullet with what you built "
            "and the result."
        )
    return ""


def _result(mode, role, total, res) -> dict:
    def items(group):
        return [{"skill": t, "advice": _advice(t, group)} for t in res[group]]

    covered = len(res["covered"])
    coverage = round(100 * covered / total) if total else 0
    return {
        "mode": mode,
        "role": role,
        "coverage": coverage,
        "total_skills": total,
        "missing": items("missing"),
        "weak": items("weak"),
        "covered": [{"skill": t, "advice": ""} for t in res["covered"]],
    }


def role_gaps(text: str, role: str) -> dict:
    if role not in ROLE_PROFILES:
        raise ValueError(f"Unknown role: {role}")
    terms = ROLE_PROFILES[role]
    return _result("role", role, len(terms), classify(text, terms))


def _jd_terms(jd_text: str) -> dict:
    """Recognised skills named in the job description, with how often each appears."""
    lower = jd_text.lower()
    counts = {}
    for term in SKILL_ALIASES:
        n = len(_pattern(term).findall(lower))
        if n:
            counts[term] = n
    return counts


def jd_gaps(text: str, jd_text: str) -> dict:
    counts = _jd_terms(jd_text)
    terms = sorted(counts, key=lambda t: -counts[t])
    result = _result("jd", None, len(terms), classify(text, terms))
    for group in ("missing", "weak"):
        for item in result[group]:
            item["priority"] = "high" if counts[item["skill"]] >= 2 else "normal"
    return result
