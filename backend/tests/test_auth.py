# backend/tests/test_auth.py
from models import User
from routers.auth import create_jwt

def test_google_redirect(client):
    response = client.get("/auth/google")
    assert response.status_code == 302
    assert "accounts.google.com" in response.headers["location"]

def test_me_unauthenticated(client):
    response = client.get("/auth/me")
    assert response.status_code == 401

def test_me_with_valid_token(client, db):
    user = User(email="u@test.com", name="U", google_id="g99", avatar_url=None)
    db.add(user)
    db.commit()
    token = create_jwt(str(user.id))
    client.cookies.set("access_token", token)
    response = client.get("/auth/me")
    assert response.status_code == 200
    assert response.json()["email"] == "u@test.com"
