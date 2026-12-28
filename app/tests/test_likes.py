def test_like_tweet(client, seed_users):
    create = client.post(
        "/api/tweets",
        json={"tweet_data": "Like me!"},
        headers={"api-key": "test-alice"},
    )
    tweet_id = create.json()["tweet_id"]

    resp = client.post(
        f"/api/tweets/{tweet_id}/likes", headers={"api-key": "test-bob"}
    )
    assert resp.status_code == 200
    assert resp.json()["result"] is True


def test_like_tweet_already_liked(client, seed_users):
    create = client.post(
        "/api/tweets",
        json={"tweet_data": "Like me twice!"},
        headers={"api-key": "test-alice"},
    )
    tweet_id = create.json()["tweet_id"]

    client.post(f"/api/tweets/{tweet_id}/likes", headers={"api-key": "test-bob"})
    resp = client.post(
        f"/api/tweets/{tweet_id}/likes", headers={"api-key": "test-bob"}
    )
    assert resp.status_code == 200


def test_unlike_tweet(client, seed_users):
    create = client.post(
        "/api/tweets",
        json={"tweet_data": "Unlike me"},
        headers={"api-key": "test-alice"},
    )
    tweet_id = create.json()["tweet_id"]

    client.post(f"/api/tweets/{tweet_id}/likes", headers={"api-key": "test-bob"})
    resp = client.delete(
        f"/api/tweets/{tweet_id}/likes", headers={"api-key": "test-bob"}
    )
    assert resp.status_code == 200
    assert resp.json()["result"] is True


def test_unlike_not_liked(client, seed_users):
    create = client.post(
        "/api/tweets",
        json={"tweet_data": "Never liked"},
        headers={"api-key": "test-alice"},
    )
    tweet_id = create.json()["tweet_id"]

    resp = client.delete(
        f"/api/tweets/{tweet_id}/likes", headers={"api-key": "test-bob"}
    )
    assert resp.status_code == 200


def test_like_nonexistent_tweet(client, seed_users):
    resp = client.post(
        "/api/tweets/9999/likes", headers={"api-key": "test-bob"}
    )
    assert resp.status_code == 404


def test_unlike_nonexistent_tweet(client, seed_users):
    resp = client.delete(
        "/api/tweets/9999/likes", headers={"api-key": "test-bob"}
    )
    assert resp.status_code == 404


def test_like_shown_in_feed(client, seed_users):
    alice_id = seed_users["alice"].id
    client.post(
        f"/api/users/{alice_id}/follow",
        headers={"api-key": "test-bob"},
    )
    create = client.post(
        "/api/tweets",
        json={"tweet_data": "Feed with likes"},
        headers={"api-key": "test-alice"},
    )
    tweet_id = create.json()["tweet_id"]
    client.post(f"/api/tweets/{tweet_id}/likes", headers={"api-key": "test-bob"})

    resp = client.get("/api/tweets", headers={"api-key": "test-bob"})
    tweets = resp.json()["tweets"]
    assert len(tweets) == 1
    assert len(tweets[0]["likes"]) == 1
    assert tweets[0]["likes"][0]["name"] == "Bob"
