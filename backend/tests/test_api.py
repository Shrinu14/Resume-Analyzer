from fastapi.testclient import TestClient

from src.app.api import app

client = TestClient(app)

RESUME_TEXT = (
    "Jane Doe\n"
    "PROFILE Engineer with 3 years of experience building Python services.\n"
    "SKILLS Python, Kafka, Docker, Terraform\n"
    "PROFESSIONAL EXPERIENCE\n"
    "Software Engineer\n"
    "• Built an event pipeline on Kafka serving 2 million events a day.\n"
    "• Containerised services with Docker and shipped them to AWS.\n"
    "EDUCATION\n"
    "B.E. Computer Science\n"
)


def _resume_upload():
    """A real .docx built in memory, so the endpoints run the same parser as uploads."""
    import io
    from docx import Document

    doc = Document()
    for line in RESUME_TEXT.splitlines():
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    return (
        "resume.docx",
        buf.getvalue(),
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


def test_roles_endpoint_lists_profiles():
    res = client.get("/gaps/roles")
    assert res.status_code == 200
    assert "AI Engineer" in res.json()["roles"]


def test_role_gap_endpoint_returns_three_groups():
    res = client.post(
        "/gaps/role",
        files={"file": _resume_upload()},
        data={"role": "Backend Engineer (Python)"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["mode"] == "role"
    assert {"missing", "weak", "covered", "coverage"} <= body.keys()


def test_unknown_role_is_400():
    res = client.post(
        "/gaps/role", files={"file": _resume_upload()}, data={"role": "Astronaut"}
    )
    assert res.status_code == 400


def test_jd_gap_endpoint_flags_repeated_terms():
    jd = (
        "Kafka and Kubernetes engineer. "
        "You will run Kafka clusters and Kubernetes at scale."
    )
    res = client.post(
        "/gaps/jd", files={"file": _resume_upload()}, data={"jd_text": jd}
    )
    assert res.status_code == 200
    body = res.json()
    priorities = {m["skill"]: m["priority"] for m in body["missing"] + body["weak"]}
    assert priorities["kubernetes"] == "high"
    assert "kafka" in [c["skill"] for c in body["covered"]]
    assert "kafka" not in priorities


def test_short_jd_is_400():
    res = client.post(
        "/gaps/jd", files={"file": _resume_upload()}, data={"jd_text": "too short"}
    )
    assert res.status_code == 400
