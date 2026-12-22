import app.main as main_mod
from conftest import png_bytes

ALICE = {"Authorization": "Bearer tok-alice"}
BOB = {"Authorization": "Bearer tok-bob"}


def upload(name="photo.png", data=None, ctype="image/png"):
    return {"file": (name, data if data is not None else png_bytes(), ctype)}


def test_health_reports_both_models(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["models"] == {"ai_detector": True, "edit_detector": True}


def test_anonymous_ai_scan_returns_result_and_saves_nothing(client, db):
    r = client.post("/predict/ai", files=upload())
    assert r.status_code == 200
    body = r.json()
    assert body["label"] == "AI Generated"          # fake XGB gives 0.9
    assert body["saved"] is False
    assert db.rows == []


def test_signed_in_scan_is_saved_under_token_user_not_client_user(client, db):
    # A forged ?user_id must be ignored; ownership comes from the token only.
    r = client.post("/predict/ai?user_id=user-bob", files=upload(), headers=ALICE)
    assert r.status_code == 200
    assert r.json()["saved"] is True
    assert len(db.rows) == 1
    row = db.rows[0]
    assert row["user_id"] == "user-alice"
    assert row["scan_type"] == "ai"
    assert row["result"] == "AI Generated"
    assert row["file_name"] == "photo.png"


def test_edit_scan_label_and_storage(client, db):
    r = client.post("/predict/edit", files=upload(), headers=ALICE)
    body = r.json()
    assert body["label"] == "Original Image"        # fake XGB gives 0.2
    assert db.rows[0]["scan_type"] == "edit"
    assert db.rows[0]["result"] == "Original Image"


def test_unsupported_content_type_rejected(client):
    r = client.post("/predict/ai", files=upload("notes.txt", b"hello", "text/plain"))
    assert r.status_code == 415


def test_unreadable_image_rejected(client):
    r = client.post("/predict/ai", files=upload("fake.jpg", b"not an image", "image/jpeg"))
    assert r.status_code == 400


def test_oversized_upload_rejected(client):
    big = b"\x89PNG" + b"0" * (10 * 1024 * 1024 + 10)
    r = client.post("/predict/ai", files=upload("big.png", big, "image/png"))
    assert r.status_code == 413


def test_missing_model_returns_503_not_a_fake_result(client, db):
    main_mod.ai_detector.xgb = None
    r = client.post("/predict/ai", files=upload(), headers=ALICE)
    assert r.status_code == 503
    assert "label" not in r.json()
    assert db.rows == []


def test_failed_history_write_still_returns_result(client, db):
    db.fail_insert = True
    r = client.post("/predict/ai", files=upload(), headers=ALICE)
    assert r.status_code == 200
    assert r.json()["saved"] is False


def test_history_requires_sign_in(client):
    assert client.get("/history").status_code == 401
    assert client.get("/history", headers={"Authorization": "Bearer junk"}).status_code == 401


def test_history_returns_only_callers_rows(client):
    client.post("/predict/ai", files=upload("a.png"), headers=ALICE)
    client.post("/predict/edit", files=upload("b.png"), headers=BOB)
    r = client.get("/history", headers=ALICE)
    names = [row["file_name"] for row in r.json()["history"]]
    assert names == ["a.png"]


def test_one_scan_writes_exactly_one_row(client, db):
    client.post("/predict/ai", files=upload(), headers=ALICE)
    assert len(db.rows) == 1


def test_cannot_delete_another_users_item(client, db):
    client.post("/predict/ai", files=upload("bobs.png"), headers=BOB)
    bob_id = db.rows[0]["id"]
    r = client.delete(f"/history/{bob_id}", headers=ALICE)
    assert r.status_code == 404
    assert len(db.rows) == 1


def test_can_delete_own_item(client, db):
    client.post("/predict/ai", files=upload(), headers=ALICE)
    item_id = db.rows[0]["id"]
    assert client.delete(f"/history/{item_id}", headers=ALICE).status_code == 200
    assert db.rows == []


def test_delete_requires_sign_in(client, db):
    client.post("/predict/ai", files=upload(), headers=ALICE)
    item_id = db.rows[0]["id"]
    assert client.delete(f"/history/{item_id}").status_code == 401
    assert len(db.rows) == 1


def test_old_post_history_route_is_gone(client):
    r = client.post("/history", json={"user_id": "user-bob", "file_name": "x",
                                      "scan_type": "ai", "result": "x"})
    assert r.status_code == 405
