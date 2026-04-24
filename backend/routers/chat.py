# backend/routers/chat.py
import json
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from dependencies import get_db, get_current_user
from models import User, Conversation, Message
from schemas import ConversationOut, MessageOut
from agents.loader import load_skill, AGENT_SKILLS
from agents.claude import stream_agent_response, stream_agent_response_with_tools
from tools.definitions import AGENT_TOOLS

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    message: str
    conversation_id: UUID | None = None


def _get_or_create_conversation(
    db: Session, user: User, agent_name: str, first_message: str, conversation_id: UUID | None
) -> Conversation:
    if conversation_id:
        conv = db.get(Conversation, conversation_id)
        if not conv or conv.user_id != user.id:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return conv
    title = first_message[:60] + ("..." if len(first_message) > 60 else "")
    conv = Conversation(user_id=user.id, agent_name=agent_name, title=title)
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


@router.post("/{agent_name}")
def chat(
    agent_name: str,
    body: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if agent_name not in AGENT_SKILLS:
        raise HTTPException(status_code=422, detail=f"Unknown agent: {agent_name}")

    system_prompt = load_skill(agent_name)
    conv = _get_or_create_conversation(db, current_user, agent_name, body.message, body.conversation_id)

    user_msg = Message(conversation_id=conv.id, role="user", content=body.message)
    db.add(user_msg)
    db.commit()

    history = db.query(Message).filter_by(conversation_id=conv.id).order_by(Message.created_at).all()
    messages = [{"role": m.role, "content": m.content} for m in history[-20:]]
    tools = AGENT_TOOLS.get(agent_name, [])

    async def event_stream():
        full_response: list[str] = []
        yield f"data: {json.dumps({'conversation_id': str(conv.id)})}\n\n"

        if tools:
            async for event in stream_agent_response_with_tools(
                system_prompt=system_prompt,
                messages=messages,
                tools=tools,
            ):
                if event["type"] == "tool":
                    yield f"data: {json.dumps({'tool': event['name']})}\n\n"
                elif event["type"] == "text":
                    full_response.append(event["text"])
                    yield f"data: {json.dumps({'text': event['text']})}\n\n"
        else:
            async for chunk in stream_agent_response(
                system_prompt=system_prompt,
                messages=messages,
            ):
                full_response.append(chunk)
                yield f"data: {json.dumps({'text': chunk})}\n\n"

        yield "data: [DONE]\n\n"
        assistant_msg = Message(
            conversation_id=conv.id,
            role="assistant",
            content="".join(full_response),
        )
        db.add(assistant_msg)
        db.commit()

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.get("/{agent_name}/conversations", response_model=list[ConversationOut])
def list_conversations(
    agent_name: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Conversation)
        .filter_by(user_id=current_user.id, agent_name=agent_name)
        .order_by(Conversation.created_at.desc())
        .all()
    )


@router.get("/conversations/{conversation_id}/messages", response_model=list[MessageOut])
def get_messages(
    conversation_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conv = db.get(Conversation, conversation_id)
    if not conv or conv.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conv.messages
