def test_list_episodes_paginated_and_published_only(client, episodes):
    resp = client.get("/api/v1/episodes", params={"page": 1, "page_size": 2})
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 3  # unpublished draft excluded
    assert body["page"] == 1
    assert body["pages"] == 2
    assert len(body["items"]) == 2
    assert all(item["is_published"] for item in body["items"])
    assert body["items"][0]["section"]["slug"] in {"campus-life", "study-skills"}


def test_get_episode(client, episodes):
    resp = client.get(f"/api/v1/episodes/{episodes[0].id}")
    assert resp.status_code == 200
    assert resp.json()["slug"] == "first-week"


def test_get_missing_episode_404(client):
    resp = client.get("/api/v1/episodes/99999")
    assert resp.status_code == 404
    assert resp.json()["error"]["code"] == "not_found"


def test_admin_episode_crud(client, admin_headers, section):
    created = client.post("/api/v1/episodes", headers=admin_headers, json={
        "title": "New Episode Title", "slug": "new-episode",
        "description": "A brand new episode description.",
        "duration_seconds": 1500, "section_id": section.id,
    })
    assert created.status_code == 201, created.text
    episode_id = created.json()["id"]

    updated = client.put(f"/api/v1/episodes/{episode_id}", headers=admin_headers,
                         json={"title": "Renamed Episode Title"})
    assert updated.status_code == 200
    assert updated.json()["title"] == "Renamed Episode Title"

    deleted = client.delete(f"/api/v1/episodes/{episode_id}", headers=admin_headers)
    assert deleted.status_code == 204
    assert client.get(f"/api/v1/episodes/{episode_id}").status_code == 404


def test_member_cannot_create_episode(client, member_headers, section):
    resp = client.post("/api/v1/episodes", headers=member_headers, json={
        "title": "Member Episode", "slug": "member-episode",
        "description": "Members must not publish episodes.",
        "duration_seconds": 900, "section_id": section.id,
    })
    assert resp.status_code == 403


def test_create_episode_duplicate_slug_conflict(client, admin_headers, episodes, section):
    resp = client.post("/api/v1/episodes", headers=admin_headers, json={
        "title": "Duplicate Slug Episode", "slug": "first-week",
        "description": "Slug already taken by another episode.",
        "duration_seconds": 900, "section_id": section.id,
    })
    assert resp.status_code == 409


def test_create_episode_unknown_section_404(client, admin_headers):
    resp = client.post("/api/v1/episodes", headers=admin_headers, json={
        "title": "Orphan Episode", "slug": "orphan-episode",
        "description": "Section does not exist for this episode.",
        "duration_seconds": 900, "section_id": 99999,
    })
    assert resp.status_code == 404


def test_sections_list_and_delete_guard(client, admin_headers, episodes, section):
    resp = client.get("/api/v1/sections")
    assert resp.status_code == 200
    assert resp.json()["total"] == 2
    # Section with episodes cannot be deleted.
    blocked = client.delete(f"/api/v1/sections/{section.id}", headers=admin_headers)
    assert blocked.status_code == 409
