import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "gaps", Path(__file__).resolve().parents[1] / "src" / "app" / "gaps.py"
)
gaps = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gaps)

RESUME = """NAME
SKILLS
Python, FastAPI, Docker, Kubernetes, RAG
PROFESSIONAL EXPERIENCE
Software Engineer
• Built a RAG pipeline with LangGraph and reduced LLM cost by 30%.
• Architected a multi-agent platform on AWS Bedrock.
EDUCATION
B.E. Electronics
"""


def test_skill_in_experience_is_covered():
    res = gaps.role_gaps(RESUME, "AI Engineer")
    assert "langgraph" in [c["skill"] for c in res["covered"]]


def test_skill_only_in_skills_list_is_weak():
    res = gaps.role_gaps(RESUME, "AI Engineer")
    assert "docker" in [w["skill"] for w in res["weak"]]


def test_absent_skill_is_missing_with_advice():
    res = gaps.role_gaps(RESUME, "AI Engineer")
    missing = {m["skill"]: m["advice"] for m in res["missing"]}
    assert "vector database" in missing
    assert missing["vector database"]


def test_jd_gaps_mark_repeated_terms_high_priority():
    jd = "Kubernetes on AWS. We need Kubernetes experience and Python."
    res = gaps.jd_gaps(RESUME, jd)
    prio = {m["skill"]: m["priority"] for m in res["weak"] + res["missing"]}
    assert prio["kubernetes"] == "high"
    assert prio["python"] == "normal"


def test_unknown_role_raises():
    try:
        gaps.role_gaps(RESUME, "Astronaut")
    except ValueError:
        return
    raise AssertionError("expected ValueError")
