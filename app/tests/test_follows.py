def test_follow_user(client, seed_users):
    resp = client.post(
        f"/api/users/{seed_users['bob'].id}/follow",
        headers={"api-key": "test-alice"},
    )
    assert resp.status_code == 200
    assert resp.json()["result"] is True


def test_follow_already_following(client, seed_users):
    bob_id = seed_users["bob"].id
    client.post(
        f"/api/users/{bob_id}/follow",
        headers={"api-key": "test-alice"},
    )
    resp = client.post(
        f"/api/users/{bob_id}/follow",
        headers={"api-key": "test-alice"},
    )
    assert resp.status_code == 200


def test_unfollow_user(client, seed_users):
    bob_id = seed_users["bob"].id
    client.post(
        f"/api/users/{bob_id}/follow",
        headers={"api-key": "test-alice"},
    )
    resp = client.delete(
        f"/api/users/{bob_id}/follow",
        headers={"api-key": "test-alice"},
    )
    assert resp.status_code == 200
    assert resp.json()["result"] is True


def test_unfollow_not_following(client, seed_users):
    resp = client.delete(
        f"/api/users/{seed_users['bob'].id}/follow",
        headers={"api-key": "test-alice"},
    )
    assert resp.status_code == 200


def test_follow_nonexistent_user(client, seed_users):
    resp = client.post(
        "/api/users/999/follow",
        headers={"api-key": "test-alice"},
    )
    assert resp.status_code == 404


def test_follow_shows_in_profile(client, seed_users):
    bob_id = seed_users["bob"].id
    client.post(
        f"/api/users/{bob_id}/follow",
        headers={"api-key": "test-alice"},
    )
    resp = client.get(
        "/api/users/me",
        headers={"api-key": "test-alice"},
    )
    following = resp.json()["user"]["following"]
    assert len(following) == 1
    assert following[0]["name"] == "Bob"
