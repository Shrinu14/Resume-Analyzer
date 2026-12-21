from fastapi.testclient import TestClient

from src.app import careers
from src.app.api import app

client = TestClient(app)
TIERS = {1, 2, 3, 4}


def test_every_qualification_has_jobs_and_valid_tiers():
    for q in careers.QUALIFICATIONS:
        assert q["jobs"], q["id"]
        for job in q["jobs"]:
            assert job["earning"] in TIERS, (q["id"], job["title"])
            assert job["balance"] in TIERS, (q["id"], job["title"])
            assert job["title"] and job["sector"] and job["note"], q["id"]


def test_qualification_ids_are_unique():
    ids = [q["id"] for q in careers.QUALIFICATIONS]
    assert len(ids) == len(set(ids))


def test_every_qualification_has_entry_and_study_guidance():
    for q in careers.QUALIFICATIONS:
        assert q["entry_path"] and q["further_study"] and q["summary"], q["id"]


def test_hotel_management_query_finds_hotel_course_first():
    results = careers.search("hotel management")
    assert results[0]["id"] == "hotel"
    titles = [j["title"] for j in results[0]["jobs"]]
    assert any("Hotel" in t or "Chef" in t or "Revenue" in t for t in titles)


def test_engineering_query_returns_engineering_courses():
    ids = [r["id"] for r in careers.search("engineering", limit=10)]
    assert {"btech-cs", "btech-ece", "btech-mech", "btech-civil"} <= set(ids)


def test_mba_query_finds_mba():
    assert careers.search("MBA")[0]["id"] == "mba"


def test_ca_query_does_not_match_career_or_cancer():
    assert careers.search("career in cancer research") == []
    assert careers.search("what about CA")[0]["id"] == "ca"


def test_unknown_query_returns_nothing():
    assert careers.search("xyzzy") == []
    assert careers.search("") == []


def test_wealth_priority_sorts_by_earning_first():
    jobs = careers.guide("mba", "wealth")["jobs"]
    earnings = [j["earning"] for j in jobs]
    assert earnings == sorted(earnings, reverse=True)


def test_balance_priority_sorts_by_balance_first():
    jobs = careers.guide("mba", "balance")["jobs"]
    balances = [j["balance"] for j in jobs]
    assert balances == sorted(balances, reverse=True)


def test_guide_includes_labels_and_disclaimer():
    guide = careers.guide("nursing")
    assert guide["disclaimer"].startswith("These are general tiers")
    assert all(j["earning_label"] and j["balance_label"] for j in guide["jobs"])


def test_invalid_priority_is_rejected():
    try:
        careers.guide("mba", "fame")
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def test_rank_wealth_puts_top_earners_first():
    top = careers.rank_careers("wealth", limit=3)
    assert all(j["earning"] == 4 for j in top[:1])


def test_api_qualifications_endpoint():
    body = client.get("/careers/qualifications").json()
    assert len(body["qualifications"]) == len(careers.QUALIFICATIONS)


def test_api_search_endpoint():
    body = client.get("/careers/search", params={"q": "hotel management"}).json()
    assert body["results"][0]["id"] == "hotel"


def test_api_guide_endpoint_and_errors():
    assert (
        client.get("/careers/guide/hotel", params={"priority": "balance"}).status_code
        == 200
    )
    assert client.get("/careers/guide/unknown-course").status_code == 404
    assert (
        client.get("/careers/guide/hotel", params={"priority": "fame"}).status_code
        == 400
    )


def test_api_rank_endpoint():
    res = client.get("/careers/rank", params={"priority": "balance", "limit": 5})
    assert res.status_code == 200
    assert len(res.json()["results"]) == 5
