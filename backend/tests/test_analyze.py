# backend/tests/test_analyze.py
from unittest.mock import patch
from models import User
from routers.auth import create_jwt

FINANCIAL_INPUT = {
    "purchase_price": 2400000,
    "gross_income": 312000,
    "operating_expenses": 98400,
    "vacancy_rate": 7.0,
    "ltv": 70.0,
    "interest_rate": 7.25,
    "amortization_years": 30,
    "hold_period_years": 5,
}

def authed(client, db):
    user = User(email="form@test.com", name="Form", google_id="ggg2", avatar_url=None)
    db.add(user)
    db.commit()
    token = create_jwt(str(user.id))
    client.cookies.set("access_token", token)
    return client, user

def test_analyze_unauthenticated(client):
    response = client.post("/analyze/financial-analyst", json=FINANCIAL_INPUT)
    assert response.status_code == 401

def test_analyze_unknown_agent(client, db):
    c, _ = authed(client, db)
    response = c.post("/analyze/nonexistent-agent", json={})
    assert response.status_code == 422

def test_analyze_saves_form_result(client, db):
    c, user = authed(client, db)
    async def fake_stream(*args, **kwargs):
        yield "Cap Rate: 8.8%"
    with patch("routers.analyze.stream_agent_response", side_effect=fake_stream):
        with patch("routers.analyze.load_skill", return_value="system"):
            response = c.post("/analyze/financial-analyst", json=FINANCIAL_INPUT)
    assert response.status_code == 200
    from models import FormResult
    results = db.query(FormResult).filter_by(user_id=user.id).all()
    assert len(results) == 1
    assert results[0].input_data["purchase_price"] == 2400000

def test_list_form_results(client, db):
    c, _ = authed(client, db)
    response = c.get("/analyze/financial-analyst/results")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
