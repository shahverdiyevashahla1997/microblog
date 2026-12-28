def test_get_my_profile(client, seed_users):
    resp = client.get("/api/users/me", headers={"api-key": "test-alice"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["result"] is True
    assert data["user"]["name"] == "Alice"
    assert "followers" in data["user"]
    assert "following" in data["user"]


def test_get_user_profile(client, seed_users):
    bob_id = seed_users["bob"].id
    resp = client.get(f"/api/users/{bob_id}", headers={"api-key": "test-alice"})
    assert resp.status_code == 200
    assert resp.json()["user"]["name"] == "Bob"


def test_get_nonexistent_user(client, seed_users):
    resp = client.get("/api/users/999", headers={"api-key": "test-alice"})
    assert resp.status_code == 404


def test_my_profile_invalid_api_key(client, seed_users):
    resp = client.get("/api/users/me", headers={"api-key": "wrong"})
    assert resp.status_code == 401


def test_profile_followers_list(client, seed_users):
    alice_id = seed_users["alice"].id

    client.post(
        f"/api/users/{alice_id}/follow",
        headers={"api-key": "test-bob"},
    )
    resp = client.get("/api/users/me", headers={"api-key": "test-alice"})
    followers = resp.json()["user"]["followers"]
    assert len(followers) == 1
    assert followers[0]["name"] == "Bob"


def test_profile_following_list(client, seed_users):
    bob_id = seed_users["bob"].id

    client.post(
        f"/api/users/{bob_id}/follow",
        headers={"api-key": "test-alice"},
    )
    resp = client.get("/api/users/me", headers={"api-key": "test-alice"})
    following = resp.json()["user"]["following"]
    assert len(following) == 1
    assert following[0]["name"] == "Bob"
