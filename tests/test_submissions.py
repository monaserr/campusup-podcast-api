STORY = {
    "title": "My First Semester Story",
    "story": "I arrived on campus knowing nobody, and by the end of the "
             "semester I had found my people through the podcast club.",
}


def _submit(client, headers):
    resp = client.post("/api/v1/submissions", headers=headers, json=STORY)
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_member_submits_story_pending(client, member_headers, section):
    body = _submit(client, member_headers)
    assert body["status"] == "pending"
    mine = client.get("/api/v1/submissions/mine", headers=member_headers)
    assert mine.json()["total"] == 1


def test_submission_requires_auth(client):
    assert client.post("/api/v1/submissions", json=STORY).status_code == 401


def test_short_story_validation_error(client, member_headers):
    resp = client.post("/api/v1/submissions", headers=member_headers,
                       json={"title": "Tiny", "story": "too short"})
    assert resp.status_code == 422


def test_admin_approve_flow(client, member_headers, admin_headers):
    submission = _submit(client, member_headers)

    pending = client.get("/api/v1/submissions", headers=admin_headers,
                         params={"status": "pending"})
    assert pending.json()["total"] == 1

    approved = client.post(f"/api/v1/submissions/{submission['id']}/approve",
                           headers=admin_headers,
                           json={"review_note": "Great story, scheduled."})
    assert approved.status_code == 200
    body = approved.json()
    assert body["status"] == "approved"
    assert body["review_note"] == "Great story, scheduled."
    assert body["reviewed_at"] is not None
    assert body["reviewer_id"] is not None

    # Member sees the decision on their own submission.
    mine = client.get("/api/v1/submissions/mine", headers=member_headers)
    assert mine.json()["items"][0]["status"] == "approved"


def test_admin_reject_flow(client, member_headers, admin_headers):
    submission = _submit(client, member_headers)
    rejected = client.post(f"/api/v1/submissions/{submission['id']}/reject",
                           headers=admin_headers,
                           json={"review_note": "Not a fit this season."})
    assert rejected.status_code == 200
    assert rejected.json()["status"] == "rejected"


def test_double_review_conflict(client, member_headers, admin_headers):
    submission = _submit(client, member_headers)
    url = f"/api/v1/submissions/{submission['id']}/approve"
    assert client.post(url, headers=admin_headers, json={}).status_code == 200
    assert client.post(url, headers=admin_headers, json={}).status_code == 409


def test_member_cannot_approve_or_list_all(client, member_headers):
    submission = _submit(client, member_headers)
    assert client.post(f"/api/v1/submissions/{submission['id']}/approve",
                       headers=member_headers, json={}).status_code == 403
    assert client.get("/api/v1/submissions", headers=member_headers).status_code == 403


def test_member_cannot_view_others_submission(client, member_headers, admin_headers, db):
    submission = _submit(client, member_headers)
    # A second member must not see the first member's submission.
    other = client.post("/api/v1/auth/register", json={
        "email": "other@test.demo", "full_name": "Other Student",
        "password": "Password123!",
    })
    other_headers = {"Authorization": f"Bearer {other.json()['access_token']}"}
    resp = client.get(f"/api/v1/submissions/{submission['id']}", headers=other_headers)
    assert resp.status_code == 403
    # Admin can view it.
    assert client.get(f"/api/v1/submissions/{submission['id']}",
                      headers=admin_headers).status_code == 200
