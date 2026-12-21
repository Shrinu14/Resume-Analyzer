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

# Canonical skill -> accepted spellings (lowercase). Matching uses word boundaries.
SKILL_ALIASES = {
    # Languages
    "python": ["python"],
    "java": ["java"],
    "go": ["golang", " go "],
    "javascript": ["javascript"],
    "typescript": ["typescript"],
    "c#": ["c#"],
    ".net": [".net"],
    "rust": ["rust"],
    "scala": ["scala"],
    "kotlin": ["kotlin"],
    "ruby": ["ruby"],
    "c++": ["c++"],
    # Web and APIs
    "fastapi": ["fastapi"],
    "flask": ["flask"],
    "django": ["django"],
    "spring boot": ["spring boot", "spring"],
    "node.js": ["node.js", "nodejs", "node js"],
    "react": ["react"],
    "rest api": ["rest api", "restful", "rest apis"],
    "graphql": ["graphql"],
    "grpc": ["grpc"],
    "websockets": ["websocket"],
    "microservices": ["microservice"],
    "oauth": ["oauth"],
    "jwt": ["jwt"],
    "security": ["security", "authentication", "encryption"],
    # Data stores and messaging
    "sql": ["sql", "postgresql", "postgres", "mysql", "sqlite"],
    "postgresql": ["postgresql", "postgres"],
    "mongodb": ["mongodb", "mongo"],
    "redis": ["redis"],
    "elasticsearch": ["elasticsearch", "opensearch"],
    "kafka": ["kafka"],
    "rabbitmq": ["rabbitmq"],
    "celery": ["celery"],
    "neo4j": ["neo4j", "graph database"],
    "vector database": [
        "milvus",
        "pinecone",
        "weaviate",
        "vector database",
        "faiss",
        "qdrant",
        "pgvector",
    ],
    "snowflake": ["snowflake"],
    "bigquery": ["bigquery"],
    "spark": ["spark", "pyspark"],
    "airflow": ["airflow"],
    "dbt": ["dbt"],
    "etl": ["etl", "data pipeline", "data pipelines"],
    "pandas": ["pandas"],
    # Cloud and infrastructure
    "aws": ["aws", "amazon web services"],
    "azure": ["azure"],
    "gcp": ["gcp", "google cloud"],
    "bedrock": ["bedrock", "aws bedrock"],
    "sagemaker": ["sagemaker"],
    "lambda": ["lambda", "serverless"],
    "s3": ["s3"],
    "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"],
    "terraform": ["terraform"],
    "ci/cd": ["ci/cd", "ci cd", "github actions", "jenkins", "gitlab ci", "circleci"],
    "git": ["git"],
    "linux": ["linux"],
    "nginx": ["nginx"],
    # Observability and quality
    "observability": [
        "observability",
        "opentelemetry",
        "phoenix",
        "monitoring",
        "tracing",
    ],
    "prometheus": ["prometheus", "grafana"],
    "testing": ["unit test", "pytest", "integration test", "test suite", "testing"],
    "code review": ["code review", "reviewed code", "pull request review"],
    "scalability": ["scalab", "throughput", "concurrent users", "high availability"],
    "system design": ["system design", "distributed systems"],
    "architecture": ["architecture", "architected", "architect"],
    "cost optimisation": [
        "cost optimi",
        "cost reduction",
        "reduced cost",
        "reduced llm cost",
    ],
    # Machine learning and LLMs
    "machine learning": ["machine learning"],
    "deep learning": ["deep learning"],
    "pytorch": ["pytorch"],
    "tensorflow": ["tensorflow"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "xgboost": ["xgboost"],
    "nlp": ["nlp", "natural language processing"],
    "computer vision": ["computer vision"],
    "huggingface": ["hugging face", "huggingface", "transformers"],
    "mlops": ["mlops", "mlflow", "model deployment", "model serving"],
    "fine-tuning": ["fine-tun", "finetun"],
    "llm": ["llm", "large language model"],
    "rag": ["rag", "retrieval-augmented", "retrieval augmented"],
    "langchain": ["langchain"],
    "langgraph": ["langgraph"],
    "openai": ["openai", "gpt"],
    "embeddings": ["embedding"],
    "hybrid search": ["hybrid search", "bm25"],
    "reranking": ["reranking", "re-ranking", "reranker"],
    "evaluation": ["ragas", "deepeval", "evaluation", "evals"],
    "prompt engineering": ["prompt engineering", "prompt design"],
    "ocr": ["ocr", "tesseract"],
    # Analytics and BI
    "tableau": ["tableau"],
    "power bi": ["power bi"],
    "statistics": ["statistic", "hypothesis test"],
    "a/b testing": ["a/b test", "ab test", "experimentation"],
    # Leadership and process
    "mentoring": ["mentoring", "mentor", "mentored", "coached"],
    "stakeholder management": ["stakeholder", "cross-functional"],
    "roadmap": ["roadmap"],
    "hiring": ["hiring", "interviewed candidates"],
    "agile": ["agile", "scrum"],
    "documentation": ["documentation", "documented"],
}

ROLE_PROFILES = {
    "AI Engineer": [
        "python",
        "llm",
        "rag",
        "langchain",
        "langgraph",
        "bedrock",
        "vector database",
        "hybrid search",
        "evaluation",
        "prompt engineering",
        "fastapi",
        "docker",
        "postgresql",
        "git",
    ],
    "Senior AI Engineer / Tech Lead": [
        "python",
        "llm",
        "rag",
        "langgraph",
        "bedrock",
        "evaluation",
        "system design",
        "architecture",
        "mentoring",
        "code review",
        "testing",
        "ci/cd",
        "observability",
        "cost optimisation",
        "stakeholder management",
        "docker",
        "kubernetes",
    ],
    "AI Architect": [
        "architecture",
        "system design",
        "scalability",
        "security",
        "observability",
        "cost optimisation",
        "kubernetes",
        "aws",
        "terraform",
        "vector database",
        "evaluation",
        "stakeholder management",
        "roadmap",
        "llm",
        "rag",
    ],
    "ML Engineer": [
        "python",
        "pytorch",
        "tensorflow",
        "machine learning",
        "deep learning",
        "mlops",
        "docker",
        "kubernetes",
        "aws",
        "evaluation",
        "sql",
        "git",
    ],
    "Backend Engineer (Python)": [
        "python",
        "fastapi",
        "postgresql",
        "redis",
        "docker",
        "aws",
        "testing",
        "git",
        "celery",
        "rabbitmq",
        "ci/cd",
        "system design",
    ],
}

# Section headings, matched case-sensitively so a word like "experience" in the
# profile sentence does not count. PDF text often has headings inline, so no
# line anchors are used.
_START_UPPER = re.compile(
    r"\b(PROFESSIONAL EXPERIENCE|WORK EXPERIENCE|EMPLOYMENT HISTORY"
    r"|EXPERIENCE|PROJECTS)\b"
)
_START_TITLE = re.compile(
    r"\b(Professional Experience|Work Experience|Employment History"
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
    alts = "|".join(re.escape(a.strip()) for a in SKILL_ALIASES[term])
    return re.compile(r"(?<![a-z0-9])(?:" + alts + r")(?![a-z0-9])")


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
