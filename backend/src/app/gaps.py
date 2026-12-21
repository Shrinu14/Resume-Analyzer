"""
Gap analysis in two modes:

* role:  compares the resume against a benchmark skill profile for a role
         (commonly expected skills for that role, not any employer's list).
* jd:    compares the resume against a specific job description.

Each gap is classified as:
  missing  - the skill does not appear in the resume at all
  weak     - it appears, but not in any experience bullet (only in lists or headings)
  covered  - it appears in at least one experience bullet
"""
import re

# Canonical skill -> accepted spellings in text (lowercase).
SKILL_ALIASES = {
    "python": ["python"], "fastapi": ["fastapi"], "flask": ["flask"], "django": ["django"],
    "java": ["java"], "go": ["golang", " go "], "sql": ["sql"], "postgresql": ["postgresql", "postgres"],
    "mongodb": ["mongodb", "mongo"], "redis": ["redis"], "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"], "terraform": ["terraform"], "aws": ["aws", "amazon web services"],
    "azure": ["azure"], "gcp": ["gcp", "google cloud"], "ci/cd": ["ci/cd", "ci cd", "github actions", "jenkins", "gitlab ci"],
    "git": ["git"], "linux": ["linux"],
    "pytorch": ["pytorch"], "tensorflow": ["tensorflow"], "machine learning": ["machine learning"],
    "deep learning": ["deep learning"], "nlp": ["nlp", "natural language processing"],
    "llm": ["llm", "large language model"], "rag": ["rag", "retrieval-augmented", "retrieval augmented"],
    "langchain": ["langchain"], "langgraph": ["langgraph"], "bedrock": ["bedrock", "aws bedrock"],
    "vector database": ["milvus", "pinecone", "weaviate", "vector database", "faiss", "qdrant"],
    "hybrid search": ["hybrid search", "bm25"], "reranking": ["reranking", "re-ranking", "reranker"],
    "evaluation": ["ragas", "deepeval", "evaluation", "evals"],
    "prompt engineering": ["prompt engineering", "prompt design"],
    "mlops": ["mlops", "mlflow", "model deployment"],
    "observability": ["observability", "phoenix", "opentelemetry", "monitoring"],
    "system design": ["system design", "distributed systems"],
    "architecture": ["architecture", "architected", "architect"],
    "mentoring": ["mentoring", "mentor", "mentored", "coached"],
    "code review": ["code review", "reviewed code", "pull request reviews"],
    "testing": ["unit test", "pytest", "integration test", "test suite", "testing"],
    "scalability": ["scalab", "throughput", "concurrent users"],
    "security": ["security", "authentication", "oauth", "iam"],
    "cost optimisation": ["cost optimi", "cost reduction", "reduced cost", "reduced llm cost"],
    "stakeholder management": ["stakeholder", "cross-functional"],
    "roadmap": ["roadmap"], "hiring": ["hiring", "interviewed candidates"],
    "pandas": ["pandas"], "spark": ["spark", "pyspark"], "airflow": ["airflow"],
    "react": ["react"], "node.js": ["node.js", "nodejs", "node js"],
    "websockets": ["websocket"], "celery": ["celery"], "rabbitmq": ["rabbitmq"],
    "neo4j": ["neo4j", "graph database"], "ocr": ["ocr", "tesseract"],
}

ROLE_PROFILES = {
    "AI Engineer": [
        "python", "llm", "rag", "langchain", "langgraph", "bedrock", "vector database",
        "hybrid search", "evaluation", "prompt engineering", "fastapi", "docker", "postgresql", "git",
    ],
    "Senior AI Engineer / Tech Lead": [
        "python", "llm", "rag", "langgraph", "bedrock", "evaluation", "system design",
        "architecture", "mentoring", "code review", "testing", "ci/cd", "observability",
        "cost optimisation", "stakeholder management", "docker", "kubernetes",
    ],
    "AI Architect": [
        "architecture", "system design", "scalability", "security", "observability",
        "cost optimisation", "kubernetes", "aws", "terraform", "vector database",
        "evaluation", "stakeholder management", "roadmap", "llm", "rag",
    ],
    "ML Engineer": [
        "python", "pytorch", "tensorflow", "machine learning", "deep learning", "mlops",
        "docker", "kubernetes", "aws", "evaluation", "sql", "git",
    ],
    "Backend Engineer (Python)": [
        "python", "fastapi", "postgresql", "redis", "docker", "aws", "testing", "git",
        "celery", "rabbitmq", "ci/cd", "system design",
    ],
}


def _pattern(term: str) -> re.Pattern:
    return re.compile(r"(?<![a-z0-9])(?:" + "|".join(re.escape(a.strip()) for a in SKILL_ALIASES[term]) + r")(?![a-z0-9])")


_EXPERIENCE_HEADING = re.compile(r"(professional\s+experience|work\s+experience|experience|projects?)", re.I)
_END_HEADING = re.compile(r"\b(education|certifications?|awards?|skills)\b", re.I)


def _evidence_text(text: str) -> str:
    """Text where skills count as demonstrated: the experience and project sections.

    PDF extraction puts bullets inline, so sections are found by their headings.
    If no experience heading is found, the whole resume is used.
    """
    m = _EXPERIENCE_HEADING.search(text)
    if not m:
        return text.lower()
    tail = text[m.end():]
    end = _END_HEADING.search(tail)
    return (tail[:end.start()] if end else tail).lower()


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
        return f"Not in your resume. Add it only if you have used {term}; otherwise plan a small project or course before applying."
    if status == "weak":
        return f"Mentioned, but not shown in your experience. If you used {term} at work, add a bullet with what you built and the result."
    return ""


def role_gaps(text: str, role: str) -> dict:
    if role not in ROLE_PROFILES:
        raise ValueError(f"Unknown role: {role}")
    terms = ROLE_PROFILES[role]
    res = classify(text, terms)
    total = len(terms)
    return _result("role", role, total, res)


def _jd_terms(jd_text: str) -> dict:
    """Skills named in the job description, with how often each appears."""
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
    res = classify(text, terms)
    result = _result("jd", None, len(terms), res)
    for group in ("missing", "weak"):
        for item in result[group]:
            item["priority"] = "high" if counts[item["skill"]] >= 2 else "normal"
    return result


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
