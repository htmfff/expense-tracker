def test_register_and_login(client, cleanup):
    reg = client.post("/api/auth/register", json={"email": "a@b.com", "password": "password123"})
    assert reg.status_code == 201
    assert reg.json()["token_type"] == "bearer"
    assert reg.json()["access_token"]

    login = client.post("/api/auth/login", json={"email": "a@b.com", "password": "password123"})
    assert login.status_code == 200
    assert login.json()["access_token"]


def test_register_duplicate_email(client, cleanup):
    payload = {"email": "dup@b.com", "password": "password123"}
    assert client.post("/api/auth/register", json=payload).status_code == 201
    assert client.post("/api/auth/register", json=payload).status_code == 409


def test_login_wrong_password(client, cleanup):
    client.post("/api/auth/register", json={"email": "w@b.com", "password": "password123"})
    resp = client.post("/api/auth/login", json={"email": "w@b.com", "password": "wrong"})
    assert resp.status_code == 401


def test_register_short_password(client, cleanup):
    resp = client.post("/api/auth/register", json={"email": "s@b.com", "password": "short"})
    assert resp.status_code == 422


def test_register_creates_default_categories(client, token, cleanup):
    resp = client.get("/api/categories", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    names = {c["name"]: c["kind"] for c in resp.json()}
    assert names.get("Зарплата") == "income"
    assert names.get("Продукты") == "expense"
    assert len(resp.json()) >= 4