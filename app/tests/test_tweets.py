def test_create_tweet(client, seed_users):
    resp = client.post(
        "/api/tweets",
        json={"tweet_data": "Hello world!", "tweet_media_ids": []},
        headers={"api-key": "test-alice"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["result"] is True
    assert "tweet_id" in data


def test_create_tweet_no_media_ids(client, seed_users):
    resp = client.post(
        "/api/tweets",
        json={"tweet_data": "No media here"},
        headers={"api-key": "test-alice"},
    )
    assert resp.status_code == 200
    assert resp.json()["result"] is True


def test_create_tweet_invalid_api_key(client, seed_users):
    resp = client.post(
        "/api/tweets",
        json={"tweet_data": "Should fail"},
        headers={"api-key": "wrong-key"},
    )
    assert resp.status_code == 401


def test_delete_own_tweet(client, seed_users):
    create = client.post(
        "/api/tweets",
        json={"tweet_data": "To be deleted"},
        headers={"api-key": "test-alice"},
    )
    tweet_id = create.json()["tweet_id"]
    resp = client.delete(
        f"/api/tweets/{tweet_id}", headers={"api-key": "test-alice"}
    )
    assert resp.status_code == 200
    assert resp.json()["result"] is True


def test_delete_other_user_tweet(client, seed_users):
    create = client.post(
        "/api/tweets",
        json={"tweet_data": "Alice's tweet"},
        headers={"api-key": "test-alice"},
    )
    tweet_id = create.json()["tweet_id"]
    resp = client.delete(
        f"/api/tweets/{tweet_id}", headers={"api-key": "test-bob"}
    )
    assert resp.status_code == 403


def test_delete_nonexistent_tweet(client, seed_users):
    resp = client.delete(
        "/api/tweets/9999", headers={"api-key": "test-alice"}
    )
    assert resp.status_code == 404


def test_get_feed_empty(client, seed_users):
    resp = client.get("/api/tweets", headers={"api-key": "test-alice"})
    assert resp.status_code == 200
    assert resp.json()["tweets"] == []


def test_get_feed_with_tweets(client, seed_users):
    alice_id = seed_users["alice"].id
    client.post(
        f"/api/users/{alice_id}/follow",
        headers={"api-key": "test-bob"},
    )
    client.post(
        "/api/tweets",
        json={"tweet_data": "First tweet"},
        headers={"api-key": "test-alice"},
    )
    client.post(
        "/api/tweets",
        json={"tweet_data": "Second tweet"},
        headers={"api-key": "test-alice"},
    )
    resp = client.get("/api/tweets", headers={"api-key": "test-bob"})
    assert resp.status_code == 200
    tweets = resp.json()["tweets"]
    assert len(tweets) == 2
    assert tweets[0]["author"]["name"] == "Alice"
