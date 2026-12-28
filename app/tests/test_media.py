import io


def test_upload_media(client, seed_users):
    fake_file = io.BytesIO(b"fake image data")
    resp = client.post(
        "/api/medias",
        files={"file": ("test.png", fake_file, "image/png")},
        headers={"api-key": "test-alice"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["result"] is True
    assert "media_id" in data


def test_upload_media_invalid_api_key(client, seed_users):
    fake_file = io.BytesIO(b"fake image data")
    resp = client.post(
        "/api/medias",
        files={"file": ("test.png", fake_file, "image/png")},
        headers={"api-key": "wrong-key"},
    )
    assert resp.status_code == 401


def test_upload_media_and_attach_to_tweet(client, seed_users):
    fake_file = io.BytesIO(b"fake image data")
    upload = client.post(
        "/api/medias",
        files={"file": ("photo.png", fake_file, "image/png")},
        headers={"api-key": "test-alice"},
    )
    media_id = upload.json()["media_id"]

    resp = client.post(
        "/api/tweets",
        json={"tweet_data": "Tweet with image", "tweet_media_ids": [media_id]},
        headers={"api-key": "test-alice"},
    )
    assert resp.status_code == 200
    assert resp.json()["result"] is True


def test_upload_no_file(client, seed_users):
    resp = client.post("/api/medias", headers={"api-key": "test-alice"})
    assert resp.status_code == 422
