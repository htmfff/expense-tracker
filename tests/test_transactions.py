def test_add_transaction(client, auth, cleanup):
    resp = client.post(
        "/api/transactions",
        headers=auth,
        json={"amount": 1500.5, "note": "продукты"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["amount"] == 1500.5
    assert data["note"] == "продукты"
    assert data["category"] is None


def test_add_transaction_with_category(client, auth, cleanup):
    cats = client.get("/api/categories", headers=auth).json()
    food = next(c for c in cats if c["name"] == "Продукты")
    resp = client.post(
        "/api/transactions",
        headers=auth,
        json={"amount": 200, "category_id": food["id"]},
    )
    assert resp.status_code == 201
    assert resp.json()["category"]["name"] == "Продукты"


def test_add_transaction_foreign_category_rejected(client, auth, cleanup):
    resp = client.post(
        "/api/transactions",
        headers=auth,
        json={"amount": 10, "category_id": 999999},
    )
    assert resp.status_code == 404


def test_list_and_delete_transactions(client, auth, cleanup):
    client.post("/api/transactions", headers=auth, json={"amount": 100})
    client.post("/api/transactions", headers=auth, json={"amount": 50})
    items = client.get("/api/transactions", headers=auth).json()
    assert len(items) == 2

    resp = client.delete(f"/api/transactions/{items[0]['id']}", headers=auth)
    assert resp.status_code == 204
    assert len(client.get("/api/transactions", headers=auth).json()) == 1


def test_delete_foreign_transaction_rejected(client, token, cleanup):
    other = client.post(
        "/api/auth/register", json={"email": "other@b.com", "password": "password123"}
    ).json()["access_token"]
    created = client.post(
        "/api/transactions", headers={"Authorization": f"Bearer {other}"}, json={"amount": 5}
    ).json()
    resp = client.delete(
        f"/api/transactions/{created['id']}", headers={"Authorization": f"Bearer {token}"}
    )
    assert resp.status_code == 404


def test_requires_auth(client, cleanup):
    assert client.get("/api/categories").status_code == 401
    assert client.get("/api/transactions").status_code == 401
    assert client.get("/api/summary").status_code == 401
    assert client.post("/api/transactions", json={"amount": 1}).status_code == 401