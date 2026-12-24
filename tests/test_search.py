def test_search_by_title(client, episodes):
    resp = client.get("/api/v1/episodes", params={"q": "clubs"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 1
    assert body["items"][0]["slug"] == "student-clubs"


def test_search_no_results(client, episodes):
    resp = client.get("/api/v1/episodes", params={"q": "zzzz-nothing"})
    assert resp.json()["total"] == 0
    assert resp.json()["items"] == []


def test_filter_by_section_id(client, episodes, section):
    resp = client.get("/api/v1/episodes", params={"section_id": section.id})
    body = resp.json()
    assert body["total"] == 2
    assert all(i["section_id"] == section.id for i in body["items"])


def test_filter_by_section_slug(client, episodes):
    resp = client.get("/api/v1/episodes", params={"section_slug": "study-skills"})
    body = resp.json()
    assert body["total"] == 1
    assert body["items"][0]["slug"] == "study-notes"


def test_sort_by_popular(client, episodes):
    resp = client.get("/api/v1/episodes", params={"sort": "popular"})
    plays = [i["play_count"] for i in resp.json()["items"]]
    assert plays == sorted(plays, reverse=True)
    assert resp.json()["items"][0]["slug"] == "study-notes"


def test_sort_by_duration_asc(client, episodes):
    resp = client.get("/api/v1/episodes", params={"sort": "duration_asc"})
    durations = [i["duration_seconds"] for i in resp.json()["items"]]
    assert durations == sorted(durations)


def test_sort_by_title(client, episodes):
    resp = client.get("/api/v1/episodes", params={"sort": "title"})
    titles = [i["title"] for i in resp.json()["items"]]
    assert titles == sorted(titles)


def test_invalid_sort_validation_error(client, episodes):
    resp = client.get("/api/v1/episodes", params={"sort": "random"})
    assert resp.status_code == 422
