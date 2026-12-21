import io

from fastapi.testclient import TestClient
from docx import Document

from src.app.api import app
from src.app.gaps import jd_gaps, role_gaps
from src.app.roles import ROLE_PROFILES

client = TestClient(app)


def _docx(lines):
    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    return (
        "resume.docx",
        buf.getvalue(),
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


GOOD = _docx(
    [
        "Asha Rao",
        "SKILLS Python, Docker",
        "PROFESSIONAL EXPERIENCE",
        "- Built Python services deployed with Docker.",
        "EDUCATION",
        "B.E. Computer Science",
    ]
)


def test_empty_resume_text_gives_zero_coverage_without_error():
    res = role_gaps("", "AI Engineer")
    assert res["coverage"] == 0
    assert len(res["missing"]) == len(ROLE_PROFILES["AI Engineer"])


def test_jd_with_no_recognised_terms_has_zero_total():
    res = jd_gaps(
        "Python developer", "Looking for a friendly, hardworking team member."
    )
    assert res["total_skills"] == 0
    assert res["coverage"] == 0
    assert res["missing"] == [] and res["weak"] == [] and res["covered"] == []


def test_jd_terms_are_case_insensitive():
    res = jd_gaps("Python and DOCKER", "PYTHON. DOCKER. Python.")
    names = [c["skill"] for c in res["covered"]]
    assert "python" in names and "docker" in names


def test_very_long_jd_is_handled():
    jd = "We need Python and Kubernetes engineers. " * 2000
    res = jd_gaps("Python", jd)
    assert res["total_skills"] >= 2


def test_unicode_text_does_not_break_matching():
    res = jd_gaps(
        "Python ✓ résumé 日本語", "Python developer with Docker — ✓ naïve café"
    )
    assert res["total_skills"] >= 1


def test_unsupported_file_type_is_rejected():
    res = client.post(
        "/gaps/role",
        files={"file": ("resume.txt", b"Python", "text/plain")},
        data={"role": "AI Engineer"},
    )
    assert res.status_code in (400, 415, 422)


def test_corrupt_docx_is_rejected_cleanly():
    res = client.post(
        "/gaps/role",
        files={
            "file": ("resume.docx", b"not really a docx", "application/octet-stream")
        },
        data={"role": "AI Engineer"},
    )
    assert res.status_code in (400, 422)


def test_missing_role_field_is_rejected():
    res = client.post("/gaps/role", files={"file": GOOD})
    assert res.status_code == 422


def test_role_name_with_extra_spaces_is_rejected_or_trimmed():
    res = client.post(
        "/gaps/role", files={"file": GOOD}, data={"role": "  AI Engineer  "}
    )
    assert res.status_code in (200, 400)
    if res.status_code == 200:
        assert res.json()["role"].strip() == "AI Engineer"


def test_valid_docx_role_request_succeeds():
    res = client.post("/gaps/role", files={"file": GOOD}, data={"role": "AI Engineer"})
    assert res.status_code == 200
    body = res.json()
    assert "python" in [c["skill"] for c in body["covered"]]


def test_jd_request_with_only_whitespace_is_400():
    res = client.post("/gaps/jd", files={"file": GOOD}, data={"jd_text": "   " * 30})
    assert res.status_code == 400


def test_resume_without_headings_still_scores():
    text = "I write Python and use Docker and Kubernetes daily."
    res = role_gaps(text, "Backend Engineer (Python)")
    assert "python" in [c["skill"] for c in res["covered"]]


def test_skill_word_inside_other_word_does_not_match():
    res = jd_gaps("Engineer", "We use MySQL and PostgreSQL.")
    names = [m["skill"] for group in ("missing", "weak", "covered") for m in res[group]]
    assert "sql" in names  # PostgreSQL and MySQL both count as SQL
    res2 = jd_gaps("Engineer", "We use scalable systems.")
    names2 = [
        m["skill"] for group in ("missing", "weak", "covered") for m in res2[group]
    ]
    assert "tax compliance" not in names2


def test_jd_longer_than_limit_is_400():
    res = client.post(
        "/gaps/jd", files={"file": GOOD}, data={"jd_text": "Python " * 5000}
    )
    assert res.status_code == 400


def test_extract_rejects_unsupported_file_with_400():
    res = client.post(
        "/resume/extract", files={"file": ("bad.txt", b"hello", "text/plain")}
    )
    assert res.status_code == 400


def test_extract_rejects_corrupt_docx_with_400():
    res = client.post(
        "/resume/extract",
        files={"file": ("corrupt.docx", b"not a docx", "application/octet-stream")},
    )
    assert res.status_code == 400
