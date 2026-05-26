from app.crypto import decrypt_json, encrypt_json


def test_roundtrip():
    data = {"access_token": "abc", "refresh_token": "def", "scope": "x"}
    ct = encrypt_json(data)
    assert ct and ct != data
    assert decrypt_json(ct) == data


def test_decrypt_empty():
    assert decrypt_json("") == {}
