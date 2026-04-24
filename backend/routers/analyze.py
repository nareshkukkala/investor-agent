# backend/routers/analyze.py
import json
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from dependencies import get_db, get_current_user
from models import User, FormResult
from schemas import FormResultOut
from agents.loader import load_skill, AGENT_SKILLS
from agents.claude import stream_agent_response

router = APIRouter(prefix="/analyze", tags=["analyze"])

def _build_form_prompt(agent_name: str, input_data: dict) -> str:
    lines = [f"Please analyze the following inputs for {agent_name.replace('-', ' ').title()}:", ""]
    for key, value in input_data.items():
        lines.append(f"- {key.replace('_', ' ').title()}: {value}")
    return "\n".join(lines)

@router.post("/{agent_name}")
def analyze(
    agent_name: str,
    body: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if agent_name not in AGENT_SKILLS:
        raise HTTPException(status_code=422, detail=f"Unknown agent: {agent_name}")

    system_prompt = load_skill(agent_name)
    user_message = _build_form_prompt(agent_name, body)

    result = FormResult(user_id=current_user.id, agent_name=agent_name, input_data=body)
    db.add(result)
    db.commit()
    db.refresh(result)

    async def event_stream():
        full_response = []
        yield f"data: {json.dumps({'result_id': str(result.id)})}\n\n"
        async for chunk in stream_agent_response(
            system_prompt=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        ):
            full_response.append(chunk)
            yield f"data: {json.dumps({'text': chunk})}\n\n"
        yield "data: [DONE]\n\n"
        result.output_data = {"raw": "".join(full_response)}
        db.commit()

    return StreamingResponse(event_stream(), media_type="text/event-stream")

@router.get("/{agent_name}/results", response_model=list[FormResultOut])
def list_form_results(
    agent_name: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(FormResult)
        .filter_by(user_id=current_user.id, agent_name=agent_name)
        .order_by(FormResult.created_at.desc())
        .all()
    )
