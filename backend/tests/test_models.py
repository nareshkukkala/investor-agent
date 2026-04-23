# backend/tests/test_models.py
from models import User, Conversation, Message, FormResult

def test_create_user(db):
    user = User(email="test@example.com", name="Test User", google_id="g123", avatar_url=None)
    db.add(user)
    db.commit()
    db.refresh(user)
    assert user.id is not None
    assert user.email == "test@example.com"

def test_create_conversation_with_messages(db):
    user = User(email="a@b.com", name="A", google_id="g1", avatar_url=None)
    db.add(user)
    db.commit()
    conv = Conversation(user_id=user.id, agent_name="deal-sourcer", title="Test run")
    db.add(conv)
    db.commit()
    msg = Message(conversation_id=conv.id, role="user", content="Hello")
    db.add(msg)
    db.commit()
    db.refresh(conv)
    assert len(conv.messages) == 1
    assert conv.messages[0].content == "Hello"

def test_create_form_result(db):
    user = User(email="c@d.com", name="C", google_id="g2", avatar_url=None)
    db.add(user)
    db.commit()
    result = FormResult(
        user_id=user.id,
        agent_name="financial-analyst",
        input_data={"purchase_price": 1000000},
        output_data={"cap_rate": "8.8%"},
    )
    db.add(result)
    db.commit()
    db.refresh(result)
    assert result.input_data["purchase_price"] == 1000000
