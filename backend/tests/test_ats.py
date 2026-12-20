from src.app.ats import analyze_ats, normalize_font

SAMPLE = """
Jane Doe
Bengaluru | +91 9876543210 | jane@example.com | linkedin.com/in/jane
Professional Experience
Software Engineer | Acme | Mar 2024 - Present
- Reduced API latency by 40% across 3 services serving 2 million users.
- Built a retrieval pipeline with Milvus and LangGraph, relevance 85%.
Education
B.E. Electronics | 2021 - 2025
Skills
Python, FastAPI, LangGraph, RAG, Docker
""" * 3


def test_normalize_font():
    assert normalize_font("ABCDEF+Calibri-Bold") == "calibri"
    assert normalize_font("Arial,Bold") == "arial"


def test_standard_resume_passes_core_checks():
    report = analyze_ats(SAMPLE, ["calibri"], "pdf")
    statuses = {c["id"]: c["status"] for c in report["checks"]}
    assert statuses["contact"] == "pass"
    assert statuses["sections"] == "pass"
    assert statuses["fonts"] == "pass"
    assert 0 <= report["score"] <= 100


def test_nonstandard_font_is_flagged():
    report = analyze_ats(SAMPLE, ["brushscript"], "pdf")
    fonts = next(c for c in report["checks"] if c["id"] == "fonts")
    assert fonts["status"] == "warn"


def test_keyword_gaps_reported():
    report = analyze_ats(SAMPLE, ["calibri"], "pdf", jd_text="Kubernetes Terraform Python FastAPI")
    assert "kubernetes" in report["keyword_gaps"]
    assert report["keyword_coverage"] is not None
