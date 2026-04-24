# backend/tests/test_chat.py
from unittest.mock import patch
from models import User
from routers.auth import create_jwt

VALID_AGENT = "deal-sourcer"

def authed(client, db):
    user = User(email="investor@test.com", name="Investor", google_id="ggg1", avatar_url=None)
    db.add(user)
    db.commit()
    token = create_jwt(str(user.id))
    client.cookies.set("access_token", token)
    return client, user

def test_chat_unauthenticated(client):
    response = client.post(f"/chat/{VALID_AGENT}", json={"message": "hello"})
    assert response.status_code == 401

def test_chat_unknown_agent(client, db):
    c, _ = authed(client, db)
    response = c.post("/chat/nonexistent-agent", json={"message": "hi"})
    assert response.status_code == 422

def test_list_conversations_empty(client, db):
    c, _ = authed(client, db)
    response = c.get(f"/chat/{VALID_AGENT}/conversations")
    assert response.status_code == 200
    assert response.json() == []

def test_chat_creates_conversation(client, db):
    c, user = authed(client, db)
    async def fake_stream(*args, **kwargs):
        yield "Hello from agent"
    async def fake_stream_with_tools(*args, **kwargs):
        yield {"type": "text", "text": "Hello from agent with tools"}
    with patch("routers.chat.stream_agent_response", side_effect=fake_stream):
        with patch("routers.chat.stream_agent_response_with_tools", side_effect=fake_stream_with_tools):
            with patch("routers.chat.load_skill", return_value="system prompt"):
                response = c.post(
                    f"/chat/{VALID_AGENT}",
                    json={"message": "find me deals"},
                )
    assert response.status_code == 200
    from models import Conversation
    convs = db.query(Conversation).filter_by(user_id=user.id).all()
    assert len(convs) == 1
    assert convs[0].agent_name == VALID_AGENT
