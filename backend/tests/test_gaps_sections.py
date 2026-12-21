import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "gaps", Path(__file__).resolve().parents[1] / "src" / "app" / "gaps.py"
)
gaps = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gaps)


def test_experience_word_in_profile_does_not_start_evidence():
    text = (
        "PROFILE Five years of experience with Docker.\n"
        "SKILLS Docker\n"
        "PROFESSIONAL EXPERIENCE\n- Ran services on Kubernetes.\nEDUCATION\nB.E."
    )
    res = gaps.role_gaps(text, "Senior AI Engineer / Tech Lead")
    assert "docker" in [w["skill"] for w in res["weak"]]
    assert "kubernetes" in [c["skill"] for c in res["covered"]]


def test_title_case_headings_are_recognised():
    text = (
        "Skills\nDocker\n\nWork Experience\n- Deployed Docker images.\n\n"
        "Education\nB.E."
    )
    res = gaps.role_gaps(text, "Backend Engineer (Python)")
    assert "docker" in [c["skill"] for c in res["covered"]]


def test_no_headings_counts_whole_resume():
    text = "I built services in Python and deployed them with Docker."
    res = gaps.role_gaps(text, "Backend Engineer (Python)")
    assert "docker" in [c["skill"] for c in res["covered"]]


def test_jd_terms_in_vocabulary_are_recognised():
    res = gaps.jd_gaps("Python developer", "We use Kafka and Python.")
    skills = [
        m["skill"] for group in ("missing", "weak", "covered") for m in res[group]
    ]
    assert "kafka" in skills
    assert "python" in skills
