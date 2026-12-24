def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_register_creates_member_and_returns_token(client):
    resp = client.post("/api/v1/auth/register", json={
        "email": "new@test.demo", "full_name": "New Student",
        "password": "Password123!",
    })
    assert resp.status_code == 201
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert body["user"]["role"] == "member"
    assert body["access_token"]


def test_register_duplicate_email_conflict(client):
    payload = {"email": "dup@test.demo", "full_name": "Dup User",
               "password": "Password123!"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    resp = client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 409
    assert resp.json()["error"]["code"] == "conflict"


def test_register_short_password_validation_error(client):
    resp = client.post("/api/v1/auth/register", json={
        "email": "short@test.demo", "full_name": "Short Pass", "password": "123",
    })
    assert resp.status_code == 422
    assert resp.json()["error"]["code"] == "validation_error"


def test_login_and_me(client, member):
    user, headers = member
    resp = client.get("/api/v1/auth/me", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == user.email
    assert resp.json()["role"] == "member"


def test_login_wrong_password_unauthorized(client, member):
    resp = client.post("/api/v1/auth/login", json={
        "email": "member@test.demo", "password": "WrongPassword1",
    })
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "unauthorized"


def test_me_without_token_unauthorized(client):
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401


def test_me_with_bad_token_unauthorized(client):
    resp = client.get("/api/v1/auth/me",
                      headers={"Authorization": "Bearer not-a-real-token"})
    assert resp.status_code == 401


def test_member_cannot_create_section(client, member_headers):
    resp = client.post("/api/v1/sections", headers=member_headers, json={
        "name": "Hacked Section", "slug": "hacked-section",
    })
    assert resp.status_code == 403
    assert resp.json()["error"]["code"] == "forbidden"


def test_admin_can_create_section(client, admin_headers):
    resp = client.post("/api/v1/sections", headers=admin_headers, json={
        "name": "Careers", "slug": "careers", "description": "Career talk",
    })
    assert resp.status_code == 201
    assert resp.json()["slug"] == "careers"
