def test_add_list_remove_favourite(client, member_headers, episodes):
    episode_id = episodes[0].id
    added = client.post(f"/api/v1/favourites/{episode_id}", headers=member_headers)
    assert added.status_code == 201, added.text
    assert added.json()["episode"]["slug"] == "first-week"

    listed = client.get("/api/v1/favourites", headers=member_headers)
    assert listed.json()["total"] == 1

    removed = client.delete(f"/api/v1/favourites/{episode_id}", headers=member_headers)
    assert removed.status_code == 204
    assert client.get("/api/v1/favourites", headers=member_headers).json()["total"] == 0


def test_duplicate_favourite_conflict(client, member_headers, episodes):
    episode_id = episodes[0].id
    assert client.post(f"/api/v1/favourites/{episode_id}",
                       headers=member_headers).status_code == 201
    assert client.post(f"/api/v1/favourites/{episode_id}",
                       headers=member_headers).status_code == 409


def test_favourite_missing_episode_404(client, member_headers):
    assert client.post("/api/v1/favourites/99999",
                       headers=member_headers).status_code == 404


def test_favourites_require_auth(client, episodes):
    assert client.get("/api/v1/favourites").status_code == 401
    assert client.post(f"/api/v1/favourites/{episodes[0].id}").status_code == 401


def test_favourites_are_per_user(client, member_headers, admin_headers, episodes):
    client.post(f"/api/v1/favourites/{episodes[0].id}", headers=member_headers)
    assert client.get("/api/v1/favourites",
                      headers=admin_headers).json()["total"] == 0


def test_queue_add_list_remove_in_order(client, member_headers, episodes):
    first, second = episodes[1].id, episodes[0].id
    assert client.post(f"/api/v1/queue/{first}",
                       headers=member_headers).status_code == 201
    assert client.post(f"/api/v1/queue/{second}",
                       headers=member_headers).status_code == 201

    listed = client.get("/api/v1/queue", headers=member_headers)
    body = listed.json()
    assert body["total"] == 2
    assert [i["episode_id"] for i in body["items"]] == [first, second]
    assert [i["position"] for i in body["items"]] == [1, 2]

    assert client.post(f"/api/v1/queue/{first}",
                       headers=member_headers).status_code == 409
    assert client.delete(f"/api/v1/queue/{first}",
                         headers=member_headers).status_code == 204
    assert client.get("/api/v1/queue",
                      headers=member_headers).json()["total"] == 1
