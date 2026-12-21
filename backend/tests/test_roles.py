from fastapi.testclient import TestClient

from src.app.api import app
from src.app.gaps import role_gaps
from src.app.roles import ROLE_CATALOG, ROLE_PROFILES
from src.app.skills import SKILL_ALIASES

client = TestClient(app)

ACCOUNTANT_RESUME = """Priya Shah
PROFILE Chartered accountant with experience in finance operations.
SKILLS Tally, Excel, GST, TDS, Accounting, Bookkeeping
WORK HISTORY
Accountant, Sharma & Co
- Prepared monthly financial reporting and month-end close.
- Performed bank reconciliation and accounts payable processing for 40 vendors.
- Filed GST and TDS returns on time, with zero penalties.
EDUCATION
B.Com
"""


def test_every_role_skill_is_in_the_vocabulary():
    unknown = {
        skill: role
        for role, skills in ROLE_PROFILES.items()
        for skill in skills
        if skill not in SKILL_ALIASES
    }
    assert unknown == {}


def test_role_names_are_unique():
    names = [name for _, roles in ROLE_CATALOG for name, _ in roles]
    assert len(names) == len(set(names))


def test_catalogue_covers_non_tech_categories():
    categories = [name for name, _ in ROLE_CATALOG]
    for expected in [
        "Sales & Business Development",
        "Healthcare",
        "Education",
        "Finance & Accounting",
        "Hospitality & Retail",
    ]:
        assert expected in categories


def test_every_role_has_a_reasonable_profile():
    for role, skills in ROLE_PROFILES.items():
        assert 4 <= len(skills) <= 20, role
        assert len(skills) == len(set(skills)), role


def test_roles_endpoint_returns_categories():
    body = client.get("/gaps/roles").json()
    assert len(body["categories"]) == len(ROLE_CATALOG)
    flat = [r for c in body["categories"] for r in c["roles"]]
    assert set(flat) == set(body["roles"])


def test_accountant_resume_scores_well_for_accountant_role():
    res = role_gaps(ACCOUNTANT_RESUME, "Accountant")
    covered = [c["skill"] for c in res["covered"]]
    assert "reconciliation" in covered
    assert "tax compliance" in covered
    assert res["coverage"] >= 60


def test_accountant_resume_has_clear_gaps_for_sales_role():
    res = role_gaps(ACCOUNTANT_RESUME, "Sales Executive")
    missing = [m["skill"] for m in res["missing"]]
    assert "lead generation" in missing
    assert "crm" in missing


def test_work_history_heading_counts_as_experience():
    res = role_gaps(ACCOUNTANT_RESUME, "Accountant")
    assert "accounts payable" in [c["skill"] for c in res["covered"]]


def test_every_role_runs_on_any_resume():
    for role in ROLE_PROFILES:
        res = role_gaps(ACCOUNTANT_RESUME, role)
        total = len(res["missing"]) + len(res["weak"]) + len(res["covered"])
        assert total == len(ROLE_PROFILES[role]), role
        assert 0 <= res["coverage"] <= 100, role
