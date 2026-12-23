"""The public demo must start on a fresh install (empty database, no AI key).

Before this test existed, "Try the demo" returned 503 "No saved analysis available" until the photo
model had run at least once. The seed now stores one saved sample analysis, labelled as sample data.
"""
from conftest import client


def test_demo_session_starts_and_labels_sample_data():
    c = client()
    # 1. Start a demo session the same way the web app's "Try the demo" button does.
    r = c.post("/demo/sessions")
    assert r.status_code == 201, r.text
    body = r.json()
    c.headers["Authorization"] = "Bearer " + body["token"]

    # 2. The ready-to-estimate job has the copied photo findings waiting for review.
    ready = body["jobs"]["ready_to_estimate"]
    review = c.get(f"/visits/{ready['visit_id']}/review")
    assert review.status_code == 200, review.text
    cands = review.json()["candidates"]
    assert cands, "demo job has no photo findings"

    # 3. Every finding says where it came from. On a fresh install that is the sample, never a new model call.
    for cand in cands:
        saved = cand.get("saved_analysis") or {}
        assert saved.get("label") in ("Saved analysis", "Sample analysis")
        if saved.get("label") == "Sample analysis":
            assert saved.get("sample_data") is True
            assert "Sample data" in saved.get("note", "")
