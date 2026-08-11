def test_summary_empty(client, auth, cleanup):
    s = client.get("/api/summary", headers=auth).json()
    assert s["total_expenses"] == 0
    assert s["total_income"] == 0
    assert s["balance"] == 0
    assert s["by_category"] == {}
    assert s["monthly"] == []


def test_summary_aggregates(client, auth, cleanup):
    cats = client.get("/api/categories", headers=auth).json()
    food = next(c for c in cats if c["name"] == "Продукты")
    salary = next(c for c in cats if c["name"] == "Зарплата")

    client.post("/api/transactions", headers=auth, json={"amount": 100, "category_id": food["id"]})
    client.post("/api/transactions", headers=auth, json={"amount": 50, "category_id": food["id"]})
    client.post("/api/transactions", headers=auth, json={"amount": 1000, "category_id": salary["id"]})

    s = client.get("/api/summary", headers=auth).json()
    assert s["total_expenses"] == 150
    assert s["total_income"] == 1000
    assert s["balance"] == 850
    assert s["by_category"]["Продукты"] == 150
    assert len(s["monthly"]) == 1


def test_summary_isolation_between_users(client, token, cleanup):
    other = client.post(
        "/api/auth/register", json={"email": "iso@b.com", "password": "password123"}
    ).json()["access_token"]
    client.post("/api/transactions", headers={"Authorization": f"Bearer {other}"}, json={"amount": 999})

    s = client.get("/api/summary", headers={"Authorization": f"Bearer {token}"}).json()
    assert s["total_expenses"] == 0